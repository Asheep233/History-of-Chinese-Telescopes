"""Check the five SRC-01 bibliography joins offline. No live URL requests."""
import argparse
from collections import defaultdict
from datetime import datetime
import re
from urllib.parse import parse_qsl, urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

REPORT = OUT.with_name("SRC-01-d-keys.csv")
D = ROOT / "research/topics"
FIELDS = ("首定位 模块内键 原表行 D登记行 PDF对象号 题名 原址 同址组 对读键 旧全书号 "
          "直取开始UTC 直取结束UTC 状态链 直取末址 响应SHA256 正文读取 阅读日UTC 楼号 回复编号 原件定位 影响与建议").split()
# S00 line, editorial map row, D/08a row (both include header), PDF annotation, cross-reference.
TARGETS = (
    (4, 437, 42, 937, "05a/S-FPL51"),
    (5, 438, 43, 938, "05a旧/CaF2"),
    (6, 439, 44, 939, "D72-01|D142"),
    (7, 440, 45, 940, "D100-02"),
    (20, 453, 58, 953, "05a/CaF2"),
)
POSTS = {
    6: ("1|10", "12612494|12612974"),
    7: ("1|3|7|8", "12123593|12123659|12123977|12124010"),
}


def check_sources(rows, refs, records):
    by_key = defaultdict(set)
    for entry in refs:
        for key in entry["模块内键"].split("|"):
            by_key[key].add(entry["首定位"])
    require(len(refs) == 592 and len(by_key) == 710 and "" not in by_key, "Appendix 10 scope")
    collisions = {k: v for k, v in by_key.items() if len(v) > 1}
    expected = {k: {f"B2-P161-L{n:03d}" for n in ns}
                for k, ns in [("D/D19", (4, 6)), ("D/D20", (5, 7))]}
    require(collisions == expected, "check repeated module keys against all of Appendix 10")
    chosen = [a for a in refs if a["模块内键"] in (*expected, "D/D33")]
    require(len(chosen) == len(rows) == len(TARGETS) and list(rows[0]) == FIELDS, "scope")
    source = read(SOURCE)
    register = read(D / "F-983e0f4e9b83.csv")
    for r, a, (line, number, drow, xref, cross) in zip(rows, chosen, TARGETS):
        loc = f"B2-P161-L{line:03d}"
        s, d = source[number - 2], register[drow - 2]
        require(list(r) == FIELDS and None not in r.values(), loc)
        require(loc == r["首定位"] == a["首定位"] and a["分节"] == "独立检测", loc)
        require(r["原表行"] == a["原表行"] == str(number), loc)
        require(s["原表"] == "资料/D/08a_来源登记.csv" and
                r["D登记行"] == s["行号含表头"] == str(drow), loc)
        require(r["模块内键"] == a["模块内键"] == s["模块内键"] == "D/" + d["键"], loc)
        require(r["原址"] == a["网址"] == s["原址"] == d["URL"], loc)
        require(r["同址组"] == s["同址组"] and r["题名"] == s["题名"] == d["题名"], loc)
        require(r["旧全书号"] == a["旧全书号"] == ("113" if line == 6 else ""), loc)
        title = r["题名"] + " " + urlsplit(r["原址"]).hostname
        require(records[loc]["原文合行"] == title, loc)
        require(r["PDF对象号"] == str(xref) and r["对读键"] == cross, loc)
        require(r["原件定位"].strip() and r["影响与建议"].strip(), loc)
        require((r["楼号"], r["回复编号"]) == POSTS.get(line, ("", "")), loc)


def check_post_links(rows, text):
    # Compare the recorded bookmarks only. A matching fragment cannot verify the post.
    expected = [(no, r["原址"], post) for r in rows[2:4]
                for no, post in zip(r["楼号"].split("|"), r["回复编号"].split("|"))]
    links = re.findall(r"\[[^\]\n]*第 (\d+) 楼\]\(([^#)\s]+)#findComment-(\d+)\)", text)
    require(links == expected and text.count("#findComment-") == len(links), "post links")
    orion = rows[3]["原件定位"]
    for no, label, subject in [("7", "星测", "装回 Orion"), ("8", "软件图", "分析对象为 Celestron")]:
        marker = f"第 {no} 楼〔{label}〕"
        require(orion.count(marker) == 1 and subject in orion.split(marker)[1].split("。")[0], marker)
        require(text.count(f"**{label}**　[第 {no} 楼]") == 1, marker)


def check_targets(rows, records):
    glass = read(ROOT / "research/science/F-2d7183dea68d.csv")
    old = read(D / "F-c5d1a00c523e.csv")
    for idx, table, name in [(0, glass, "S-FPL51"), (0, old, "S-FPL51"),
                             (1, old, "CaF2"), (4, glass, "CaF2")]:
        require([a["URL"] for a in table if a["牌号"] == name] == [rows[idx]["原址"]], name)
    cases = read(D / "F-8401fe55075b.csv")
    parallel = read(D / "F-be5bb7abdb0d.csv")
    require(cases[:2] == parallel[:2], "compare rows 2 and 3 field by field")
    for i, (key, post) in enumerate([("D72-01", "#1及软件作者当日回复"), ("D100-02", "#1、#3")]):
        case, r = cases[i], rows[i + 2]
        require(case["ID"] == key and not case["序列号"] and case["位置"] == post, key)
        require(case["来源ID"] == r["模块内键"].split("/")[1] and case["URL"] == r["原址"], key)
        require(all(sum(a["ID"] == key for a in table) == 1 for table in (cases, parallel)), key)
    band = read(D / "F-40340b5488d4.csv")[1]
    require(band["口径档mm"] == "90–102" and
            band["v3核见的选定实物记录ID（非随机、非全库）"] == "D100-02;D102-TSA", "two IDs")
    check_post_links(rows, REPORT.with_suffix(".md").read_text(encoding="utf-8"))
    old_book = read(ROOT / "research/editorial/F-868cd35d8e9a.csv")
    require([(a["全书号"], a["网址"]) for a in old_book if a["分稿键"] == "D142"]
            == [("113", rows[2]["原址"])], "D142")
    samples = read(D / "F-4e1f163a48b4.csv")
    for line, key, date in [(9, "D72-01", "2023-04-06"), (10, "D72-02", "2023-04-23")]:
        loc = f"B2-P133-L{line:03d}"
        require(records[loc]["原文合行"] == f"AT72EDII｜{key}｜目录入口", loc)
        match = [(s["样品"], s["日期"], s["序列号"], s["Strehl或作者估计"])
                 for s in samples if s["记录ID/报告"] == key]
        require(match == [("AT72EDII", date, "", "")], key)


def check_observations(rows):
    for r, status in zip(rows, ("200", "301>200", "403", "403", "200")):
        loc = r["首定位"]
        start, end = [datetime.strptime(r[k], "%Y-%m-%dT%H:%M:%SZ")
                      for k in ("直取开始UTC", "直取结束UTC")]
        require(start <= end and start.date().isoformat() == end.date().isoformat()
                == r["阅读日UTC"] == "2026-12-27", loc)
        require(r["状态链"] == status, loc)
        final = rows[4]["原址"] if status == "301>200" else r["原址"]
        require(r["直取末址"] == final, loc)
        if status == "403":
            require(r["正文读取"] == "浏览器" and r["响应SHA256"] == "", loc)
        else:
            require(r["正文读取"] == "直取 HTML" and
                    re.fullmatch("[a-f0-9]{64}", r["响应SHA256"]), loc)
    # This alias is supported by a recorded redirect and matching bodies.
    # Do not sort URL parameters to identify sources elsewhere.
    a, b = rows[1], rows[4]
    require(a["同址组"] != b["同址组"] and a["原址"] != b["原址"], "keep raw addresses")
    require(a["响应SHA256"] == b["响应SHA256"] != rows[0]["响应SHA256"], "response pair")
    for item in (a, b):
        url = urlsplit(item["原址"])
        require(sorted(parse_qsl(url.query, keep_blank_values=True)) ==
                [("book", "CaF2"), ("page", "Malitson"), ("shelf", "main")], "CaF2 selector")


def check_pdf(rows, records):
    from pdf_layers import groups, open_book, page_links, text_lines
    with open_book() as book:
        page = book[160]
        items = groups(records)[161]
        text_lines(page, items)
        links = page_links(page, items)
        for r in rows:
            loc = r["首定位"]
            link = links[loc]
            require(link["uri"] == r["原址"] and str(link["xref"]) == r["PDF对象号"], loc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="verify draft 2 text and link rectangles")
    args = parser.parse_args()
    rows, refs = read(REPORT), read(OUT)
    records = {r["定位ID"]: r for r in read(S00)}
    check_sources(rows, refs, records)
    check_targets(rows, records)
    check_observations(rows)
    if args.pdf:
        check_pdf(rows, records)
    print("PASS 2 repeated keys, 5 source joins, 1 recorded redirect pair, 6 post IDs."
          + (" Draft page 161 checked." if args.pdf else " Offline records only."))


if __name__ == "__main__":
    main()
