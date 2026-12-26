"""Verify figure reference order, plotted scales, labels and arithmetic. No publication approval."""
import argparse
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import math
import re
from xml.etree import ElementTree as XML

from check_supplement import CASES, ROOT, SCREEN, read, require, table, tokens

HERE = ROOT / "review/figures"
CALC = ROOT / "review/calculations"
SVG = {"94", "96", "98", "106", "107"}


def reference_map():
    charts = table(HERE / "charts.csv", "图号")
    uses = table(HERE / "uses.csv", "图号")
    plates = table(HERE / "plates.csv", "图号")
    archive = table(ROOT / "inventory/originals.csv", "file_id")
    catalog = table(ROOT / "research/images/F-e58566967f92.csv", "图片编号")
    bib = table(SCREEN / "bibliography.csv", "首定位")
    extras = table(CASES / "H02-TS.csv", "键")
    require(list(charts) == [k for k, r in uses.items() if r["类别"] != "图像或页面"], "selection")
    cited, files, mapped = [], {}, 0
    for f, row in charts.items():
        p, u = plates[f], uses[f]
        file = archive[p["文件编号"]]
        files[f] = ROOT / file["repo_path"]
        require(files[f].is_file() and row["图注定位"] == p["图注定位"] and row["图库号"] == u["图库号"], f)
        require(row["处置"] == "待复核，未放行" and u["出版状态"] == "未放行", f)
        link = (ROOT / row["对读文件"]).resolve()
        require(ROOT in link.parents and link.is_file(), f)
        require(all(row[s].strip().endswith("。") for s in ("证据位置", "读数与范围", "编辑建议")), f)
        refs, additional = tokens(row["图录所引键"]), tokens(row["另查键"])
        if f in SVG:
            require(files[f].suffix == ".svg" and not refs and not u["图库号"], f)
        else:
            old = catalog[row["图库号"]]
            require(p["嵌入比对"] == "字节一致" and file["sha256"] == old["SHA256"] ==
                    p["提取字节SHA256"], f)
            require(refs == ["E/" + s for s in re.findall(r"\[(\d+)\]", old["图片内容"])], f)
        if refs:
            cited.extend(refs)
            mapped += 1
        ids = tokens(row["书目定位"])
        extra_bib = [k for k in additional if "/" in k]
        require(all(k in extras for k in additional if "/" not in k), f)
        for key, loc in zip(refs + extra_bib, ids, strict=True):
            require(key in tokens(bib[loc]["模块内键"]), (f, loc))
        if refs:
            require([bib[k]["网址"] for k in ids[:len(refs)]] == old["来源网页"].split("；"), f)
        else:
            require(f in SVG or p["署名链接"] == "本机地址", f)
    require((len(charts), mapped, len(cited), len(set(cited))) == (31, 22, 56, 40), "references")
    return files, charts


BAR_DATA = {
    "03": (("ST80", "ED80", "TV85", "TMB80"), (200, 499, 1680, 1990), (65, 152, 239, 326)),
    "79": (("S-FPL51", "H-FK61", "S-FPL55", "S-FPL53", "FCD100"),
           (81.54, 81.61, 94.66, 94.93, 95.1), (59, 126, 192, 259, 326)),
}
POINTS = (96, 116, 165, 185, 235, 255, 304, 325)
FOCUS = ((0, -490, 420, 910), (0, -160, -110, 160), (0, 0, -10, 10), (0, -20, 10, 30))
NAMES = ("150普消", "80ED", "Esprit 150", "TS 150")
LABELS = (-500, -250, 0, 250, 500)


def spans(bits, gap=0):
    """Maximal runs, indexed from zero, end excluded. Merge nearby letters only for tick labels."""
    groups = []
    for x, ok in enumerate(bits):
        if ok:
            if groups and x - groups[-1][1] <= gap:
                groups[-1][1] = x + 1
            else:
                groups.append([x, x + 1])
    return groups


def measure(files):
    from PIL import Image

    def bitmap(fig):
        with Image.open(files[fig]) as im:
            require(im.size == (1392, 421), fig)
            return im.convert("RGB")

    def tinted(rgb):
        r, g, b = rgb
        return r > 85 and g > 120 and (g > r + 10 or r > g + 12)

    for fig, (names, values, scan) in BAR_DATA.items():
        im = bitmap(fig)
        for label, value, y in zip(names, values, scan, strict=True):
            bands = spans(tinted(im.getpixel((x, y))) for x in range(im.width))
            left, right = max(bands, key=lambda v: v[1] - v[0])
            yield fig, label, "条长", str(y), str(value), str(left), str(right)
    im = bitmap("87")
    px = im.load()
    for i, center in enumerate(POINTS):
        row, wave = divmod(i, 2)
        bits = [x >= 373 and sum(px[x, y][1] > 150 for y in range(center - 10, center + 11)) >= 10
                for x in range(im.width)]
        (a, b), = spans(bits)
        yield ("87", NAMES[row] + ("绿", "蓝")[wave], "点心", str(center),
               str(FOCUS[row][wave + 1]), str(a), str(b))
    for field, y, threshold, height, gap in (("格线", "60–365", 37, 213, 0),
                                              ("刻度字", "368–404", 124, 1, 6)):
        start, end = map(int, y.split("–"))
        bits = [x >= 350 and sum(px[x, j][0] > threshold for j in range(start, end + 1)) > height
                for x in range(im.width)]
        for tick, (a, b) in zip(LABELS, spans(bits, gap), strict=True):
            yield "87", "刻度" + str(tick) + "微米", field, y, str(tick), str(a), str(b)


def plotted(files, pixels):
    data = read(HERE / "marks.csv")
    require(len(data) == 27 and Counter(r["图号"] for r in data) == {"03": 4, "79": 5, "87": 18}, "marks")
    if pixels:
        require([tuple(r.values()) for r in data] == list(measure(files)), "pixel runs changed")
    for f, (names, values, scan) in BAR_DATA.items():
        bars = [r for r in data if r["图号"] == f]
        lengths = []
        for r, name, v, y in zip(bars, names, values, scan, strict=True):
            require((r["项目"], r["量取对象"], r["扫描行"], r["图值"]) == (name, "条长", str(y), str(v)), f)
            lengths.append(int(r["右开端像素"]) - int(r["左端像素"]))
        require(len({r["左端像素"] for r in bars}) == 1 and min(lengths) > 0, f)
        scale = sum(v * w for v, w in zip(values, lengths)) / sum(v * v for v in values)
        err = max(abs(scale * v - w) for v, w in zip(values, lengths))
        require(err < 1, f)
        print(f, f"scale {scale:.6f}, max residual {err:.3f} px")

    def centers(kind, expected):
        series = [r for r in data if r["图号"] == "87" and r["量取对象"] == kind]
        require([int(r["图值"]) for r in series] == list(expected), kind)
        return [(int(r["左端像素"]) + int(r["右开端像素"]) - 1) / 2 for r in series]

    grid = centers("格线", LABELS)
    labels = centers("刻度字", LABELS)
    ticks = [s - x for s, x in zip(labels, grid)]
    require(ticks == [0.5, 0.5, -22.5, -5.0, -5.0], "label shifts")
    vals = [v for row in FOCUS for v in row[1:3]]
    points = centers("点心", vals)
    scale = (grid[-1] - grid[0]) / (LABELS[-1] - LABELS[0])
    err = max(abs(grid[2] + v * scale - x) for v, x in zip(vals, points))
    require(err < 1 and grid[2] == 877, "point positions")
    print(f"87 scale {scale:.6f}, max residual {err:.3f} px, text offsets {ticks}")


def numerical():
    report = table(CALC / "BD-cells.csv", "计算ID")
    raw = table(CALC / "A-cells.csv", "id")
    # 05 and 30: keep the different displayed precisions.
    require([f"{f / d:.{places}f}" for d, f, places in ((80, 900, 2), (102, 1000, 1), (102, 500, 1))]
            == ["11.25", "9.8", "4.9"], "05")
    require([d * n for d, n in zip((70, 80, 102, 110), (6, 7, 7, 7))] == [420, 560, 714, 770], "30")
    for f, power, angle in ((655, 65.5, 2.36), (770, 77, 2.01)):
        require(f / 10 == power and round(2 * math.degrees(math.atan(27 / (2 * f))), 2) == angle, "32")
    items = read(CASES / "APM-prices.csv")
    part = [items[k] for k in (0, 1, 2, 3, 4, 5, 6, 9)]
    require([r["镜箱"] == "含箱" for r in part] == [True, True, False, False, True, True, True, True], "26")
    require([int(r["标价USD"]) for r in part] == [2400, 2500, 2900, 3400, 2900, 3400, 8900, 9800], "26")
    require([str((D(s) * D(".75")).quantize(D(".01"), rounding=ROUND_HALF_UP))
             for s in ("8", "7", "6.5")] == ["6.00", "5.25", "4.88"], "76")
    require(part[0]["报价焦比"] == "4.87" and round(525 / 107, 2) == 4.91, "107")
    for n, v in enumerate((D("81.54"), D("94.93"))):
        for i, x in enumerate((v, -60)):
            q = x / (v - 60)
            before = D(raw[f"CAL-A-{n * 2 + i + 1:03}"]["recomputed"])
            require(abs(q - before) < D("1e-20") and round(q, 3) ==
                    D(("3.786", "-2.786", "2.718", "-1.718")[n * 2 + i]), "80")
    hoya = {(r["material"], r["field"]): D(r["from_coefficients"]) for r in read(CALC / "A-spectrum.csv")}
    for mat, code in (("FCD1", "497-816"), ("FCD100", "437-951")):
        nd, vd = (hoya[mat, f] for f in ("nd 587.56nm", "Vd计算"))
        require(f"{round((nd - 1) * 1000)}-{round(vd * 10)}" == code, "82")
    glass = (("1.49700", ".006095"), ("1.49700", ".006090"), ("1.43875", ".004635"),
             ("1.43875", ".004622"))
    require([round((D(n) - 1) / D(d), 2) for n, d in glass] + [round(hoya["FCD100", "Vd计算"], 1)]
            == [D(str(x)) for x in BAR_DATA["79"][1]], "79")
    ratios = (872, 934, 901, 944, 876, 918, 763, 873, 761, 667, 817, 870, 886, 910, 971, 933, 965, 801, 897)
    for i, value in enumerate(ratios, 60):
        rec = report[f"CALS04-{i:04}"]
        require(rec["单位"] == "比值" and D(rec["重新读取或复算"]) * 1000 == value, rec["计算ID"])
    for i, row in enumerate(FOCUS):
        require(max(row[:3]) - min(row[:3]) == row[3], "spread")
        for j, value in enumerate(row):
            rec = report[f"CALS03-{91 + i * 4 + j:04}"]
            require(rec["单位"] == "μm" and int(rec["重新读取或复算"]) == value, rec["计算ID"])


def specifications(folder):
    """Keep the catalogue's product URLs and the observed legacy HTTP redirects separate."""
    rows = read(HERE / "short-tubes.csv")
    lookup = {r["模块内键"].split("|")[0]: r["网址"] for r in read(SCREEN / "bibliography.csv")}
    expected = (("E/40", "ED-SR86G", 70, 6, 420), ("E/41", "ED-SR58G", 80, 7, 560),
                ("E/42", "ED-SR87G", 102, 7, 714), ("E/43", "P1-SR57G", 110, 7, 770),
                ("P1-WO110", "", 110, 5.95, 655))
    previous = (ROOT / "review/independent/pass1.md").read_text(encoding="utf-8")
    for row, (key, image, diameter, ratio, focal) in zip(rows, expected, strict=True):
        place = row["本次网页"]
        require(row["键"] == key and row["参数图键"] == image and row["逐页限制"], key)
        require([float(row[k]) for k in ("口径mm", "标称焦比", "明列焦距mm")] == [diameter, ratio, focal], key)
        require(round(focal / diameter, 2) == ratio, key)
        require(re.fullmatch("[0-9a-f]{64}", row["网页SHA256"]) and int(row["网页字节"]) > 0, key)
        if image:
            path = row["图址"].removeprefix("http://www.sky-rover.com")
            dest = "http://www-x-sky-rover-x-com.img.addlink.cn" + path
            require(path.startswith("/kindeditor/attached/image/") and row["图址"] in previous
                    and dest == row["本次终址"] and lookup[key] == place.replace("http://", "https://")
                    and image in previous and focal == diameter * ratio, key)
            require(re.fullmatch("[0-9a-f]{64}", row["图SHA256"]) and int(row["图字节"]) > 0, key)
        else:
            require(place in previous and not any(row[k] for k in
                    ["图址", "本次终址", "尺寸", "图字节", "图SHA256"]), key)
        if not folder:
            continue
        stem = "SR" + key.split("/")[1] if image else "WO110"
        data = (folder / (stem + ".html")).read_bytes()
        require(len(data) == int(row["网页字节"]) and sha256(data).hexdigest() == row["网页SHA256"], key)
        if image:
            from PIL import Image
            page = data.decode("gb18030", errors="replace")
            require(all(s in page for s in (path, "双分离镜头结构", "6.2寸1:11")), key)
            jpg = folder / (image + ".jpg")
            require(jpg.stat().st_size == int(row["图字节"]) and
                    sha256(jpg.read_bytes()).hexdigest() == row["图SHA256"], key)
            with Image.open(jpg) as im:
                require(im.format == "JPEG" and "×".join(map(str, im.size)) == row["尺寸"], key)
                im.verify()
        else:
            require(all(s in data for s in (b"655 mm", b"110 mm", b"f/5.95", b"Megrez 110")), key)


def drawings(files):
    def elements(fig, name):
        return XML.parse(files[fig]).findall(".//{http://www.w3.org/2000/svg}" + name)

    bars = elements("94", "rect")[1:]
    ratios = [D(t.text) for t in elements("94", "text") if re.fullmatch(r"0\.\d{3}", t.text or "")]
    require(ratios == [D("0.966"), D("0.980"), D("0.883")], "94")
    for track, fill, v in zip(bars[::2], bars[1::2], ratios, strict=True):
        require(all(track.get(k) == fill.get(k) for k in ("x", "y", "height")), "94 origin")
        require(round(D(track.get("width")) * v, 1) == D(fill.get("width")), "94 width")
    require([v.get("transform") for v in elements("96", "g") if v.get("transform")] ==
            ["translate(260 220)"], "96 origin")
    circles = sorted(int(v.get("r")) for v in elements("96", "circle") if int(v.get("r")) > 3)
    rects = sorted((int(v.get("width")), int(v.get("height")), int(v.get("x")), int(v.get("y")))
                   for v in elements("96", "rect") if v.get("x"))
    require(rects == [(216, 144, -108, -72), (264, 198, -132, -99)] and circles == [135, 165], "96")
    require([round((r - math.hypot(x, y)) / 6, 3) for r, (_, _, x, y) in zip(circles, rects)]
            == [0.867, 0.0], "96 centered")
    shoulder = elements("98", "rect")[3]
    x = int(shoulder.get("x")) + int(shoulder.get("width"))
    vertical = [int(r.get("x1")) for r in elements("98", "line") if r.get("x1") == r.get("x2")]
    require(vertical == [x, 700, 670] and x == 480, "98 datum and sensors")
    require(elements("98", "path")[0].get("d") == f"M{x} 200 V216 H{vertical[1]} V200", "98 bracket")
    require([v.get("d") for v in elements("106", "path")[1:]] ==
            ["M80 235 L255 110", "M365 120 Q452 350 540 120", "M650 185 H825"], "106 examples")
    delta = 36000 * math.tan(math.radians(0.05))
    require((round(delta, 1), round(delta / 5, 2), round(delta / 10, 2)) == (31.4, 6.28, 3.14), "106")
    require(len(elements("107", "ellipse")) == 5 and len(elements("107", "rect")) == 4, "107 shapes")
    rev = read(SCREEN / "science-extra.csv")
    labels = [r["提议文字"] for r in rev if r["定位ID"] in {"B2-P113-L017", "B2-P113-L019"}]
    require(len(labels) == 2 and "3" in labels[0] and "4" in labels[1], "107 proposed labels")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pixels", action="store_true", help="read three embedded-byte matches with Pillow")
    parser.add_argument("--show", help="print source keys and proposed treatment")
    parser.add_argument("--specs", type=Path, help="directory with the nine HTML and JPEG originals")
    args = parser.parse_args()
    specifications(args.specs)
    files, charts = reference_map()
    numerical()
    drawings(files)
    plotted(files, args.pixels)
    if args.show:
        fig = args.show.zfill(2)
        if fig not in charts:
            raise SystemExit("Select a chart or diagram in review/figures/charts.csv")
        for k, v in charts[fig].items():
            if v:
                print(k, v)
    print("PASS 31 diagrams, 56 citations to 40 records, 27 raster measurements and five SVG checks.")
