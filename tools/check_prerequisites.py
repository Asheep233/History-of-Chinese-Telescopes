"""Trace explicit S-D prerequisites and recalculate the quantities that change interpretation."""
import argparse
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re

from check_originals import ROOT, read, require

REVIEW = ROOT / "review"
OUT = REVIEW / "decisions"
RAW = ROOT / "originals/review"


def dependencies():
    source = {r["唯一编号"]: r for f in ("49ffedfd07ae", "8c003bf338dc")
              for r in read(RAW / f"F-{f}.csv")}
    initial = {r["命题ID"]: r for r in read(OUT / "claims.csv")}
    require(source.keys() == initial.keys() and len(source) == 614, "claim joins")
    links = Counter((p, k) for k, r in source.items() for p in r["前提命题ID"].split("|") if p)
    table = read(OUT / "prerequisites.csv")
    rows = Counter((r["前提命题ID"], r["使用该前提的命题ID"]) for r in table)
    keys = {k for pair in links for k in pair}
    require(rows == links and len(table) == len(rows) == 9 and len(keys) == 16
            and len({b for a, b in rows}) == 8 and len({source[k]["定位ID"] for k in keys}) == 10,
            "explicit prerequisites")
    active = {r["定位ID"]: set(r["依序试读"].split("|")) for r in read(OUT / "conflicts.csv")}
    for r in table:
        a, b = r["前提命题ID"], r["使用该前提的命题ID"]
        x, y = initial[a], initial[b]
        require((r["前提首读"], r["后项首读"], r["后项问题号"]) ==
                (x["独立意见"], y["独立意见"], y["问题号"]) and r["核查时须分开"], b)
        scope = set(re.findall(r"[A-Z]+-[0-9]{3}", r["复查范围"]))
        require(scope <= (active[x["定位ID"]] | active[y["定位ID"]]), b)
    require([(k, initial[k]["问题号"]) for k in keys if source[k]["判定等级"] == "P1"]
            == [("S07-B2-P093-L008-100", "REV-0053")], "P1 prerequisite")
    return source


def quantities(claims, verify):
    # Same origin. Compare absolute residuals using the signed midpoint.
    a = D(700) * 23 * (-10) / 1000
    verify(46, a, "μm")
    verify(47, D(-200) - a, "μm")
    verify(48, D(-200), "μm")
    require(a == -161 and a / 2 == D("-80.5"), "tube")
    for c in (D(0), D(-10), a, D(-200)):
        for f in (-200, -100, (c + a) / 2, -60, 0, 80):
            diff = abs(f - c) ** 2 - abs(f - a) ** 2
            require(diff == (a - c) * (2*f - a - c), "focus residual")
    require(abs(-60 - a) == 101 and abs(-200 - a) == 39, "same direction examples")

    # Diameters in mm, lengths in micrometres. Match each set of cited rows before
    # testing the separate text proposals. Do not switch versions on the old rows.
    for first, alpha in ((1, D("14.3")), (5, D("14.5"))):
        glass = 150 * (-20) * alpha / 1000
        ring = D(150) * (-20) * 23 / 1000
        for i, value in enumerate((glass, ring, ring - glass, (ring - glass)/2), first):
            verify(i, value, "μm")
    verify(51, D("14.3") * 3, "ppm/K")
    for no, replacement, start in (("040", "42.9", 1), ("073", "42.9", 5), ("074", "26.1", 5)):
        record = claims["S06-B2-P081-L001-" + no]
        require(replacement in record["修改建议"] and record["计算ID"].split("|") ==
                [f"CALS06{i:04}" for i in range(start, start+4)], no)
    for gap, result in ((20, "6.9408"), (10, "-3.0546")):
        bore = D(150) + 2 * D(gap) / 1000
        after = gap + (23*bore - D("14.3")*150) * (-20) / 2000
        require(after == D(result), "finite initial gap")

    for n, percent, old, new in ((71, 76, "14.9", "18.5"), (72, 75, "17.2", "23.5")):
        delta = D(new) - D(old)
        verify(n, delta, "kg")
        verify(percent, 100 * delta / D(old), "%")
    verify(74, 100 * ((D(203)/185)**2 - 1), "%")


def travel(verify):
    ft = {r["ID"]: r for r in read(ROOT / "originals/research/F-e0f46d3f46b8.csv")}
    for i, (weight, percent, per_mm) in enumerate(((0, "0.04", 4), (8, "0.27", 27), (20, "0.78", 78))):
        row = ft[f"FT{i+1}"]
        require(f"；{weight}lb；" in row["条件"] and row["原记录"].startswith(f"{percent}% / {per_mm}µm")
                and "04-06 #19" in row["作者日期"], row["ID"])
        converted = D(percent) * 1000 / 100
        verify(33 + 2*i, converted, "μm/mm")
        verify(34 + 2*i, D(per_mm) / 10, "%")
        require(10 * converted == per_mm, "inconsistent by a factor of ten")

    # Separate #14 caliper endpoints from the #19 indicator data.
    require(ft["FT4"]["原记录"] == "14.57→14.95mm" and "20000步" in ft["FT4"]["条件"], "FT4")
    gap = (D("14.95") - D("14.57")) * 1000
    verify(62, gap, "μm")
    nominal = 20000 * D("1.07")
    require(gap == 380 and nominal == 21400 and
            [round(100 * gap / (5*n*nominal), 3) for n in (1, 2)] == [D("0.355"), D("0.178")],
            "conditional denominators")
    edits = {r["提案号"]: r["提议文字"] for r in read(REVIEW / "screening/history-updates.csv")}
    require("4月7日的第19楼" in edits["DAT-003"] and "第14楼显示4月6日" in edits["DAT-004"], "post dates")


def manuals(files):
    import pymupdf
    for path, rev, digest in zip(files, (2, 6), (
            "6b8adb6e3689981df34df51362a82cfb7334396a533db0278ce829c13082cdd3",
            "6f698c2ceaf5e50a24917cc55235bd178594fc6487ef2f46dc1a3d94634ad443"), strict=True):
        data = path.read_bytes()
        require(sha256(data).hexdigest() == digest, f"FTX revision {rev}")
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            page = [" ".join(pdf[n].get_text().split()) for n in (0, 10, 11)]
            require(len(pdf) == 14 and f"Revision {rev}" in page[0] and "#19971 FTX20" in page[0]
                    and "approximately 1 micron" in page[1] and "Steps, Microns, and Millimeters" in page[1]
                    and "Wizard in FocusLynx Commander" in page[2], f"FTX pp. 1, 11, 12 rev {rev}")
    print("PASS two local Optec QuickSync FTX manuals, revisions 2 and 6.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manuals", nargs=2, type=Path, metavar=("REV2", "REV6"),
                        help="also check two local PDFs with PyMuPDF")
    args = parser.parse_args()
    source = dependencies()
    records = read(RAW / "F-24cda2b3acad.csv")

    def verify(n, value, unit):
        row = records[n-1]
        require(row["计算ID"].endswith(f"{n:04}") and row["原单位"] == unit
                and abs(D(row["精确输出"]) - value) < D("1e-10"), row["计算ID"])

    quantities(source, verify)
    travel(verify)
    if args.manuals:
        manuals(args.manuals)
    print("PASS 9 explicit prerequisite links, 16 claims, 10 passages. Version and travel checks only.")


if __name__ == "__main__":
    main()
