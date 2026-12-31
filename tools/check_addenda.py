"""Numerical checks for proposed repairs, including an optional SVG reading proof.

With --proof write an original chart to stdout (UTF-8). Neither the draft nor
any figure file is modified. Inputs are the existing report readings, not
pixel measurements or extrapolations between wavelengths.
"""
import argparse
from decimal import Decimal as D
from html import escape
from math import hypot, isclose
import sys
from xml.etree import ElementTree as ET

from recompute_archive import ROOT, FOCI, report_tables, require, rows

DIR = ROOT / "review/screening"
WAVES = ("635", "543", "473")
SCOPES = {"C020": "150/1200 普消", "C021": "80 ED", "C022": "Esprit 150", "C023": "TS 150"}
TS_ROWS = (
    ("到货原波前", "Zonal", (("6", "到货"), None, None)),
    ("原波前", "Zonal", (("7", "对准后WFE"), ("10", "对准后WFE"), ("13", "对准后WFE"))),
    ("最佳焦点", "Modal Zernike", (("7", "最佳"), ("10", "最佳"), ("13", "最佳"))),
)


def proposals():
    data = rows(DIR / "science-extra.csv")
    patches = {r["提案号"]: r for r in data}
    require(len(patches) == len(data), "duplicate patch ID")
    original = {r["定位ID"]: r["原文合行"] for r in rows(ROOT / "research/science/F-bddb7fee13b6.csv")}
    old = {r["建议号"]: r for r in rows(ROOT / "review/decisions/science-changes.csv")}
    seen = set()
    for key, r in patches.items():
        loc = r["定位ID"]
        a, b = r["原片段"], r["提议文字"]
        require(a and original[loc].count(a) == 1 and b.strip() and b != a, key)
        require(r["依据键"] and r["理由或反证"] and
                (r["编辑"], r["写回"], r["回归"]) == ("待编辑裁定", "未写回", "未回归"), key)
        for prev in filter(None, r["替代旧建议"].split("|")):
            require(prev not in seen and old[prev]["拟改定位ID"] == loc, (key, prev))
            seen.add(prev)
        if loc != "B2-P133-L003":
            require(a.count("｜") == b.count("｜") and "↵" not in b, (key, "shape"))
    return {k: r["提议文字"] for k, r in patches.items()}, original


def glass(patches):
    # ng, nF, nd, nC. Preserve precision and the distinction between D and d.
    five = tuple(map(D, ("1.45331", "1.45071", "1.44734", "1.44585")))
    six = tuple(map(D, ("1.453310", "1.450709", "1.447341", "1.445849")))
    for (g, f, d, c), pgf in ((five, "0.534979"), (six, "0.535185")):
        delta = f - c
        vd, p = (d - 1) / delta, (g - f) / delta
        require(f"{p:.6f}" == pgf and delta == D(".00486"), (p, delta))
        require(patches["LAB-004"] ==
                f"OK-4｜LZOS｜{d:.5f}｜约{vd:.2f}｜{delta:.5f}｜约{p:.3f}", "OK-4")
    big_d, e, fp, cp = map(D, ("1.447303", "1.448500", "1.450984", "1.446084"))
    require(round((big_d - 1) / delta, 2) == D("92.04"), "VD")
    # Explicit counter-checks. Neither result should populate the book's columns.
    require(fp - cp == D(".004900") != D(".00488"), "GOST tables 3 and 2")
    require(round((e - 1) / (fp - cp), 2) == D("91.53"), "ve from table 3")
    require(round((g - f) / (fp - cp), 4) == D(".5308"), "alternative denominator")


def geometry(patches):
    for diam, focal, eyepiece, fixed_mag, fixed_pupil in (
            (80, 600, 15, 67, 1.2), (100, 900, 18, 100, 1.0)):
        require(round(focal / 9) == fixed_mag and isclose(diam * 9 / focal, fixed_pupil),
                "9 mm eyepiece")
        require(diam * eyepiece / focal == 2, "2 mm exit pupil")
    require("改换目镜" in patches["GEO-001"], "eyepieces")
    require(770 - 655 == 115 and "655毫米" in patches["OPT-002"].split("天虎110ED")[0],
            "figure 32 order")
    for diameter, ratio, focal in ((70, 6, 420), (80, 7, 560), (102, 7, 714), (110, 7, 770)):
        require(diameter * ratio == focal and str(focal) in patches["OPT-001"], focal)

    # One thin lens; all field azimuths up to image height h.
    def clear(z, h, decenter=0, f=480, radius=40):
        require(0 <= z <= f and h >= 0, "domain")
        return (1 - z/f) * radius + z/f * h + abs(decenter)

    corner = hypot(36, 24) / 2
    require(clear(0, corner) == 40 and clear(480, corner) == corner, "end planes")
    require(clear(240, 0) == 20 and clear(240, 10) == 25 < clear(240, corner), "vignetting")
    require(round(2 * clear(240, corner), 2) == 61.63, "clear diameter")
    require(round(2 * clear(240, corner, -1), 2) == 63.63, "offset bound")
    # One meridional ray actually reaches the limiting radius.
    for height in (0, 10, corner):
        rays = [(x + height) / 2 for x in (-40, 40)]
        require(max(map(abs, rays)) == clear(240, height), "marginal rays")


def report_values(patches, original):
    readings = report_tables()
    block = [r.split("｜") for r in patches["LAB-006"].split("↵")]
    require(len(block) == 4 and all(len(r) == 7 for r in block), "LAB-006 layout")
    first = block[0]
    require(first[:3] == ["SW150/1200普消", "2010-44001", ""] and first[4:] == [""]*3
            and "145 mm" in first[3] and "140 mm" in first[3], "C020 entry")
    for cells, page, wave in zip(block[1:], ("4", "6", "9"), WAVES):
        require(cells[:3] == [first[0], f"2010-44001 第{page}页", wave] and "140 mm" in cells[3]
                and tuple(map(float, cells[-3:])) == readings["C020", page, "原报告§1", wave],
                ("LAB-006", page, wave))
    # Transpose the three display rows back into the source's per-wavelength order.
    values = {}
    for i, (_, _, columns) in enumerate(TS_ROWS):
        for wave, spec in zip(WAVES, columns):
            if spec:
                values[wave, i] = readings[("C023", *spec, wave)]
    require(len(values) == 7, "C023 cells")
    ordered = sorted(values, key=lambda k: (WAVES.index(k[0]), k[1]))
    for row, key in enumerate(ordered):
        wave, v = key[0], values[key]
        appendix = f"B2-P132-L{5 + row:03}"
        main_text = f"B2-P084-L{11 + row:03}" if row < 6 else "B2-P085-L002"
        for loc, col in ((appendix, 2), (main_text, 1)):
            cells = original[loc].split("｜")
            require(cells[col] == wave and tuple(map(float, cells[-3:])) == v, loc)
    require(list(FOCI) == list(SCOPES) and all(v[0] == 0 for _, v in FOCI.values()), "red origins")
    require([max(v) - min(v) for _, v in FOCI.values()] == [910, 160, 10, 30], "focus spans")
    return values


def proof(values):
    """Produce a single accessible proof, with numeric columns even for near-zero offsets."""
    ink, muted, teal, blue = "#142e42", "#415d6a", "#00745e", "#235cbe"
    bits = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 902" width="1160" height="902"'
            ' role="img" aria-labelledby="title description" xml:lang="zh-CN">',
            '<title id="title">图 87 与图 90 读数校样</title>',
            '<desc id="description">四台镜各以自己的红光焦点为零。TS 150 有七项斯特列尔比，'
            '只有红光有到货对照。见各行数值和页码。</desc>',
            '<rect width="1160" height="902" fill="#fff"/>',
            '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">']
    add = bits.append

    def label(x, y, text, size=18, color=ink, anchor="start", bold=False):
        add(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}"'
            f' font-weight="{650 if bold else 400}">{escape(str(text))}</text>')

    def line(x1, y1, x2, y2, color="#d7e3e8", width=1):
        add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    def x(v):
        return 535 + v * .52

    def signed(v):
        return (f"{v:+d}" if v else "0").replace("-", "−")

    label(40, 42, "折射镜篇    /    读数校样     01", 16, teal, bold=True)
    label(1120, 42, "审读用   ·   未写入书稿", 16, muted, "end")
    label(40, 90, "图 87    各色最佳焦点相对红光的位置", 26, bold=True)
    label(40, 127, "每台单设 635 nm 零点，正负号沿用报告。读数与横轴均以微米计。", 17, muted)
    label(904, 166, "●   543 nm", 17, teal, "middle", True)
    label(1050, 166, "◆   473 nm", 17, blue, "middle", True)
    for tick in (-500, -250, 0, 250, 500):
        label(x(tick), 166, signed(tick), 16, muted, "middle")
        line(x(tick), 178, x(tick), 442, muted if tick == 0 else "#d7e3e8", 2 if tick == 0 else 1)
    for i, (key, (page, (_, green, short))) in enumerate(FOCI.items()):
        y = 211 + i * 66
        label(40, y - 1, SCOPES[key], 18, bold=True)
        label(40, y + 21, f"{key}   ·   第 {page} 页", 15, muted)
        for offset, color, side, col in ((green, teal, -10, 904), (short, blue, 10, 1050)):
            a, b = x(offset), y + side
            line(x(0), b, a, b, color, 3)
            if side < 0:
                add(f'<circle cx="{a}" cy="{b}" r="5" fill="{color}"/>')
            else:
                add(f'<path d="M{a} {b-6} l6 6 -6 6 -6 -6z" fill="{color}"/>')
            label(col, y + 6, signed(offset), 21, color, "middle", True)
    label(40, 470, "C020 标称 150/1200，实际瞳径 145 mm，测量瞳径 140 mm。三色取样不代表连续光谱。", 16, muted)
    line(40, 501, 1120, 501)
    label(40, 546, "图 90    TS 150/1000 的单色斯特列尔比", 26, bold=True)
    label(40, 582, "C023    /    AiryLab 2016-40002    /    报告 第 3.1–3.4 节", 16, muted)
    label(56, 622, "报告栏", 17, muted, bold=True)
    label(300, 622, "处理方式", 17, muted, bold=True)
    for j, (wave, source) in enumerate(zip(WAVES, ("6、7", "10", "13"))):
        label(615 + j * 200, 622, f"{wave} nm  ·  第 {source} 页", 16, muted, "middle", True)
    for i, (name, mode, _) in enumerate(TS_ROWS):
        y = 664 + i * 52
        line(40, y - 31, 1120, y - 31)
        label(56, y + 3, name, 19, bold=True)
        label(300, y + 3, mode)
        for j, wave in enumerate(WAVES):
            v = values.get((wave, i))
            note = " *" if not j and i else ""
            label(615 + j * 200, y + 3, f"{v[-1]:.3f}{note}" if v else "未列",
                  20 if v else 16, ink if v else muted, "middle", bool(v))
    line(40, 790, 1120, 790)
    label(40, 827, "*  仅红光第 7 页的小标题明列对准后。绿、蓝两色无到货对照。空缺不能按零读。", 17, muted)
    label(40, 860, "最佳焦点栏还改变了处理方式。不能把差值全归于移动焦面，也不能合成为宽带结果。", 17, muted)
    add("</g></svg>")
    return "\n".join(bits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", action="store_true", help="print SVG only")
    args = parser.parse_args()
    patches, original = proposals()
    geometry(patches)
    glass(patches)
    values = report_values(patches, original)
    chart = proof(values)
    elements = list(ET.fromstring(chart).iter())
    words = [e for e in elements if e.tag.endswith("}text")]
    zero, = [e for e in words if e.text == "0" and e.get("y") == "166"]
    axis, = [e for e in elements if e.tag.endswith("}line") and e.get("y1") == "178"
             and e.get("stroke-width") == "2"]
    require(float(axis.get("x1")) == float(zero.get("x")) and zero.get("text-anchor") == "middle",
            "zero alignment")
    require(sum(e.text == "未列" for e in words) == 2 and
            sum(e.text.endswith(" *") for e in words) == 2, "alignment notes")
    if args.proof:
        sys.stdout.buffer.write((chart + "\n").encode("utf8"))
    else:
        print(f"PASS {len(patches)} science proposals, pupil and baffle geometry, OK-4, "
              "4 focus series, 7 TS cells, 3 SW rows and SVG labels")


if __name__ == "__main__":
    main()
