"""Reconcile three Meade S-1/A versions, the draft and the existing price keys offline."""
import argparse
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

FILE = OUT.with_name("FACT-04-Meade-ED.csv")
FIELDS = ("原文定位 原文主张 原始证据 反证或异文 可信程度及理由 修改建议 价格键 原关联旧键 "
          "修订号 申报日 SEC档号 ED印页 文本页标记 ED下限 226有现号括注 同址书目键 同址书目定位 "
          "PDF对象号 同址检查 注册号 引入年 币种 金额性质 ED上限 前列LX200区间 价格表原址 "
          "SEC索引 SEC正文 核查日UTC").split()
SEC = "https://www.sec.gov/Archives/edgar/data/1032067/"
# Accession suffix, filing date, printed page, lower bound, 226 note, draft claim.
EDITIONS = [
    ("560", "1997-02-27", 27, 2500, "无", "B2-P146-L027"),
    ("649", "1997-03-13", 28, 2000, "有", "B2-P129-L015"),
    ("758", "1997-03-25", 28, 2000, "有", "B2-P021-L001"),
]
# Identify annotations by URI, independently of both the title date and Q cross-reference.
BIB = {
    "560": ("T05-S019", "B2-P146-L027", "497", "1085", "题名日期异于申报日"),
    "758": ("T05-S052", "B2-P148-L001", "534", "1118", "题名日期与申报日一致"),
}
TABLE = ["B2-P129-L006", "B2-P129-L009", "B2-P129-L010", "B2-P129-L015"]


def check_rows(rows, records):
    require(len(rows) == len(EDITIONS), "three amendments")
    prices = {r["键"]: r for r in read(OUT.with_name("price-sources.csv"))}
    source = dict(enumerate(read(SOURCE), 2))
    refs = read(OUT)
    for i, (r, example) in enumerate(zip(rows, EDITIONS), 1):
        suffix, date, page, low, note, loc = example
        require(list(r) == FIELDS and None not in r.values(), loc)
        require(r["原文定位"] == loc and r["原文主张"].strip()
                and r["原文主张"] in records[loc]["原文合行"], loc)
        require(all(r[k].strip() for k in FIELDS[2:6]), loc)
        acc = "0000892569-97-000" + suffix
        idx = acc + "-index.html" if suffix == "649" else acc.replace("-", "") + "/" + acc + "-index.htm"
        require((r["SEC档号"], r["申报日"], r["修订号"], r["注册号"]) ==
                (acc, date, str(i), "333-21123"), loc)
        require(r["SEC索引"] == SEC + idx and r["SEC正文"] == SEC + acc + ".txt", loc)
        require((r["ED印页"], r["文本页标记"], r["226有现号括注"]) ==
                (str(page), str(page + 1), note), loc)
        require((r["引入年"], r["币种"], r["金额性质"], r["ED下限"], r["ED上限"], r["前列LX200区间"])
                == ("1992", "USD", "组建议零售价约数", str(low), "5000", "2000–3000"), loc)
        require(r["核查日UTC"] == "2026-12-27", loc)
        q = f"Q{i + 3:02d}"
        old = prices[q]
        require((r["价格键"], r["原关联旧键"], r["价格表原址"]) ==
                (q, old["关联旧键"], old["网址"]), q)
        require(date in old["原件定位"] and f"{low}–5000" in old["证据与限制"], q)
        linked = [a for a in refs if r["SEC正文"] in (a["网址"], a["另址"])]
        key, anchor, obj, line, status = BIB.get(suffix, ("", "", "", "", "未见同址书目"))
        require((r["同址书目键"], r["同址书目定位"], r["PDF对象号"], r["同址检查"])
                == (key, anchor, obj, status), q)
        require(len(linked) == int(bool(anchor)), q)
        if anchor:
            a = linked[0]
            s = source[int(line)]
            require((a["模块内键"], a["首定位"], a["原表行"], a["网址"]) ==
                    (key, anchor, line, r["SEC正文"]), anchor)
            require((s["模块内键"], s["原址"]) == (key, a["网址"]), key)
            require(s["题名"] + " www.sec.gov" == records[anchor]["原文合行"], anchor)
            require((date in s["题名"]) == (suffix == "758"), key)
    first, second, third = rows
    require(not first["原关联旧键"] and second["原关联旧键"] == first["同址书目键"]
            and second["申报日"] in first["原文主张"]
            and third["原关联旧键"] == third["同址书目键"], "Q05 vs S019")
    require(int(first["ED下限"]) - int(second["ED下限"]) == 500, "revision delta")


def check_draft(records, pdf=False):
    # S019 was also used for three other prices. These control rows do not change.
    data = read(ROOT / "research/industry/F-b433ae7dbdd0.csv")
    old = [r for r in data if r["来源"] == "S019"]
    require([r["金额"] for r in old] == ["60–250", "150–300", "400–600", "2500–5000"], "S019")
    for k, item in zip(TABLE, old):
        fields = records[k]["原文合行"].split("｜")
        require((fields[0], fields[4], fields[5]) == (item["年度"], item["币种"], item["金额"]), k)
    changes = {r["提案号"]: r for r in read(OUT.with_name("price-changes.csv"))}
    for k, loc in [("PRC-007", "B2-P021-L001"), ("PRC-027", "B2-P129-L015")]:
        row = changes[k]
        require(row["定位ID"] == loc and row["依据键"] == "Q04|Q05|Q06|Q47|Q48"
                and row["原片段"] in records[loc]["原文合行"], k)
    event = next(r for r in read(OUT.with_name("annex.csv")) if r["索引键"] == "T05-E029")
    require(event["定位ID"] == "B2-P120-L014" and event["对读键"] == "T05-S052"
            and records[event["定位ID"]]["原文合行"].startswith("1997-03-25｜Meade｜"), "E029")
    if pdf:
        from pdf_layers import inspect
        links, cells = inspect(records)
        for loc in TABLE + [event["定位ID"]]:
            require("｜".join(cells[loc]) == records[loc]["原文合行"], loc)
        for suffix, *_ in EDITIONS:
            url = SEC + "0000892569-97-000" + suffix + ".txt"
            hits = [(k, str(v["xref"])) for k, v in links.items() if v.get("uri") == url]
            expected = [BIB[suffix][1:3]] if suffix in BIB else []
            require(hits == expected, (suffix, hits))


def check_filing(text, rows):
    """Compare the original submission text, including the SGML header and page breaks."""
    header, sep, tail = text.partition("<DOCUMENT>")
    require(sep, "expected complete submission text")
    body, end, _ = tail.partition("</DOCUMENT>")
    require(end and "<TYPE>S-1/A" in body and "<SEQUENCE>1\n" in body, "first document")
    matches = [r for r in rows if re.search(r"ACCESSION NUMBER:\s*" + r["SEC档号"] + r"\b", header)]
    require(len(matches) == 1, "unknown accession")
    row = matches[0]
    require(re.search(r"CENTRAL INDEX KEY:\s*0001032067\b", header)
            and re.search(r"SEC FILE NUMBER:\s*333-21123\b", header)
            and re.search(r"FILED AS OF DATE:\s*" + row["申报日"].replace("-", "") + r"\b", header),
            "filing header")
    require(re.search(r"AMENDMENT NO\.\s+" + row["修订号"] + r"\b", body), "amendment number")
    marker = row["文本页标记"]
    chunks = re.split(r"(?m)^<PAGE>[ \t]+(\d+)[ \t]*$", body)
    pages = dict(zip(chunks[1::2], chunks[2::2]))
    page = pages.get(marker, "")
    prior = pages.get(str(int(marker) - 1), "")
    require(page.strip().split()[-1:] == [row["ED印页"]]
            and prior.strip().split()[-1:] == [str(int(row["ED印页"]) - 1)], "printed pages")
    control = re.findall(r"(?m)^\s*1990\s+Models 226([^\n]+)", prior)
    require(len(control) == 1 and ("(now 230)" in control[0]) ==
            (row["226有现号括注"] == "有"), "226")
    require("150-300" in control[0] and re.search(r"1972\s+Models 200 and 300 Series\s+\$\s*60-250\b", prior)
            and re.search(r"1992\s+Models 390, 395 and 4500\s+\$\s*400-600\b", prior), "control rows")
    # In amendment 3 the description precedes the ED name and price.
    require(re.search(r"APPROXIMATE\s+YEAR\s+SUGGESTED\s+INTRODUCED\s+PRODUCT\s+RETAIL PRICE", page),
            "price heading")
    section = re.search(r'1992\s+8" and 10" LX200 Models\s+\$\s*2,000-3,000\b(.*?)(?:\n\s*1993\s)', page, re.S)
    require(section, "1992 continuation")
    block = section.group(1)
    ed = re.findall(r"Model ED Refractor Series[ \t]+\$[ \t]*([\d,]+)-([\d,]+)", block)
    require(ed == [(f'{int(row["ED下限"]):,}', f'{int(row["ED上限"]):,}')], "ED price")
    require('4", 5", 6" and 7"' in block and "automatic slewing" in block
            and "go-to" in block.split("automatic slewing", 1)[1], "ED models")
    return row["SEC档号"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="verify draft 2 tables and link targets")
    parser.add_argument("--filing", type=Path, action="append", default=[],
                        help="check a local EDGAR complete submission .txt file, repeat as needed")
    args = parser.parse_args()
    records = {r["定位ID"]: r for r in read(S00)}
    rows = read(FILE)
    check_rows(rows, records)
    check_draft(records, args.pdf)
    print("PASS three amendment records, S019 and Q05 mismatch, PRC-007/027. Offline.")
    if args.pdf:
        print("PASS five draft table rows and exact SEC link targets.")
    for path in args.filing:
        accession = check_filing(path.read_text(encoding="latin-1"), rows)
        print(f"PASS supplied filing fields and product rows for {accession}.")


if __name__ == "__main__":
    main()
