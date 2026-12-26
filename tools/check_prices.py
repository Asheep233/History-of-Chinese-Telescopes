"""Recompute price comparisons with unrounded denominators and reconcile two reported margins."""
import argparse
from decimal import Decimal as D, ROUND_HALF_UP
import re

from check_bibliography import ROOT, S00, SOURCE, read, require

TEXT = {r["定位ID"]: r["原文合行"] for r in read(S00)}
BASE = {r["研究截面"]: r for r in read(ROOT / "research/topics/F-5cfdb8f6ae98.csv")}
ANNEX = read(ROOT / "research/industry/F-b433ae7dbdd0.csv")
RAW = read(ROOT / "research/topics/F-2f8279f15a39.csv")
WAGE = "中国城镇单位/非私营年工资CNY"
PRIVATE = "中国私营年工资CNY"
INCOME = "中国人均可支配收入CNY"
US = "美国SSA年工资指数USD"


def excerpt(page, line):
    return TEXT[f"B2-P{page:03}-L{line:03}"]


def cells(page, line):
    return excerpt(page, line).split("｜")


def rounded(x, n):
    return str(D(x).quantize(D(1).scaleb(-n), rounding=ROUND_HALF_UP))


def months(value, year, field, n=3):
    return rounded(D(value) * 12 / D(BASE[str(year)][field]), n)


def provenance():
    directory = ROOT / "review/screening"
    sources = read(directory / "price-sources.csv")
    old = {r["模块内键"] for r in read(SOURCE)} | {"T07-C010"}
    require([r["键"] for r in sources] == [f"Q{n:02}" for n in range(1, 50)], "source keys")
    for r in sources:
        key, digest = r["键"], r["SHA256"]
        require(r["网址"].startswith(("http://", "https://")) and r["原件定位"], key)
        require(not r["关联旧键"] or r["关联旧键"] in old, key)
        require((not digest and not r["响应字节"]) or
                (re.fullmatch(r"[0-9a-f]{64}", digest) and int(r["响应字节"]) > 0), key)
    t07 = read(ROOT / "research/images/F-d47d957d3b1c.csv")
    require(sources[18]["SHA256"] == sources[19]["SHA256"] ==
            next(r["SHA256"] for r in t07 if r["编号"] == "T07-C010"), "duplicate filing")
    changes = read(directory / "price-changes.csv")
    keys = {r["键"] for r in sources}
    for n, r in enumerate(changes, 1):
        key = f"PRC-{n:03}"
        require(r["提案号"] == key and set(r["依据键"].split("|")) <= keys, key)
        require(TEXT[r["定位ID"]].count(r["原片段"]) == 1, key)
        require(r["提议文字"] and r["提议文字"].count("｜") == r["原片段"].count("｜"), key)
    require(len(changes) == 30, "price proposals")


def check_annex():
    names = "年度 市场 品牌型号 附件 币种 金额 性质 工资月数".split()
    header = "年度 市场 型号 附件 币种 金额 性质 工资月数".split()
    require(cells(129, 4) == cells(130, 1) == header, "repeated header")
    require(len(ANNEX) == 30, "price annex")
    for i, row in enumerate(ANNEX):
        page, line = (129, 5 + i) if i < 13 else (130, i - 11)
        fields = [s.replace(" ", "") for s in cells(page, line)]
        require(fields == [row[c].replace(" ", "") for c in names], (page, line))
        require(row["来源"], (page, line))
    # Transcribed independently in publication order, not sorted by price.
    meteor = [(60, 367, 217500), (78, 630, 435000), (90, 500, 638500),
              (102, 820, 667000), (75, 500, 348000)]
    for j, (diam, focal, amount) in enumerate(sorted(meteor, key=lambda r: r[-1])):
        model, dimensions, listed = cells(23, 6 + j)
        require(str(diam) in model and dimensions == f"{diam}／{focal}", model)
        require(listed == f"{amount:,}" and cells(130, 6 + j)[4:6] == ["HUF", str(amount)], model)
    require(435000 - 348000 == 87000 and D(87000) / 435000 == D(".2"), "FS 78")
    # T05-S070, PDF 7. Keep the paired 150 mm instruments distinct.
    pentax = [
        ("150SD", 150, 1800, 65, "28", 2680000), ("150SDP", 150, 960, 88, "20", 2480000),
        ("125SDP", 125, 800, 88, "10", 880000), ("105SDP", 105, 670, 88, "6", 450000),
        ("100SDUF II", 100, 400, 88, "4.2", 330000), ("75SDHF", 75, 500, 70, "2.2", 108000)]
    for j, (name, diam, focal, circle, mass, yen) in enumerate(reversed(pentax)):
        row = cells(24, 5 + j)
        ratio = rounded(D(focal) / diam, 1).removesuffix(".0")
        require(row == [name, f"{diam}／{focal:,}", ratio, str(circle), mass, f"{yen:,}"], name)
        listed = cells(130, 11 + j)
        require(listed[4:6] == ["JPY", str(yen)] and name in listed[2], name)
        require(("含铝箱" in listed[3]) == (name in ("100SDUF II", "125SDP")), name)
    parts = [108000, 33000, 33000, 8000, 180000, 20000, 4800]
    bundle = int(cells(130, 17)[5])
    require(sum(parts) == 386800 and bundle == 330000 and sum(parts) - bundle == 56800, "set")
    require(rounded(D(bundle) / parts[0], 2) == "3.06" and 1800 - 960 == 840, "ratios")
    require(cells(130, 18)[5] == "450000" and "铝箱另计3.3万" in excerpt(23, 1), "105SDP")
    require(D(122190) / 100 == D("1221.90") and D(11571) / 100 == D("115.71"), "HOYA")
    print("HUF 87000 / 435000 = 20%. JPY 386800 - 330000 = 56800. 150SD - 150SDP = 840 mm.")


def check_wages():
    awi = ["34064.95", "35648.55", "41673.83", "48642.15", "55628.60", "72800.33"]
    for year, expected in zip(("2003", "2004", "2010", "2016", "2020", "2026"), awi):
        require(D(BASE[year][US]) == D(expected), year)
        require(BASE[year]["实际统计年份"] == ("2025" if year == "2026" else year), year)
    china = {"2003": ("14040", "", "8472.2"), "2004": ("16024", "", ""),
             "2010": ("37147", "", "19109.4"), "2016": ("67569", "42833", "23821"),
             "2020": ("97379", "57727", "32189"), "2026": ("129441", "71590", "43377")}
    for year, values in china.items():
        require(tuple(BASE[year][c] for c in (WAGE, PRIVATE, INCOME)) == values, year)
    for i, (d, f, amount) in enumerate([(80, 900, 850), (102, 1000, 3100), (102, 500, 3300)]):
        row = cells(7, i + 8)
        require(row[0].startswith(f"{d}/{f} ") and row[1] == RAW[i + 2]["金额"] == str(amount), row)
        require(row[2:] == [rounded(D(f) / d, 2), months(amount, 2010, WAGE, 2),
                          months(amount, 2010, INCOME, 2)], row)
        require(months(10 * amount, 2010, WAGE, 1) in excerpt(7, 11), row)
    require(months(850, 2010, WAGE) == "0.275" and cells(130, 5)[7] == "未换算", "round once")
    for i, (year, amounts) in enumerate([(2003, [429]), (2010, [499]), (2016, [649]),
                                         (2020, [825, 765]), (2026, [1080])]):
        row = cells(68, 9 + i)
        require(row[0] == str(year) and row[2] == " / ".join(map(str, amounts)), year)
        computed = [months(x, year, US) for x in amounts]
        require(row[3] == " / ".join(computed) + ("（2025分母）" if year == 2026 else ""), row)
    for i, (year, price) in enumerate(((2003, 429), (2004, 499))):
        require(cells(130, 3 + i)[7] == months(price, year, US), year)
    for name in (WAGE, INCOME):
        require(months(6500, 2016, name) in excerpt(69, 2), name)
    for name in (WAGE, PRIVATE):
        values = [months(p, 2016, name, 2) for p in (2200, 2600, 2300)]
        require("、".join(values) in excerpt(70, 5), name)
    require(months(4000, 2004, WAGE) == "2.996", "hypothetical baseline")
    regular, sale = [825, 950, 1925, 2350, 3200], [765, 890, 1775, 2150, 2950]
    text = excerpt(68, 14) + excerpt(69, 1)
    require(all("、".join(map(str, a[:4])) in text and str(a[4]) in text for a in (regular, sale)),
            "2020 ad")
    require(regular[-1] - regular[-2] == 850 and sale[-1] - sale[-2] == 800, "DX")
    print("Monthly equivalents, rounded once: CNY 850 -> 0.27 or 0.275. CNY 6500 ->",
          months(6500, 2016, WAGE), months(6500, 2016, INCOME))


def check_exchange():
    for rate, expected in (("238.4673", "41.93"), ("128.1742", "78.02")):
        value = D(10000) / D(rate)
        require(rounded(value, 2) == expected, rate)
        require(rounded(D(10000) / D(rounded(rate, 2)), 2) == expected, rate)
        require(rounded(rate, 2) in excerpt(20, 7), rate)
        print("USD per JPY 10000 at", rate, "JPY/USD:", rounded(value, 6), "->", expected)
    require("41.94升至78.02" in excerpt(20, 7), "baseline exchange wording")


def check_bosma():
    # Printed pp. 76, 148–150 and 185. Assume a common perimeter and rounding
    # to 0.01 percentage point. 0.005 pp = 0.00005 as a gross-profit fraction.
    inputs = [
        ("2012", "28979462.12", "67785043.06", "96764505.18", "75601259.24", "18.00", "30.92", True),
        ("2013", "27886964.95", "84398725.34", "112285690.29", "87559151.34", "19.52", "28.67", False),
        ("2013", "27886964.95", "84398725.34", "112285690.29", "87559151.34", "19.52", "29.59", True)]
    for year, a, b, c, d, e, f, compatible in inputs:
        domestic, overseas, total, cost, exp_rate, home_rate = map(D, (a, b, c, d, e, f))
        require(domestic + overseas == total, year)
        gross = total - cost
        difference = (domestic * home_rate + overseas * exp_rate) / 100 - gross
        limit = total * D(".00005")
        require((abs(difference) <= limit) == compatible, (year, f))
        low, high = [(100 * gross - overseas * (exp_rate + sign * D(".005"))) / domestic
                     for sign in (1, -1)]
        print(year, f, "gross", gross, "residual", rounded(difference, 2), "max", rounded(limit, 2),
              "domestic rate range", rounded(low, 4), rounded(high, 4), "compatible", compatible)
    require("30.92%和28.67%" in excerpt(65, 1), "baseline disclosure")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--annex", action="store_true", help="also print source keys in appendix order")
    args = parser.parse_args()
    provenance()
    check_exchange()
    check_annex()
    check_wages()
    check_bosma()
    if args.annex:
        for i, r in enumerate(ANNEX):
            print(f"B2-P129-L{i + 5:03}" if i < 13 else f"B2-P130-L{i - 11:03}",
                  r["品牌型号"], r["币种"], r["金额"], r["来源"])
    print("PASS 30 appendix rows, 11 catalog cross-checks, prices, wage ratios and rounding tests.")
