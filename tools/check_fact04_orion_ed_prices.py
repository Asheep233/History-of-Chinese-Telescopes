"""Check FACT-04 Orion claims, source map and optional draft PDF. Never access the forum."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("FACT-04-orion-ed-prices")
FIELDS = ("定位ID 原文片段 核对事项 入口键 楼层 回复编号 发帖时间UTC 所见编辑时间UTC 页面署名 "
          "金额和币种 性质 原楼所见 反证与限制 可信程度及理由 建议写法 原楼 核读日UTC").split()
BOOK = {
    "B2-P142-L021": ("E/17|原/17", "OLD100", 367),
    "B2-P142-L022": ("E/18|原/18", "CAN120", 368),
    "B2-P142-L025": ("E/21|原/21", "T01/S31", 371),
    "B2-P149-L018": ("T01/S26", "CAN120", 581),
    "B2-P149-L019": ("T01/S27", "OLD100", 582),
    "B2-P149-L023": ("T01/S31", "T01/S31", 586),
}
# Visible reply ID -> existing page key, rank, posted UTC, displayed author.
POSTS = {
    915501: ("OLD120", 1, "2006-07-18T21:29:58Z", "Covey32"),
    916692: ("OLD120", 21, "2006-07-19T17:30:35Z", "Jon Isaacs"),
    916699: ("OLD120", 22, "2006-07-19T17:34:24Z", "Covey32"),
    916734: ("OLD120", 25, "2006-07-19T17:57:57Z", "Jon Isaacs"),
    917106: ("T01/S31", 28, "2006-07-19T21:58:27Z", "reflector74"),
    919915: ("OLD999", 53, "2006-07-21T17:21:33Z", "Paul78703"),
    920033: ("OLD999", 58, "2006-07-21T19:08:17Z", "jrbarnett"),
    921239: ("OLD999", 74, "2006-07-22T19:12:35Z", "Paul78703"),
    925937: ("CAN120", 1, "2006-07-26T01:09:13Z", "jonnyastro"),
    926167: ("CAN120", 6, "2006-07-26T04:07:03Z", "Blair"),
    926719: ("CAN120", 16, "2006-07-26T15:51:09Z", "Clive Gibbons"),
    11522876: ("OLD100", 1, "2021-11-26T03:42:09Z", "BarrySimon615"),
}
CLAIMS = {
    "初价之比": ("B2-P015-L003", 916692, "USD 499 / 999", "两款初价回忆"),
    "比较基准": ("B2-P015-L003", 920033, "USD 449→499 / 999→899", "报价与初价回忆"),
    "镜龄与比较时点": ("B2-P015-L004", 11522876, "", "镜主回忆"),
    "价格与实付": ("B2-P015-L004", 11522876, "USD >1000.00", "入手时价格回忆"),
    "降价方向": ("B2-P015-L004", 920033, "USD 999→899", "同一发言"),
    "运费与购入": ("B2-P015-L004", 926167, "USD 899", "另报行情"),
    "另一帖的回忆": ("B2-P015-L004", 926719, "USD 999→899", "同月另一发言"),
    "首帖日历日": ("B2-P017-L005", 915501, "", "发帖时间"),
    "两则广告": ("B2-P017-L005", 915501, "USD 1999.95", "读者转述"),
    "发帖人重申": ("B2-P017-L005", 916699, "USD 1999.95", "同人复述"),
    "重复第 22 楼": ("B2-P017-L005", 916734, "USD 1999.95", "接引前文"),
    "第 2 页引文": ("B2-P017-L005", 917106, "USD 1999.95", "引首帖"),
    "询价与引文": ("B2-P017-L005", 919915, "USD 1999.95 / 1999", "引首帖再提问"),
    "镜筒价异文": ("B2-P017-L005", 921239, "USD 1999.00", "同一期广告另一转述"),
    "网站广告": ("B2-P127-L007", 925937, "", "读者所见"),
    "对比算例": ("B2-P017-L005", 926167, "USD 1999", "讨论中的比较数"),
    "加拿大套装": ("B2-P048-L003", 926719, "CAD 约2200", "经销报价转述"),
    "两地比较口径": ("B2-P017-L005", 926719, "CAD 约2200 / USD 约1935 / USD 2000", "发言者折算与比较"),
}


def entrances():
    notes = (ROOT / "review/independent/visual-lock.md").read_text("utf-8")
    urls = dict(re.findall(r"^\|(OLD100|OLD120|OLD999|CAN120)\|.*?\]\((https://[^)]+)\)", notes, re.M))
    urls["T01/S31"] = urls["OLD120"] + "page/2/"
    require(urls["OLD999"] == urls["OLD120"] + "page/3/", "70619 page 3")
    for key, topic in (("OLD100", "800036"), ("OLD120", "70619"), ("CAN120", "71400")):
        require(urls[key].startswith("https://www.cloudynights.com/forums/topic/" + topic + "-"), key)
    src = read(SOURCE)
    for k, target in (("E-S08", "OLD120"), ("E-S17", "OLD100")):
        require([r["原址"] for r in src if r["模块内键"] == k] == [urls[target]], k)
    bib = {r["首定位"]: r for r in read(OUT)}
    for loc, (keys, page, _) in BOOK.items():
        row = bib[loc]
        require(row["模块内键"] == keys and row["网址"] == urls[page], loc)
        origin = [src[int(i)-2] for i in row["原表行"].split("|")]
        require([r["模块内键"] for r in origin] == keys.split("|"), keys)
        require(all(r["原址"] == urls[page] for r in origin), keys)
    models = read(ROOT / "research/topics/F-2fc90f83c605.csv")
    for label, price, start in (("100ED", "999→899 美元", "OLD100"),
                                ("120ED", "美 1999.95 美元／加约 2200 加元", "T01/S31")):
        model, = [r for r in models if r["案例"] == label]
        require(model["历史报价"] == price, label)
        require(model["原文"].split()[:2] == [urls[start], urls["CAN120"]], label)
    return urls


def verify(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    urls = entrances()
    data = {r["核对事项"]: r for r in rows}
    require(len(rows) == len(CLAIMS) and data.keys() == CLAIMS.keys(), "claims")
    for topic, (loc, post, price, kind) in CLAIMS.items():
        r = data[topic]
        require(list(r) == FIELDS and all(v and v.strip() for k, v in r.items()
                if k not in ("金额和币种", "所见编辑时间UTC")), (topic, "schema"))
        require(r["定位ID"] == loc and r["原文片段"] in source[loc]["原文合行"], (topic, loc))
        k, rank, stamp, author = POSTS[post]
        edit = "2021-11-26T04:38:23Z" if post == 11522876 else ""
        require((r["入口键"], r["楼层"], r["回复编号"]) == (k, str(rank), str(post)), topic)
        require((r["发帖时间UTC"], r["所见编辑时间UTC"], r["页面署名"]) == (stamp, edit, author), topic)
        require((r["金额和币种"], r["性质"], r["核读日UTC"]) == (price, kind, "2026-12-29"), topic)
        url = f"{urls[k]}#findComment-{post}"
        require(r["原楼"] == url and f"({url})" in notes, url)
    when = datetime.fromisoformat(data["首帖日历日"]["发帖时间UTC"].replace("Z", "+00:00"))
    beijing = when.astimezone(timezone(timedelta(hours=8)))
    require(beijing.isoformat() == "2006-07-19T05:29:58+08:00", "UTC+8")
    a, b = [Decimal(data[k]["金额和币种"].split()[1]) for k in ("两则广告", "镜筒价异文")]
    require(a - b == Decimal("0.95") and "0.95 美元" in notes, "do not reconcile prices")
    for k, cost in (("初价之比", 999), ("比较基准", 899)):
        ratio = f"{cost} ÷ 499 ≈ {cost / 499:.2f}"
        require(ratio in notes and ratio[-4:] in data[k]["原楼所见"], k)
    for term in ("9×50", "抱箍", "铝箱", "9 和 20 毫米"):
        require(term in data["加拿大套装"]["原楼所见"] and term in notes, term)
    return source, urls


def check_pdf(source, urls):
    by_page = groups(source)
    with open_book() as book:
        for p in (15, 17, 48, 127, 142, 149):
            page, items = book[p-1], by_page[p]
            lines = text_lines(page, items)
            if p == 127:
                loc = "B2-P127-L007"
                cells = dict(tables(page, items, lines))[loc]
                require(len(cells) == 4 and "｜".join(cells) == source[loc]["原文合行"], loc)
            if p in (142, 149):
                links = page_links(page, items)
                for loc, (_, key, xref) in BOOK.items():
                    if int(source[loc]["PDF页"]) == p:
                        require((links[loc]["uri"], links[loc]["xref"]) == (urls[key], xref), loc)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="also verify draft PDF")
    args = cli.parse_args()
    result = verify(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text("utf-8"))
    if args.pdf:
        check_pdf(*result)
    print(f"PASS {len(CLAIMS)} claims, {len(POSTS)} posts, {len(BOOK)} bibliography entries, "
          f"PDF={args.pdf}. Review the forum evidence manually.")
