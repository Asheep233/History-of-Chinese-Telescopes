"""Check draft-two image placements against originals and credit annotations.

No assets are written. The optional extraction reads only the local draft.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from io import BytesIO
import re
import sys
from xml.etree import ElementTree

from check_bibliography import ROOT, S00, read, require
from check_originals import draft, resolve, sources
from figure_rights import VECTORS
from pdf_layers import compact, groups, open_book, page_links

F = ROOT / "review/figures"
PLATES = F / "plates.csv"
FIXES = F / "credit-links.csv"
HEADER = "批次 图号 PDF页 图注定位 文件编号 图框pt 版面规格 嵌入比对 RGB平均绝对差 边带差 提取字节SHA256 署名链接 对象号 权利结论".split()
FIX_HEADER = "图号 署名定位 对象号 原链接情况 分项 原表可用地址或文件编号 建议".split()
LOCAL = {
    "76": "移除本机路径，核原稿制表依据，另参照 AP 系列焦比表",
    "80": "移除本机路径，给出薄透镜公式、固定项及示例输入",
    "84": "移除本机路径，改引离焦光锥的条件和推导",
    "87": "移除本机路径，逐台列出原报告号、页码及红光基准",
    "108": "移除本机路径，先保留归档编号，公开首发和许可待查",
}
DIFF = {"49", "50", "51", "52", "53", "54", "55", "56", "57", "58", "63", "64", "66"}
TYPES = ("字节一致", "RGB像素一致", "同尺寸像素有差异", "矢量标注与基点一致")
STATUS = "用途待核，未放行"


def status(item, link):
    if not link:
        return "无链接"
    if link["kind"] == 3:
        return "本机地址"
    uri = link["uri"]
    require(uri.replace("%EF%BC%9B", "；") == item["source"], (item["figure"], "URI mismatch"))
    return "多址拼接" if "%EF%BC%9B" in uri else "单址"


def expected_status(item):
    if item["figure"] in LOCAL:
        return "本机地址"
    if item["figure"] in ("19", "78") or not item["image_id"]:
        return "无链接"
    return "多址拼接" if "；" in item["source"] else "单址"


def fixes(rights, plates):
    for r in rights:
        n = r["figure"]
        row = plates[int(n)]
        kind = expected_status(r)
        if kind == "单址":
            continue
        prefix = [n, r["credit_loc"], row["对象号"], kind]
        if kind == "本机地址":
            yield prefix + ["", r["archive_file_id"], LOCAL[n]]
        elif not r["image_id"]:
            yield prefix + ["", r["archive_file_id"], "标明绘图版本与数据出处，不虚设网页链接"]
        else:
            addresses = r["source"].split("；")
            for i, address in enumerate(addresses, 1):
                require(address.startswith(("http://", "https://")) and address.count("://") == 1, n)
                note = "分开列址，按图内对象另标序号" if len(addresses) > 1 else "可补来源，另核对图版和权利"
                yield prefix + [f"{i}/{len(addresses)}", address, note]


def numbers(box):
    return " ".join(f"{x:.2f}" for x in box)


def compare_raster(block, path):
    from PIL import Image, ImageChops, ImageStat
    data = block["image"]
    original = path.read_bytes()
    with Image.open(BytesIO(original)) as a, Image.open(BytesIO(data)) as b:
        size = a.size
        require(size == b.size == (block["width"], block["height"]), path.name)
        delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
    w, h = size
    left, top, right, bottom = block["bbox"]
    require(abs((right - left) * h / ((bottom - top) * w) - 1) < 0.0001, path.name)
    kind = TYPES[0] if original == data else (TYPES[2] if delta.getbbox() else TYPES[1])
    edge = max(1, min(w, h) // 20)
    inside = delta.crop((edge, edge, w - edge, h - edge))
    total = sum(ImageStat.Stat(delta).sum)
    rim = (total - sum(ImageStat.Stat(inside).sum)) / (3 * (w * h - inside.width * inside.height))
    return [numbers(block["bbox"]), f"{w}×{h}", kind, f"{total / (3 * w * h):.4f}",
            f"{rim:.4f}", sha256(data).hexdigest()]


def vector_labels(path):
    root = ElementTree.parse(path).getroot()
    labels = [(compact("".join(e.itertext())), float(e.get("x")), float(e.get("y")))
              for e in root.iter() if e.tag.endswith("}text")]
    return [float(x) for x in root.get("viewBox").split()], labels


def compare_vector(page, path):
    import pymupdf as fitz
    (x0, y0, width, height), labels = vector_labels(path)
    frames = [d["rect"] for d in page.get_drawings() if d["rect"].width > 490
              and abs(d["rect"].height - d["rect"].width / width * height) < 0.01]
    require(len(frames) == 1, path.name)
    rect = frames[0]
    runs = []
    for block in page.get_text("dict", flags=0)["blocks"]:
        for line in block["lines"]:
            x, y = line["spans"][0]["origin"]
            value = compact("".join(s["text"] for s in line["spans"]))
            if rect.contains(fitz.Point(x, y)) and value:
                runs.append((value, x, y))
    scale = rect.width / width
    for (a, x, y), (b, xp, yp) in zip(labels, runs, strict=True):
        require(a == b and abs(xp - rect.x0 - (x - x0) * scale) < 0.02
                and abs(yp - rect.y0 - (y - y0) * scale) < 0.02, path.name)
    return [numbers(rect), f"SVG {width:g}×{height:g} / {len(labels)}", TYPES[3], "", "", ""]


def place(cover, item, records):
    n = item["figure"]
    pos = "B2-P001-L003" if cover else item["caption_loc"]
    batch = "封面" if cover else f"FIG-{(int(n)-1)//10*10+1:03d}"
    return [batch, "封面" if cover else n, records[pos]["PDF页"], pos, item["archive_file_id"]]


def placements(records, rights, index):
    import pymupdf as fitz
    pages = groups(records)
    raster = defaultdict(list)
    annotations = {}
    with open_book() as doc:
        for page in doc:
            n = page.number + 1
            if n >= 162:
                annotations.update(page_links(page, pages[n]))
            drawings = [fitz.Rect(entry[1]) for entry in page.get_bboxlog() if entry[0] == "fill-image"]
            if not drawings:
                continue
            images = [b for b in page.get_text("dict", flags=fitz.TEXT_PRESERVE_IMAGES)["blocks"]
                      if b["type"] == 1]
            for b, rect in zip(images, drawings, strict=True):
                require(max(abs(x - y) for x, y in zip(rect, b["bbox"])) < 0.02, ("draw box", n))
                raster[n].append(b)
        for j, row in enumerate([rights[6], *rights]):
            prefix = place(j == 0, row, records)
            page = int(prefix[2])
            path = resolve(index[row["archive_file_id"]])
            if j in VECTORS:
                details = compare_vector(doc[page - 1], path)
            else:
                title = fitz.Rect(*map(float, records[prefix[3]]["左上右下pt"].split()))
                matches = [b for b in raster[page] if 0 < title.y0 - b["bbox"][3] < (12 if j else 80)
                           and b["bbox"][0] < title.x1 and title.x0 < b["bbox"][2]]
                require(len(matches) == 1, ("caption placement", j))
                block = matches[0]
                raster[page].remove(block)
                details = compare_raster(block, path)
            link = annotations.get(row["credit_loc"]) if j else None
            label = status(row, link) if j else "另核封面"
            yield prefix + details + [label, str(link["xref"]) if link else "", STATUS]
        require(not any(raster.values()), "unmatched PDF image")


def verify(records, rights, index, rows):
    require(len(rows) == 110 and len(rights) == 109, "placement total")
    objects = set()
    for j, (plate, item) in enumerate(zip(rows, [rights[6], *rights], strict=True)):
        require([plate[k] for k in HEADER[:5]] == place(j == 0, item, records), j)
        original = index[plate["文件编号"]]
        path = resolve(original)
        require(sha256(path.read_bytes()).hexdigest() == original["sha256"], j)
        require(not item["permission_document"] and plate["权利结论"] == STATUS, j)
        require(plate["署名链接"] == (expected_status(item) if j else "另核封面"), j)
        xref = plate["对象号"]
        if j and expected_status(item) != "无链接":
            require(xref.isdecimal() and xref not in objects, j)
            objects.add(xref)
        else:
            require(not xref, j)
        x0, y0, x1, y1 = map(float, plate["图框pt"].split())
        require(0 < x0 < x1 < 596 and 0 < y0 < y1 < 842, j)
        if j in VECTORS:
            require(plate["嵌入比对"] == TYPES[3] and plate["文件编号"] == VECTORS[j], j)
            (left, top, w, h), labels = vector_labels(path)
            actual = [compact(r["原文合行"]) for r in records.values()
                      if r["PDF页"] == plate["PDF页"] and r["类型"] == "图内文字"]
            require(actual == [s for s, _, _ in labels], j)
            require(plate["版面规格"] == f"SVG {w:g}×{h:g} / {len(actual)}", j)
            require(all(not plate[k] for k in HEADER[8:11]), j)
        else:
            digest = plate["提取字节SHA256"]
            require(re.fullmatch("[0-9a-f]{64}", digest), j)
            difference = plate["图号"] in DIFF
            kind = TYPES[2] if difference else (TYPES[0] if path.suffix.lower() == ".jpg" else TYPES[1])
            require(plate["嵌入比对"] == kind and (original["sha256"] == digest) == (kind == TYPES[0]), j)
            w, h = map(int, plate["版面规格"].split("×"))
            require(w > 0 and h > 0 and abs((x1-x0)*h - (y1-y0)*w) <= .02*(w+h), j)
            for key in HEADER[8:10]:
                value = float(plate[key])
                require((0 <= value <= 255) if difference else value == 0, (j, key))
                if difference and key == HEADER[8]:
                    require(value > 0, (j, key))
    require(rows[0]["提取字节SHA256"] == rows[7]["提取字节SHA256"], "cover version")
    require(len(objects) == 102 and Counter(r["署名链接"] for r in rows[1:])
            == {"单址": 72, "多址拼接": 25, "本机地址": 5, "无链接": 7}, "credit links")
    require(Counter(r["嵌入比对"] for r in rows[1:]) == dict(zip(TYPES, (85, 6, 13, 5))), "versions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="verify with PyMuPDF and Pillow")
    parser.add_argument("--emit", choices=["plates", "links"], help="emit CSV to stdout only")
    arg = parser.parse_args()
    records = {r["定位ID"]: r for r in read(S00)}
    rights, index = read(F / "rights.csv"), sources()
    draft()
    if arg.pdf or arg.emit == "plates":
        rows = [dict(zip(HEADER, values, strict=True)) for values in placements(records, rights, index)]
        if not arg.emit:
            require(rows == read(PLATES), "PDF differences")
    else:
        rows = read(PLATES)
    verify(records, rights, index, rows)
    changes = list(fixes(rights, rows))
    require(len(changes) == 85 and len({r[0] for r in changes}) == 37, "credit actions")
    if arg.emit:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerows([HEADER, *[list(r.values()) for r in rows]]
                         if arg.emit == "plates" else [FIX_HEADER, *changes])
        return
    require([dict(zip(FIX_HEADER, r, strict=True)) for r in changes] == read(FIXES), "credit corrections")
    print("PASS cover + 109 figures, 104 bitmaps, 5 SVGs, 37 link cases. No publication clearance.")


if __name__ == "__main__":
    main()
