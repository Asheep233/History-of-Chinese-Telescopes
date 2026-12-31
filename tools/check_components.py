"""Match composite figures to archival pages and check the three JPEG versions locally."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from math import sqrt
from pathlib import Path

from check_supplement import ROOT, read, require, table

F = ROOT / "review/figures"
DOCS = ROOT / "research/images/F-27bb419bbcd6.csv"
INDEX = ROOT / "inventory/originals.csv"
FILES = ("49", "50", "52", "53", "54", "55", "56", "57", "58", "63", "64", "66")
FIELDS = ("图号", "文件编号", "网络版SHA256", "二稿嵌图SHA256", "宽高", "图库与网络ICC",
          "图库量化表", "网络量化表", "嵌图量化表", "图库网络均差", "图库网络最大差",
          "嵌图网络均差", "嵌图网络最大差", "图库嵌图均差", "图库嵌图最大差", "核对日", "出版状态")
# Figure, part, original document number, physical page(s), image object or whole page.
PARTS = (
    ("封面", "全幅", "018", "2", "7"), ("01", "节选", "015", "1", ""),
    ("02", "左", "018", "5", ""), ("02", "右", "018", "6", ""),
    ("03", "数据", "018", "3|5|6|7", ""), ("07", "全幅", "018", "2", "7"),
    ("08", "左", "015", "1", "全页"), ("08", "右", "018", "5", "21"),
    ("10", "左", "014", "2", "5"), ("10", "右", "014", "5", "16"),
    ("11", "引文", "014", "6", ""), ("12", "左", "014", "5", "17"),
    ("12", "中", "014", "6", "21"), ("12", "右", "014", "6", "20"),
    ("13", "左", "014", "9", "34"), ("13", "右", "014", "8", "30"),
    ("28", "数据", "014", "6", ""), ("89", "左", "018", "11", "全页"),
    ("89", "右", "J09", "", ""),
)


def local(index, key):
    path = ROOT / index[key]["repo_path"]
    data = path.read_bytes()
    require(sha256(data).hexdigest() == index[key]["sha256"], key)
    return data


def down(image):
    from PIL import Image
    return image.convert("L").resize((128, 96), Image.Resampling.LANCZOS).tobytes()


def correlation(a, b):
    n = len(a)

    def centered(v):
        return n * sum(x*x for x in v) - sum(v)**2

    return ((n * sum(x*y for x, y in zip(a, b, strict=True)) - sum(a) * sum(b)) /
            sqrt(centered(a) * centered(b)))


def page_checks(pdf, rows, index, code):
    import pymupdf
    from PIL import Image

    texts = {i: " ".join(p.get_text().split()) for i, p in enumerate(pdf, 1)}
    if code in ("014", "018"):
        require("prior written permission of the publisher" in texts[1], code)
    if code == "014":
        require("Synta 100mm f6 body" in texts[6] and "Joe Bruessow" in texts[8]
                and "ST-8" in texts[8] and "Canon D60" in texts[9], code)
    elif code == "015":
        require("$429" in texts[1] and "non-profit astronomical society" in texts[2], code)
    else:
        for p, labels in ((3, ("$150-$200", "$339")), (5, ("Orion ED80", "$499")),
                          (6, ("Tele Vue 85", "$1680")), (7, ("$1990",)), (11, ("Ronchi",))):
            require(all(s in texts[p] for s in labels), (code, p))

    objects = {}
    for page_number, page in enumerate(pdf, 1):
        for ref in page.get_images():
            if ref[3] > 90:
                with Image.open(BytesIO(pdf.extract_image(ref[0])["image"])) as im:
                    objects[page_number, ref[0]] = down(im.convert("RGB"))
    for r in rows:
        obj = r["原PDF图像对象"]
        if not obj:
            continue
        page = int(r["原件PDF页"])
        bounds = [int(v) for v in r["档案图像素框"].split()]
        with Image.open(BytesIO(local(index, r["文件编号"]))) as image:
            require(0 <= bounds[0] < bounds[2] <= image.width and
                    0 <= bounds[1] < bounds[3] <= image.height, r["图号"])
            part = down(image.convert("RGB").crop(bounds))
        if obj == "全页":
            px = pdf[page - 1].get_pixmap(matrix=pymupdf.Matrix(2, 2))
            reference = down(Image.frombytes("RGB", (px.width, px.height), px.samples))
        else:
            reference = objects[page, int(obj)]
        score = correlation(part, reference)
        other = max(correlation(part, v) for (_, ref), v in objects.items() if str(ref) != obj)
        require(abs(score - float(r["灰度相关"])) < 0.0005 and
                abs(other - float(r["其他对象最高"])) < 0.002, (r["图号"], score, other))


def components(index, plates, verify):
    rows = read(F / "components.csv")
    docs = table(DOCS, "文献号")
    rights = table(F / "rights.csv", "figure")
    uses = set()
    for r, (fig, part, source, pages, obj) in zip(rows, PARTS, strict=True):
        plate = plates[fig]
        require((r["图号"], r["分项"], r["原件PDF页"], r["原PDF图像对象"]) ==
                (fig, part, pages, obj), fig)
        require(r["图注定位"] == plate["图注定位"] and r["文件编号"] == plate["文件编号"],
                (fig, part, "archive"))
        if source == "J09":
            related, = [a for a in read(F / "reading-sources.csv") if "J09" in a.values()]
            require(fig in related.values() and r["来源"] == "J09", fig)
        else:
            doc = "T07-C" + source
            require(r["来源"] == doc and docs[doc]["原址"] in rights["07" if fig == "封面" else fig]["source"],
                    (fig, doc))
        if source in ("014", "018") and part != "数据":
            require("书面许可" in r["查验方向"], fig)
            uses.add(fig)
        require(r["核到的内容"] and r["仍须核对"] and r["出版状态"] == "未放行", fig)
        if obj:
            require(len(r["档案图像素框"].split()) == 4 and
                    0.99 < float(r["灰度相关"]) <= 1 and float(r["其他对象最高"]) < 0.56, fig)
        else:
            require(not any(r[k] for k in ("档案图像素框", "灰度相关", "其他对象最高")), fig)
    explicit = {k for k, r in rights.items() if r["recorded_rights"].startswith("明确要求")}
    require(len(explicit) == 6 and len(uses) == 9 and uses - explicit == {"封面", "08", "89"}, uses)
    require(Counter(r["查验方向"] for r in rows)["另核出版方事先书面许可"] == 14, "component count")
    for source in ("014", "015", "018"):
        doc = "T07-C" + source
        data = local(index, "F-" + docs[doc]["SHA256"][:12])
        require(sha256(data).hexdigest() == docs[doc]["SHA256"], doc)
        if verify:
            import pymupdf
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                page_checks(pdf, [r for r in rows if r["来源"] == doc], index, source)


def jpeg_row(key, raw, plate, folder, index, pdf):
    import pymupdf
    from PIL import Image, ImageChops, ImageStat

    def compare(a, b):
        diff = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        return [f"{sum(ImageStat.Stat(diff).mean)/3:.4f}", str(max(v for _, v in diff.getextrema()))]

    def quant(im, slots):
        require(im.format == "JPEG" and tuple(v[3] for v in im.layer) == slots, key)
        values = [im.quantization[i] for i in slots]
        require(all(len(v) == 64 for v in values), key)
        payload = json.dumps(values, separators=(",", ":"))
        return sha256(payload.encode("ascii")).hexdigest()

    web = (folder / (key + ".jpg")).read_bytes()
    require(sha256(web).hexdigest() == raw["二次同一SHA256"], key)
    page = pdf[int(plate["PDF页"]) - 1]
    blocks = page.get_text("dict", flags=pymupdf.TEXT_PRESERVE_IMAGES)["blocks"]
    embedded, = [b["image"] for b in blocks if b["type"] == 1 and
                 sha256(b["image"]).hexdigest() == plate["提取字节SHA256"]]
    archived = local(index, plate["文件编号"])
    with (Image.open(BytesIO(archived)) as a, Image.open(BytesIO(web)) as b,
          Image.open(BytesIO(embedded)) as c):
        require(a.size == b.size == c.size and a.info.get("icc_profile") and
                a.info["icc_profile"] == b.info.get("icc_profile"), key)
        return [key, plate["文件编号"], raw["二次同一SHA256"], plate["提取字节SHA256"],
                f"{a.width}×{a.height}", "相同", quant(a, (0, 1, 1)), quant(b, (0, 1, 2)),
                quant(c, (0, 1, 1)),
                *compare(a, b), *compare(c, b), *compare(a, c), "2026-12-27", "未放行"]


def check_jpeg(plates, folder, index):
    fetch = table(F / "fetch.csv", "图号")
    ledger = table(F / "jpeg-versions.csv", "图号")
    selected = {k for k, r in fetch.items() if r["比对结果"] == "同尺寸异字节"}
    require(selected == ledger.keys() == set(FILES), "JPEG subset")
    for k, r in ledger.items():
        p, f = plates[k], fetch[k]
        require(tuple(r) == FIELDS and list(r.values())[1:6] ==
                [p["文件编号"], f["二次同一SHA256"], p["提取字节SHA256"], p["版面规格"], "相同"], k)
        quant = [r[field] for field in FIELDS[6:9]]
        require(len(set(quant)) == 3 and all(len(bytes.fromhex(s)) == 32 for s in quant), k)
        require(len({index[r["文件编号"]]["sha256"], r["网络版SHA256"], r["二稿嵌图SHA256"]}) == 3, k)
        for i in (9, 11, 13):
            require(0 < float(r[FIELDS[i]]) <= int(r[FIELDS[i+1]]) <= 255, k)
        require(r["图库嵌图均差"] == p["RGB平均绝对差"] and r["核对日"] == "2026-12-27"
                and r["出版状态"] == "未放行", k)
    if folder:
        import pymupdf
        with pymupdf.open(ROOT / "originals/draft-2.pdf") as pdf:
            for k, r in ledger.items():
                require(list(r.values()) == jpeg_row(k, fetch[k], plates[k], folder, index, pdf), k)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="verify source crops and PDF wording")
    parser.add_argument("--external", type=Path, help="also compare 12 locally supplied network images")
    args = parser.parse_args()
    plates = table(F / "plates.csv", "图号")
    index = table(INDEX, "file_id")
    components(index, plates, args.pdf or args.external)
    check_jpeg(plates, args.external, index)
    print("PASS 19 panel records, nine uses to flag, 12 three-version JPEG comparisons. No licence granted.")


if __name__ == "__main__":
    main()
