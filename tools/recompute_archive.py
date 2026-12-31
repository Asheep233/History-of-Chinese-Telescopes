"""Read-only numerical and transcription audit for S-B and S-D. Standard library.

--write regenerates the new review row ledger. Optional --reports DIR checks
the original AiryLab PDFs in a private folder with filenames C020.pdf, etc.
"""
import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from math import asin, atan2, cos, degrees, exp, hypot, isclose, pi, radians, sin
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/science"
OUT = ROOT / "review/calculations/BD-cells.csv"
AS = 180 * 3600 / pi
K = 3.8317059702075125 / pi  # J1 first positive zero / pi
# Independent readings. T07 report, PDF page, historical lookup key,
# wavelength in nm, RMS & P-V in nm, Strehl. A label is not a finding.
READINGS = """
020 4 原报告§1 635 43 173 .874
020 6 原报告§1 543 57 234 .761
020 9 原报告§1 473 78 340 .429
021 4 WFE 635 37 162 .872
021 5 最佳 635 26 131 .934
021 8 WFE 543 28 122 .901
021 8 最佳 543 21 123 .944
021 11 WFE 473 27 133 .876
021 11 最佳 473 22 129 .918
022 4 裸镜 635 52 220 .763
022 7 裸镜 543 32 156 .873
022 11 裸镜 473 39 153 .761
022 15 加校正镜 635 64 264 .667
022 16 加校正镜 543 39 162 .817
022 17 加校正镜 473 24 125 .870
023 6 到货 635 41 155 .886
023 7 对准后WFE 635 31 127 .910
023 7 最佳 635 17 116 .971
023 10 对准后WFE 543 23 99 .933
023 10 最佳 543 16 98 .965
023 13 对准后WFE 473 39 152 .801
023 13 最佳 473 25 138 .897
039 6 全瞳§3 635 24 104 .947
039 9 全瞳§3 543 15 71 .972
039 12 全瞳§3 473 13 59 .972
"""
# Table of best foci (micrometres), NOT the plot axes.
FOCI = {"C020": (12, (0, -490, 420)), "C021": (14, (0, -160, -110)),
        "C022": (12, (0, 0, -10)), "C023": (17, (0, -20, 10))}
UNITS = {
    "μm": (1e-6, "m"), "μm 绝对值": (1e-6, "m"), "mm": (1e-3, "m"),
    "倍": (1, "1"), "%": (.01, "1"), "kg": (1, "kg"), "角秒": (1/AS, "rad"),
    "N·m": (1, "N·m"), "μm/mm": (.001, "1"), "ppm/K": (1e-6, "K⁻¹"),
    "概率": (1, "1"), "μm/K": (1e-6, "m/K"), "in": (.0254, "m"),
    "kg·m²": (1, "kg·m²"), "px": (1, "px"), "度": (pi/180, "rad"),
    "角秒/px": (1/AS, "rad/px"), "nm": (1e-9, "m"), "比值": (1, "1"),
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def source(suffix, n):
    records = rows(BASE / f"F-{suffix}.csv")
    require(len(records) == n, suffix)
    return records


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def same(x, y, key, absolute=2e-15):
    require(isclose(float(x), float(y), rel_tol=3e-11, abs_tol=absolute),
            f"{key} differs: {x} vs {y}")


def report_tables(folder=None):
    catalog = rows(ROOT / "research/images/F-27bb419bbcd6.csv")
    ids = set(FOCI) | {"C039"}
    refs = {x["文献号"][-4:]: x for x in catalog if x["文献号"].startswith("T07-")}
    for name in sorted(ids):
        ref = refs[name]
        require(ref["原址"].startswith("https://airylab.com/"), name)
        if folder:
            require(sha256((folder / f"{name}.pdf").read_bytes()).hexdigest()
                    == ref["SHA256"].lower(), f"{name} PDF version")
    data = {}
    for line in READINGS.strip().splitlines():
        report, page, label, wave, rms, pv, strehl = line.split()
        data[("C"+report, page, label, wave)] = tuple(map(float, (rms, pv, strehl)))
    require(len(data) == 25, "report keys")
    seen = set()
    for x in source("e59a83a017fa", 25):
        key = tuple(x[k] for k in ("T07编号", "PDF页", "状态", "波长nm"))
        require(key not in seen, key)
        seen.add(key)
        rms, pv, strehl = data[key]
        require((rms, pv, strehl) == tuple(float(x[k]) for k in ("RMS_nm", "PV_nm", "报告S")), key)
        approx = exp(-((2*pi*rms/int(key[-1]))**2))
        same(approx, x["指数估算"], key)
        same(approx-strehl, x["估算减报告"], key)
    return data


def read_b(i, item, refs):
    if i <= 78:
        rid, page, label, wave, col, printed = re.search(
            r"(C0\d\d) p(\d+) (\S+) (\d+)nm (RMS nm|PV nm|Strehl)=(\S+)$", item).groups()
        pos = ("RMS nm", "PV nm", "Strehl").index(col)
        x = refs[rid, page, label, wave][pos]
        require(x == float(printed), item)
        caveat = ""
        if rid == "C023":
            caveat = {"6": "到货", "7": "标题明列对准后，封面另记未校准",
                      "10": "未明列对准后", "13": "未明列对准后"}[page]
        if rid == "C039":
            caveat = "核第3节，页眉编号另记"
        return (x, "比值" if pos == 2 else "nm", f"T07-{rid} p{page} {wave} nm {col}", caveat)
    if i <= 106:
        _, rid, label, printed = item.split()
        page, values = FOCI[rid]
        if label == "跨度":
            x = max(values)-min(values)
        else:
            x = values[("635", "543", "473").index(label)]
        require(f"{x}μm" == printed, item)
        return x, "μm", f"T07-{rid} p{page} {label}", "相对635 nm，三色离散取样"
    raise ValueError(i)


def geometric_b(i, item):
    if i <= 186:
        f, dim = re.search(r" f=(\d+\.?\d*)mm (\S+) ", item).groups()
        f = float(f)
        if dim == "角采样":
            return .00376/f*AS, "角秒/px", f"{f:g}mm 采样", "近轴3.76 μm"
        return degrees(2*atan2(float(dim), 2*f)), "度", f"{f:g}mm 宽{dim}", "直线投影"
    if i <= 193:
        diameter = int(re.fullmatch(r"Rayleigh D=(\d+)mm", item)[1])
        return asin(K*550e-9/(diameter*.001))*AS, "角秒", item, "圆孔550 nm，J₁首零"
    if i <= 197:
        n = int(item[-1])
        x = 50/n if item.startswith("离焦") else 2*K*.55*n
        return x, "μm", item, "50 μm几何离焦" if i % 2 == 0 else "首暗环直径"
    if i == 198:
        return exp(-(pi/7)**2), "比值", item, "小像差指数近似"
    angle = radians(.05)
    return 36000*sin(angle)/cos(angle)/(1, 5, 10, 2)[i-199], "μm", item, "投影宽36 mm，0.05°"


def mechanical_d():
    """Independent grouped reconstruction in original display units, no CSV evaluation."""
    values = []

    def put(note, *xs):
        values.extend((x, note) for x in xs)

    for alpha in (14.3, 14.5):
        lens, cell = [150e-3 * -20 * v for v in (alpha, 23)]
        put("均温，直径与单边分列", lens, cell, cell-lens, (cell-lens)/2)
    for d in (80, 150):
        put("差胀绝对值", d*.2, d*.1)
    for d in (150, 180, 203):
        put("几何相似假设", *(d**p/80**p for p in (1, 2, 3)))
    put("小角1.22，与B首零法有别", *(1.22*550e-6*AS/d for d in (100, 155, 180, 185, 203)))
    put("三次独立同概率假设", .9*.9*.9, .7*.7*.7)
    for reflect in (.04, .005):
        put("忽略吸收及多次反射", *(100*(1-reflect)**n for n in (4, 6)))
    for rate in (.04, .27, .78):
        put("两种读法，须核原单位", 10*rate, 10*rate)
    put("国际常衡磅", *(x*453.59237/1000 for x in (0, 8, 20)))
    for n in (5, 9):
        put("几何与2.44近似分列", 50/n, 2*1.22*.55*n)
    dl = -.7*23*10
    put("同基准，光学端移动另设", dl, -200-dl, -200)
    put("单片灵敏度或体膨胀近似", 14.3+6.7/.43875, 14.1+6.4/.43875, 3*14.3)
    put("单界面正入射或通光比", 100*(.5/2.5)**2, 100*65/67)
    put("按20 K温差求平均", 800/20, 1200/20)
    put("按名义焦比", 125*3.9, 125*8.4)
    put("静力矩取垂直力臂", *(2*9.81*r for r in (.1, .2, 0)))
    put("同载荷同截面悬臂端挠度比", 200**3/100**3)
    put("单位换算", 14950-14570, .074/.0254)
    put("同目镜倍率或同条件焦比平方", 1200/7, 1050/7, 100*150/1050, 64/49)
    put("横臂与点质量惯量", 9.81*2/2, 2/4)
    put("条件质量差，含件与版本待核", 17.10-13.25, 18.5-14.9, 23.5-17.2)
    put("等焦比与口径平方", 203*7-185*7, 100*(203**2-185**2)/185**2)
    put("两种质量基准", 100*6.3/17.2, 100*3.6/14.9)
    put("标称值对读", 1620/206, 206*8, 450+4.5)
    put("名义间隔上下界", 55-3, 55+3)
    angle = pi/3600
    half = 18e3*sin(angle)
    full = 2*half/cos(angle)
    put("投影宽与实体宽分别算", full, full/5, full/5/3.76, half, half/5)
    put("合计载荷", 2+1)
    put("名义焦长或焦比", 1240*4/5, 180*7*4/5, 180*5.6, 998/181)
    put("两个质量口径", 18.7-15)
    put("肩位或间隔差，同参考面", 93.78-75.08, 17-33, 29-17)
    put("同心像场几何与面积比", hypot(18, 12), hypot(22, 16.5),
        27.5-hypot(18, 12), 100*(44*33-36*24)/(36*24))
    loss = .15*20*(23-14.3)/2
    put("仅自由间隙，负值表示干涉", 20-loss, 10-loss)
    put("两个基准分支，未裁定", 18.5-14.9, 14.9-14.9)
    require(len(values) == 103, "D groups")
    return values


def generate(folder):
    refs = report_tables(folder)
    manuscript = {x["定位ID"]: x["原文合行"] for x in source("bddb7fee13b6", 2318)}
    bs = source("35c86dd6b906", 91)
    bsi = {x["项"]: x for x in bs}
    ds = source("f6e06073b67f", 23)
    dsi = {int(x["复算行序从1起"]): x for x in ds}
    require(len(bsi) == 91 and len(dsi) == 23, "SI keys")
    used = set()
    out = [["计算ID", "命题ID", "项目或原页", "单位", "重新读取或复算", "换算值",
            "换算单位", "历史报告值", "报告减本次", "显示半格", "复核范围", "说明"]]
    dcalc = mechanical_d()
    for group, archive in [("B", source("b6c5c7ed4bbd", 202)), ("D", source("24cda2b3acad", 103))]:
        for i, r in enumerate(archive, 1):
            cid = r["计算ID"]
            require(cid.endswith(f"{i:04}"), cid)
            item = r["输入值及来源"]
            if group == "D":
                x, note = dcalc[i-1]
                key = r["推导及量纲"]
                unit = r["原单位"]
            elif i > 106:
                x, unit, key, note = geometric_b(i, item)
                require(unit == r["原单位"], cid)
            else:
                x, unit, key, note = read_b(i, item, refs)
            # Preserve printed zeroes. Half a display step tests formatting only.
            show = r["报告值"].split()[0]
            if group == "B" and 107 <= i <= 186:
                loc = re.fullmatch(r"S\d\d-(B2-P\d+-L\d+)-\d+", r["命题ID"])[1]
                model, f, ff, mf, px = manuscript[loc].split("｜")
                column = (i-107) % 5
                slots = ff.split(" × ") + mf.split(" × ") + [px]
                require(show == slots[column] and item.startswith(f"{model} f={f}.0mm "), cid)
                require(key == f"{f}mm " + ("宽36", "宽24", "宽44", "宽33", "采样")[column], cid)
            delta = float(show)-x
            half = float(Decimal("0.5").scaleb(Decimal(show).as_tuple().exponent))
            factor, base = UNITS[unit]
            converted = x*factor
            same(x, r["精确输出"], cid, 1e-10)
            if group == "D":
                # A pixel count retains its count unit, it is not an SI length.
                same(converted, r["SI值"], cid, 2e-14)
                if i in dsi:
                    for col in ("SI重算", "原式转SI"):
                        same(converted, dsi[i][col], cid, 2e-14)
                kind = "复算并核SI栏" if unit != "px" else "像素计数"
            elif i <= 106:
                kind = "三色跨度" if "跨度" in item else "原栏核读"
                half = 0
                require(float(show) == x, cid)
            else:
                s = bsi[key]
                used.add(key)
                require(s["SI单位"] == base, cid)
                same(s["SI值"], converted, cid)
                same(s["显示值未舍入"], x, cid)
                same(s["目标舍入值"], show, cid)
                same(s["显示差"], -delta, cid, 1e-10)
                same(r["残差"], delta, cid, 1e-10)
                kind = "复算并核SI栏"
                if float(s["半末位"]) != half:
                    note += f"；SI辅表半格{s['半末位']}，从严按原印数"
            require(abs(delta) <= half+1e-10, f"{cid}: rounding {delta} vs {half}")
            out.append([cid, r["命题ID"], key, unit, f"{x:.11g}", f"{converted:.11g}", base, show,
                        "0" if abs(delta) < 1e-10 else f"{delta:.7g}", f"{half:g}", kind, note])
    require(used == set(bsi), "unused B SI row")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--reports", type=Path, help="optional local C020.pdf etc.")
    args = parser.parse_args()
    data = generate(args.reports)
    text = StringIO(newline="")
    csv.writer(text, lineterminator="\n").writerows(data)
    if args.write:
        OUT.write_bytes(text.getvalue().encode())
    require(OUT.read_text(encoding="utf-8") == text.getvalue(), f"stale {OUT.name}")
    loose = sum("从严" in x[-1] for x in data)
    print(f"PASS 202 B + 103 D, 25 WFE rows, 4 focus tables, 91 + 23 SI rows, {loose} tightened cells")
    if args.reports:
        print("PASS 5 original PDF digests")


if __name__ == "__main__":
    main()
