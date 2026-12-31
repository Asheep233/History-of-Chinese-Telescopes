"""Check the FACT-04 price concordance offline. No manuscript writes."""
import argparse
from collections import Counter
from hashlib import sha256
import re

from check_bibliography import ROOT, S00, SOURCE, read, require

HERE = ROOT / "review/screening"
AUDIT = HERE / "FACT-04-ch15-19.csv"
HEADER = ("编号 原文定位 原文主张 对象 类别 金额 币种 资料日期 依据键 原址 "
          "原始证据 反证 可信程度及理由 修改建议 沿用").split()
UNITS = {"美元": "USD", "欧元": "EUR", "元": "CNY"}
# In 89.6 and 70.9 several numbers share the unit printed after the last.
MONEY = re.compile(r"(\d+(?:[和/]\d+)*)\s*(美元|欧元|元)")
DELTA = {4: (2, 1), 5: (3, 2), 19: (13, 10), 20: (13, 11)}
SOURCES = (["E/99|E/96"] * 5 + ["A/N19|A/N63", "A/N19|A/N65", "A/N20", "B/N40|E/62"]
           + ["C/C-N69|E/66"] * 11)
# Keep the order of the manuscript within each group except for the two cross-references.
LABELS = ["标准版", "双片高档", "三片档", "双片高档减", "三片档减", "180EDT", "206EDF",
          "CFF 180", "SQA130", "80 ED APO", "80 APO", "80 APO PRO", "80 ED APO 套装",
          "80 ED APO", "80 ED APO 套装", "信达 80ED", "信达 100ED", "信达 120ED",
          "套装减同款", "套装减80 APO"]


def extract(lines):
    result = Counter()
    for k, text in lines.items():
        for group, unit in MONEY.findall(text):
            result.update((k, value, UNITS[unit]) for value in re.split("[和/]", group))
    return result


def check(rows, lines):
    require(len(lines) == 319 and len(rows) == 20, "scope")
    require(list(rows[0]) == HEADER, "header")
    refs = {(r["模块内键"], r["原址"]) for r in read(SOURCE)}
    prior = {r["复核编号"]: r for r in read(ROOT / "review/independent/catalog-input.csv")}
    prices = Counter()
    for n, row in enumerate(rows, 1):
        key = f"F04-{n:02d}"
        require(row["编号"] == key and set(row) == set(HEADER)
                and all(v and v.strip() for v in row.values()), key)
        k, value, unit = row["原文定位"], row["金额"], row["币种"]
        require(k in lines and lines[k].count(row["原文主张"]) == 1, key + " quotation")
        require(LABELS[n - 1] in row["对象"] and value.isdecimal() and unit in UNITS.values(),
                key + " model/amount")
        require(row["依据键"] == SOURCES[n - 1], key + " source keys")
        keys, links = row["依据键"].split("|"), row["原址"].split("|")
        if len(links) == 1:
            links *= len(keys)
        require(len(keys) == len(links) and all(pair in refs for pair in zip(keys, links)),
                key + " source URL")
        if n <= 18:
            require(value in row["原文主张"] and row["类别"] != "复算", key + " quoted amount")
            prices[k, value, unit] += 1
        if n in DELTA:
            a, b = (rows[i - 1] for i in DELTA[n])
            require(row["类别"] == ("原文价差" if n <= 5 else "复算") and
                    all(x["原文定位"] == k and x["币种"] == unit and x["原址"] == row["原址"]
                        for x in (a, b)), key + " incompatible operands")
            require(int(a["金额"]) - int(b["金额"]) == int(value), key + " subtraction")
    require(prices == extract(lines) and sum(prices.values()) == 18, "coverage")
    for n, old in ((10, "K062"), (11, "K061"), (12, "K064"), (13, "K063")):
        r, source = rows[n - 1], prior[old]
        require(old in r["沿用"] and r["金额"] == source["价格元"] and
                r["对象"] == "裕众 " + source["对象"].replace("APO套装", "APO 套装")
                and r["原文定位"] in source["正文定位"].split("|"), old)
    for n, other in ((14, 10), (15, 13)):
        cross, original = rows[n - 1], rows[other - 1]
        require(cross["原文定位"] == "B2-P070-L009" and original["编号"] in cross["对象"]
                and all(cross[field] == original[field] for field in ("金额", "币种", "原址", "资料日期")),
                "70.9 / 111.6")
    values = [r["金额"] for r in rows]
    require(values[:3] == ["2250", "2800", "6400"] and values[15:18] == ["6750", "7500", "15500"],
            "shared units and order")
    return {k for k, _, _ in prices}


def pdf_check(lines, locations):
    import pymupdf
    manifest = {r["file_id"]: r for r in read(ROOT / "inventory/originals.csv")}

    def document(key):
        name = manifest[key]
        data = (ROOT / name["repo_path"]).read_bytes()
        require(sha256(data).hexdigest() == name["sha256"], key)
        return pymupdf.open(stream=data, filetype="pdf")

    def norm(s):
        return re.sub(r"[\s｜]+", "", s)

    with document("F-0a02dc5d524e") as pdf:
        for k in locations:
            p = int(k[4:7])
            require(norm(lines[k]) in norm(pdf[p - 1].get_text()), k + " PDF")
    # Image-rendering smoke test only. The old price table's text layer loses row alignment.
    for fid, pages in (("F-5bc262a37ed5", (1, 46, 49)), ("F-3c6de3bbaf88", (2,)),
                       ("F-876b7f94123b", (1,))):
        with document(fid) as pdf:
            for p in pages:
                image = pdf[p - 1].get_pixmap(colorspace=pymupdf.csGRAY, alpha=False)
                require(min(image.samples) < 200, f"{fid} p{p}")


def selected():
    return {r["定位ID"]: r["原文合行"] for r in read(S00)
            if 89 <= int(r["PDF页"]) <= 116 or r["定位ID"] == "B2-P070-L009"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also check four local PDFs with PyMuPDF")
    args = parser.parse_args()
    lines = selected()
    found = check(read(AUDIT), lines)
    require(len(found) == 7, "locations")
    print("PASS 13 + 5 printed amounts, 7 locations, 4 subtractions, 2 shared prices")
    if args.pdf:
        pdf_check(lines, found)
        print("PASS 4 PDF hashes, 7 draft passages and 5 nonblank source renders")
