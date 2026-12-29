"""FACT-02: check product dates against Appendix 1, its event ledger and Appendix 10.

No network access or manuscript changes. --show prints the four proposed cells.
--pdf additionally checks the source cells and the original citation targets.
"""
import argparse
import csv
import re
import sys

from check_annex import DATA, EVENTS, INDEX, chronological, compact, shape, table
from check_bibliography import OUT, ROOT, S00, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

RECORDS = ROOT / "review/screening/FACT-02-product-dates.csv"
HEADER = ("定位ID 索引键 年表原文 底表产品 原来源键 书目定位 核读链接 原件定位与日期 反证及限制 "
          "可信程度及理由 建议时间 主体 建议事项 建议范围 正文联动").split()
FIELDS = "建议时间 主体 建议事项 建议范围".split()
SCOPE = {119: [15, 17], 121: [4], 122: [11, 15], 123: [2], 124: [24],
         125: [4, 6, 7, 10, 12, 13, 14, 16, 17, 19, 20, 22, 23, 27, 28]}
# Subject terms that cannot be copied literally from the ledger's product field.
SPECIAL = {
    "T05-E062": ["五款", "订制大型镜筒", "停产预告", "目镜续产"],
    "T05-E063": ["镜筒停产", "售完为止"],
    "T05-E069": ["指定", "维修移交", "MS-55Z", "MS-3N"],
    "T05-E081": ["XW16.5", "XW23", "目镜发布"],
}
# Rows where a bare date, or a product name alone, would obscure the evidence.
QUALIFIERS = {
    "T05-E041": ["报道", "拟12月上旬"],
    "T04-E15": ["日本", "开售", "8月20日转载"],
    "T04-E19": ["发布帖"], "T04-E20": ["介绍帖", "首发日待核"],
    "T04-E22": ["样片", "3月15日"], "T04-E23": ["英文", "首款"],
    "T04-E24": ["中文", "同7月12日"], "T04-E25": ["中文上市公告"],
    "T04-E27": ["系列第二款"], "T04-E28": ["160/1120 F7", "附件拟推"],
    "T04-E30": ["70/336"], "T04-E31": ["72/400"],
    "T04-E32": ["月食", "非上市日"], "T04-E33": ["发布", "交付未核"],
    "T04-E35": ["全幅评测", "9月24日更新", "解算618.6 mm"],
    "T04-E36": ["APS-C", "裁切"],
}


def consulted(key, urls, bib):
    # Keep the printed reference unchanged when the live list has moved.
    if key == "T04-E19":
        return [urls[0] + "#findComment-12615097"]
    if key == "T04-E20":
        return [urls[0] + "#findComment-13100641"]
    if key in ("T04-E24", "T04-E28"):
        moved = {"T04-E24": "T04/T04-12", "T04-E28": "T04/T04-10"}
        return [bib[moved[key]]["网址"]]
    if key == "T04-E31":
        return urls + [bib["B/N11"]["网址"]]
    if key == "T04-E32":
        return ["https://www.sharpstar-optics.com/news_Detail_1/32.html"]
    return urls


def proposal(row, event):
    loc, key = row["定位ID"], event["ID"]
    expected = "2023-04-07" if key == "T04-E19" else event["事件日期"]
    require(row["建议时间"] == expected, (loc, "event date"))
    require(row["主体"] == event["主体"], (loc, "entity"))
    line = "｜".join(row[f] for f in FIELDS)
    cells = shape(loc, line).split("｜")
    require(len(cells) == 4 and cells[:2] == [expected, event["主体"]], (loc, "cells"))
    wording = " ".join(cells[2:])
    if key.startswith("T05-"):
        grade = event["可写结论"].split("原评级")[-1]
        require(cells[2].startswith("日本 · ") and cells[3].endswith("（资料等级" + grade),
                (loc, "market or original grade"))
    if expected == "拍摄日未定":
        require(event["发表日期"] in cells[3], (loc, "review date"))
    # Compare the entire model sequence in the event cell, including spaced suffixes.
    # A substring match alone would accept Super Polaris in place of Polaris.
    subjects = SPECIAL.get(key, [event["型号"]])
    tokens = r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*"
    actual = re.findall(tokens, cells[2])
    if key == "T04-E36":
        require(actual[-1:] == ["APS-C"], (loc, "sensor format"))
        actual = actual[:-1]
    require(actual == re.findall(tokens, " ".join(subjects)), (loc, "models", actual))
    for term in subjects + QUALIFIERS.get(key, []):
        require(re.search(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![A-Za-z0-9])",
                          wording), (loc, term))
    return cells


def verify(rows):
    expected = [f"B2-P{p:03d}-L{i:03d}" for p, ns in SCOPE.items() for i in ns]
    require([r["定位ID"] for r in rows] == expected, "missing, duplicate or out-of-scope row")
    source = {r["定位ID"]: r for r in read(S00)}
    annex = {r["定位ID"]: r for r in read(INDEX)}
    events = {loc: EVENTS[int(n) - 1] for loc, _, n, *_ in chronological()}
    t04 = {r["ID"]: r for r in table("industry/081d5b067ef8")}
    bib = {r["模块内键"]: r for r in read(OUT)}
    result, citations = {}, {}
    for row in rows:
        loc = row["定位ID"]
        require(list(row) == HEADER and all(v and v.strip() for v in row.values()), loc)
        event = events[loc]
        key = event["ID"]
        require(row["索引键"] == annex[loc]["索引键"] == key, (loc, "event"))
        require(row["年表原文"] == DATA[loc] and row["底表产品"] == event["型号"], loc)
        origin = event["来源键及原件位置"]
        require(annex[loc]["对读键"] == origin, (loc, "reference"))
        if key.startswith("T04-"):
            require(t04[key] == event, (key, "T04 ledger"))
            names = ["T04/" + origin.split()[0]]
        else:
            names = origin.split()
        require(row["原来源键"].split("|") == names, (key, "reference keys"))
        places = [bib[name]["首定位"] for name in names]
        urls = [bib[name]["网址"] for name in names]
        require(row["书目定位"].split("|") == places, (loc, "bibliography"))
        require(row["核读链接"].split("|") == consulted(key, urls, bib), (loc, "URLs"))
        citations.update(zip(places, urls, strict=True))
        if row["正文联动"] != "—":
            for ref in row["正文联动"].split("|"):
                require(ref in source and 6 <= int(source[ref]["PDF页"]) <= 116, (loc, ref))
        result[loc] = proposal(row, event)
    return result, citations


def verify_pdf(result, citations):
    pages = groups({r["定位ID"]: r for r in read(S00)})
    with open_book() as book:
        for p in SCOPE:
            items, page = pages[p], book[p-1]
            cells = dict(tables(page, items, text_lines(page, items)))
            for i in SCOPE[p]:
                loc = f"B2-P{p:03d}-L{i:03d}"
                require(loc in result and len(cells[loc]) == 4, (loc, "PDF columns"))
                require(compact("｜".join(cells[loc])) == compact(DATA[loc]), (loc, "PDF row"))
        links = {}
        for p in sorted({int(k[4:7]) for k in citations}):
            links.update(page_links(book[p-1], pages[p]))
        for loc, url in citations.items():
            require(links[loc]["uri"] == url, (loc, "printed URL"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    result, citations = verify(read(RECORDS))
    if args.pdf:
        verify_pdf(result, citations)
    if args.show:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["定位ID", "时间", "主体", "事项", "范围"])
        for loc, cells in result.items():
            out.writerow([loc, *cells])
    else:
        print(f"PASS {len(result)} product dates, {len(citations)} original references, PDF={args.pdf}")


if __name__ == "__main__":
    main()
