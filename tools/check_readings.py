"""Check the readings behind 11 plates. No access to the network or manuscript writes.

With --images DIR load the five Jxx.jpg copies. The three 155 mm files are in the archive. This mode
requires Pillow and PyMuPDF and measures RGB differences inside stated boxes.
"""
import argparse
from decimal import Decimal as D
from hashlib import sha256
from math import atan, degrees, hypot, pi
from pathlib import Path
import re
from xml.etree import ElementTree

from check_bibliography import ROOT, S00, read, require
from recompute_archive import FOCI, READINGS

FIG = ROOT / "review/figures"
SCI = ROOT / "research/science"
TEXT = {r["定位ID"]: r["原文合行"] for r in read(S00)}
FILES = {r["file_id"]: r for r in read(ROOT / "inventory/originals.csv")}
PLATES = {r["图号"]: r for r in read(FIG / "plates.csv")}
NS = "{http://www.w3.org/2000/svg}"
# Read from the figure, in printed row order. Report transcriptions elsewhere
# use a different order for 80ED. Match both axes before comparing numbers.
WAVES = (635, 543, 473)
F85 = (("021", "WFE", "0.872 0.901 0.876"),
       ("021", "最佳", "0.934 0.944 0.918"),
       ("022", "裸镜", "0.763 0.873 0.761"),
       ("022", "加校正镜", "0.667 0.817 0.870"))
F88 = ((0, -490, 420, 910), (0, -160, -110, 160), (0, 0, -10, 10), (0, -20, 10, 30))


def line(page, item):
    return TEXT[f"B2-P{page:03d}-L{item:03d}"]


def archive(file_id):
    r = FILES[file_id]
    path = ROOT / r["repo_path"]
    require(sha256(path.read_bytes()).hexdigest() == r["sha256"], file_id)
    return path


def plate(number):
    return archive(PLATES[str(number)]["文件编号"])


def geometry():
    for v, plus, minus in (("81.54", "3.786", "-2.786"), ("94.93", "2.718", "-1.718")):
        n = D(v)
        a, b = n / (n - 60), -60 / (n - 60)
        require((round(a, 3), round(b, 3)) == (D(plus), D(minus)) and D(plus) + D(minus) == 1, v)
    for f, circle, airy in ((5, "10", "6.7"), (9, "5.6", "12.1")):
        require(round(D(50) / f, 1) == D(circle) and round(D("2.44") * D(".55") * f, 1) == D(airy), f)
    require(round(D("2.44") * D(".55") * 9, 2) == D("12.08"), "F9 printed coefficient")
    require([round(degrees(atan(1/(2*n))), 3) for n in (9, 7.5)] == [3.18, 3.814], "100 mm")
    require(line(97, 7) == line(98, 1) and "550nm" in line(97, 7), "repeated header")
    for p, j, diameter in ((97, 8, 155), (97, 9, 180), (98, 2, 185), (98, 3, 203)):
        fields = line(p, j).split("｜")
        angle = 1.22 * 0.00055 / diameter * 180 * 3600 / pi
        require(fields[1].startswith(str(diameter) + "/") and fields[5] == f"{angle:.2f}″", fields)
    evidence = next(r for r in read(SCI / "F-ad793676b02d.csv") if r["证据ID"] == "EVDS04-0086")
    require(evidence["命题ID"] == "S04-B2-P097-L007-001" and "155与180" in evidence["支持或反证"],
            "scope of earlier verdict")
    g = next(g for g in ElementTree.parse(plate(96)).iter(NS+"g") if "transform" in g.attrib)
    require(g.get("transform") == "translate(260 220)", "F96 centre")
    require([int(shape.get("r")) for shape in g.findall(NS+"circle")] == [165, 135, 3], "F96 radii")
    for rect, ray, w, h, dy in zip(g.findall(NS+"rect"), g.findall(NS+"line"),
                                   (44, 36), (33, 24), (-99, 72), strict=True):
        require([int(rect.get(s)) for s in ("x", "y", "width", "height")] ==
                [-3*w, -3*h, 6*w, 6*h], "F96 rectangle")
        require([int(ray.get(s)) for s in ("x1", "y1", "x2", "y2")] == [0, 0, 3*w, dy], "F96 ray")
    require(hypot(44, 33) == 55 and round(22.5 - hypot(36, 24)/2, 5) == 0.86669, "F96 margin")


def reports():
    archive_rows = {r["唯一编号"]: r for r in read(SCI / "F-49ffedfd07ae.csv")}
    data = {}
    for line0 in READINGS.strip().splitlines():
        report, page, mode, wavelength, rms, pv, ratio = line0.split()
        key = report, mode, int(wavelength)
        require(key not in data, key)
        data[key] = int(page), int(rms), int(pv), D(ratio)
    cells = ((2, 4, 6), (3, 5, 7), (8, 9, 10), (11, 12, 13))
    for (report, mode, values), ids in zip(F85, cells, strict=True):
        for wl, n, value in zip(WAVES, ids, values.split(), strict=True):
            p, _, _, S = data[report, mode, wl]
            text = archive_rows[f"S04-B2-P078-L004-{n:03d}"]["科学命题"]
            desc = f"图85 C{report} p{p} {mode} {wl}nm Strehl="
            require(text.startswith(desc) and D(text[len(desc):]) == S == D(value), text)
    n = 1
    for rid, row in zip(("C020", "C021", "C022", "C023"), F88, strict=True):
        _, foci = FOCI[rid]
        require(row[:3] == foci and row[3] == max(foci) - min(foci), rid)
        for k, value in zip((*WAVES, "跨度"), row, strict=True):
            n += 1
            text = archive_rows[f"S03-B2-P086-L001-{n:03d}"]["科学命题"]
            require(text == f"图88 {rid} {k} {value}μm", text)
    for i, wl in enumerate((543, 473)):
        page, rms, pv, ratio = data["023", "对准后WFE", wl]
        # The mapping above is a legacy lookup key. Only the 635 nm
        # section title explicitly says that alignment has taken place.
        body = line(84, 14 + 2*i).split("｜")
        appendix = line(132, 8 + 2*i).split("｜")
        require(page == 10 + i * 3 and body == ["WFE", str(wl), str(rms), str(pv), str(ratio)], body)
        require(appendix[1:] == ["2016-40002", str(wl), "WFE", *body[2:]], appendix)


def sample():
    root = ElementTree.parse(plate(94))
    values = [node.text for node in root.iter(NS+"text") if node.get("x") == "800"]
    require(values == ["0.966", "0.980", "0.883"] ==
            [line(94, i) for i in (12, 14, 16)], "F94 order")
    widths = [D(rect.get("width")) for rect in root.iter(NS+"rect") if rect.get("x") == "250"]
    require(widths[::2] == [530]*3, "F94 reference bars")
    for value, width in zip(values, widths[1::2], strict=True):
        require(abs(D(value)*530 - width) <= D("0.05"), value)
    require("31958612" in line(94, 9) and "PST TLT；波长未列" in line(133, 23)
            and line(133, 23).endswith(values[0]), "ZYGO")
    for i, (p, j, wl, rms, pv) in enumerate(((133, 24, "532", ".023", ".148"),
                                            (134, 2, "632.8", ".056", ".359")), start=1):
        row = line(p, j).split("｜")
        require(row[1:3] == ["D155-01", wl] and "去tilt、defocus" in row[3], row)
        require([D(s) for s in row[4:]] ==
                [round(D(wl)*D(a), 3) for a in (rms, pv)] + [D(values[i])], row)
    require(D(values[1])-D(values[2]) == D("0.097"), "reported difference")


def compare(panel, ref, region, expected):
    from PIL import Image, ImageChops, ImageStat
    a = panel.crop(region)
    b = ref.resize(a.size, Image.Resampling.LANCZOS)
    diff = sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
    require(abs(diff - float(expected)) < 0.01, (region, diff))
    print("RGB MAE", region, f"{diff:.3f}")


def images(sources, folder):
    from PIL import Image
    import pymupdf
    panels = {n: Image.open(plate(n)).convert("RGB") for n in (89, 103, 104)}
    with pymupdf.open(archive("F-541271cb8663")) as pdf:
        pix = pdf[10].get_pixmap()
        page = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        compare(panels[89], page, (167, 0, 525, 463), "6.866")
    for r in sources:
        f = (archive("F-" + r["SHA256"][:12]) if r["图号"] == "94"
             else folder / (r["来源键"] + ".jpg"))
        require(sha256(f.read_bytes()).hexdigest() == r["SHA256"], f)
        with Image.open(f) as img:
            require(f"{img.width}×{img.height}" == r["像素"], f)
            if r["拼图内框px"]:
                compare(panels[int(r["图号"])], img.convert("RGB"),
                        tuple(map(int, r["拼图内框px"].split())), r["通道平均绝对差"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", type=Path)
    args = parser.parse_args()
    for n in (80, 83, 84, 85, 86, 88, 89, 94, 96, 103, 104):
        plate(n)
    geometry()
    reports()
    sample()
    sources = read(FIG / "reading-sources.csv")
    expect = ["162003", "162004", "162005", "J09", "J08", "J12", "J13", "J15"]
    require([r["来源键"] for r in sources] == expect, "figure sources")
    origin = next(r for r in read(ROOT / "review/independent/pass2-first.csv")
                  if r["证据键"] == "162003｜162004｜162005")
    require(origin["对应来源"].split("｜") == [r["原址"] for r in sources[:3]], "155 URLs")
    for r in sources[:3]:
        path = archive("F-" + r["SHA256"][:12])
        require(sha256(path.read_bytes()).hexdigest() == r["SHA256"], r["来源键"])
    for r in sources:
        require(re.fullmatch("[0-9a-f]{64}", r["SHA256"]) and r["原址"].startswith("https://"), r)
    if args.images:
        images(sources, args.images)
    print("PASS 11 plate hashes, 12 peak ratios, 16 focus readings, TS rows, "
          "155 mm conversions, full-frame geometry and four Rayleigh angles.")


if __name__ == "__main__":
    main()
