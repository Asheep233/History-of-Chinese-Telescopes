"""Check the non-SEC PDF-01 readings and Sharpstar citations. No network access."""
import argparse
from collections import Counter
from datetime import date, datetime
import re
from urllib.parse import urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require, urls
from check_pdf import LINKS
from pdf_layers import inspect

HERE = OUT.parent
FILE = HERE / "SRC-01-exceptions.csv"
FIELDS = ("来源键 首定位 原表行 角色 本行对象号 原址 同址文献定位 全书同址对象号 直取开始UTC "
          "直取结束UTC 直取结果 跳转 阅读方式 阅读日UTC 核到内容 影响与建议 列表卡片日期").split()
INDEX = "同址检索索引"
BROWSER = "浏览器正文"
PAGE = "同址网页"
TLS = "TLS 证书校验失败"


def verify_access(unique):
    # Check readings against each other. Never infer a successful GET from a readable page.
    for url, row in unique.items():
        start, end = (datetime.strptime(row[k], "%Y-%m-%dT%H:%M:%SZ")
                      for k in ("直取开始UTC", "直取结束UTC"))
        require(start <= end and start.date() == end.date() == date(2026, 12, 27), url)
        require(row["阅读日UTC"] == start.date().isoformat(), url)
        host = urlsplit(url).hostname
        if host in {"www.sky-rover.cn", "www.sky-rover.com"}:
            expected = (TLS, INDEX)
        elif host == "exhibitors.cioe.cn":
            expected = ("502", BROWSER)
        elif host in {"skyroveroptics.com", "www.bosma.com.cn"}:
            expected = ("200", PAGE if host == "skyroveroptics.com" else BROWSER)
        else:
            require(host in {"www.cloudynights.com", "gb.sharpstar-optics.com",
                             "www.sharpstar-optics.com"}, url)
            expected = ("403", BROWSER if host == "www.cloudynights.com" or "/news/" in url else PAGE)
        require((row["直取结果"], row["阅读方式"]) == expected, url)
        require(row["跳转"] == ("未获 HTTP 响应" if expected[0] == TLS else "未见 3xx"), url)
    require(Counter(r["直取结果"] for r in unique.values()) ==
            {"200": 3, "403": 7, "502": 1, TLS: 4}, "access counts")


def verify_dates(unique, source, records):
    original, positions, readings = {}, {}, {}
    for row in unique.values():
        days = row["列表卡片日期"]
        if row["来源键"] not in ("T04/T04-10", "T04/T04-11", "T04/T04-12"):
            require(not days, row["首定位"])
            continue
        key = row["来源键"].split("/")[1]
        note = source[int(row["原表行"])]["核验记录与限制"]
        stamps = re.findall(r"(?:20\d\d-)?\d\d-\d\d", note)
        require(len(stamps) == 3 and len(stamps[0]) == 10, key)
        for stamp in stamps:
            day = stamp if len(stamp) == 10 else stamps[0][:5] + stamp
            require(day not in original, day)
            original[day] = key
        days = days.split("|")
        require(len(days) == 6 and days == sorted(days, reverse=True), key)
        for rank, day in enumerate(days, 1):
            date.fromisoformat(day)
            positions.setdefault(day, []).append((key, rank))
        text = row["核到内容"]
        require(text.endswith("。"), key)
        readings[key] = [tuple(item.split(" ", 2)) for item in text[:-1].split("，")]
    # Index by date only where it is unique. The two August cards have separate positions.
    same_day = "2025-08-21"
    pair = [("T04-11", 2), ("T04-11", 3)]
    require(positions.get(same_day) == pair and len(positions) == 17 and len(original) == 9,
            "six cards per list, one repeated date")
    current = {day: places[0] for day, places in positions.items() if len(places) == 1}
    same = {d for d in original if d in current and original[d] == current[d][0]}
    moved = {d: current[d] for d in (original.keys() & current.keys()) - same}
    require(len(same) == 6 and original.keys() - current.keys() == {"2024-02-04"}, original)
    require(moved == {"2024-07-15": ("T04-12", 1), "2025-01-10": ("T04-10", 1)}, moved)

    events = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}
    annex = {r["索引键"]: r for r in read(HERE / "annex.csv")}
    expected = {pair[0]: (same_day, "91F"), pair[1]: (same_day, "60F")}
    for num, rank in [(22, 6), (24, 1), (25, 6), (27, 5), (28, 1), (30, 6), (31, 5)]:
        key = f"T04-E{num}"
        event = events[key]
        day = event["事件日期"]
        old = event["来源键及原件位置"]
        loc = annex[key]["定位ID"]
        require(annex[key]["对读键"] == old and old.split()[0] == original.get(day), key)
        require(loc.startswith("B2-P125-") and records[loc]["原文合行"].startswith(day + "｜"), loc)
        require(day in current and current[day][1] == rank, key)
        entry = (day, event["型号"])
        expected[current[day]] = entry + ("增补样片",) if num == 22 else entry
    require(current.get("2024-03-15") == ("T04-12", 5), "FRA500")
    expected["T04-12", 5] = ("2024-03-15", "FRA500", "回归")
    for page, observed in readings.items():
        cards = [entry for (p, _), entry in sorted(expected.items()) if p == page]
        require(observed == cards, page + " card dates, full models and notes")

    for key, loc, day, model in [
        ("T04-E32", "B2-P125-L022", "2025-09-08", "SQA106"),
        ("T04-E33", "B2-P125-L023", "2025-11-21", "SQA130"),
    ]:
        event = events[key]
        require(annex[key]["定位ID"] == loc and
                (event["事件日期"], event["型号"]) == (day, model), key)
        require(event["来源键及原件位置"] == annex[key]["对读键"] == "B/N13 新闻索引含日期", key)
        fields = ("事件日期", "主体", "工序或事件", "可写结论")
        require(records[loc]["原文合行"] == "｜".join(event[field] for field in fields), loc)


def verify_followup(unique, source, records, bib, links):
    """Cross-check the event citations and four English targets, not live page contents."""
    feb = unique["https://gb.sharpstar-optics.com/news/p-24-6.html"]
    require("2024-02-04" in source[int(feb["原表行"])]["核验记录与限制"] and
            "2024-02-04 收录 185APO 评测" in feb["影响与建议"], "T04-12 follow-up")

    for loc, line, key, address, xref in [
        ("B2-P152-L019", 1037, "T04/B/N13", "news/p-6-6.html", 673),
        ("B2-P157-L003", 156, "B/N13", "news/p-6-6.html", 810),
        ("B2-P152-L020", 1038, "T04/B/N14", "Products_1/SQA130.html", 674),
        ("B2-P157-L004", 157, "B/N14", "Products_1/SQA130.html", 811),
    ]:
        row = bib[loc]
        url = "https://www.sharpstar-optics.com/" + address
        require(row["原表行"] == str(line) and row["模块内键"] == source[line]["模块内键"] == key, loc)
        require(row["网址"] == source[line]["原址"] == url, loc)
        require(records[loc]["原文合行"].startswith(source[line]["题名"] + " "), loc)
        if links is not None:
            require(links[loc]["uri"] == url and links[loc]["xref"] == xref, loc)


def verify(rows, records, links=None):
    source = dict(enumerate(read(SOURCE), 2))
    bib = {r["首定位"]: r for r in read(OUT)}
    expected = {}
    for e in read(LINKS):
        if urlsplit(e["实际题名链接"]).hostname == "www.sec.gov":
            continue
        k = e["首定位"]
        b = bib[k]
        ids = b["原表行"].split("|")
        addresses = [e["实际题名链接"]]
        if e["另址未嵌入"]:
            addresses.append(e["另址未嵌入"])
        require(all(urls(source[int(i)]) == addresses for i in ids), k)
        require(b["网址"] == addresses[0] and b["另址"] == e["另址未嵌入"], k)
        require(e["原表行"] == b["原表行"] and
                "|".join(source[int(i)]["模块内键"] for i in ids) == b["模块内键"], k)
        for pos, url in enumerate(addresses):
            expected[k, "首址" if pos == 0 else "另址"] = (
                b["模块内键"], b["原表行"], e["PDF对象号"] if pos == 0 else "", url)
    require(len(rows) == len(expected) == 17, "scope")
    unique = {}
    for row in rows:
        require(list(row) == FIELDS and None not in row.values(), "schema")
        k, role, url = row["首定位"], row["角色"], row["原址"]
        require(expected.pop((k, role), None) ==
                (row["来源键"], row["原表行"], row["本行对象号"], url), k)
        require(row["核到内容"].strip() and row["影响与建议"].strip(), k)
        same = [loc for loc, b in bib.items() if b["网址"] == url]
        require(row["同址文献定位"] == "|".join(same), k)
        first = unique.setdefault(url, row)
        require(all(first[c] == row[c] for c in FIELDS[6:]), (k, "shared reading"))
        if links is not None:
            if role == "首址":
                require(links[k]["uri"] == url and str(links[k]["xref"]) == row["本行对象号"], k)
            hits = {loc: str(v["xref"]) for loc, v in links.items() if v.get("uri") == url}
            require("|".join(hits.values()) == row["全书同址对象号"], (k, "xref"))
            require([loc for loc in hits if records[loc]["类型"] == "文献条目"] == same, k)
    require(not expected and len(unique) == 15, "unique addresses")
    if links is not None:
        exact = {k for k, v in links.items() if v.get("uri") in unique}
        credits = {k for k in exact if records[k]["类型"] == "图源"}
        require(len(exact) == 25 and credits == {"B2-P163-L010"} and
                len([k for k in exact if records[k]["类型"] == "文献条目"]) == 24,
                "bibliography and credit coverage")
    secondary = {r["首定位"]: r["全书同址对象号"] for r in rows if r["角色"] == "另址"}
    require(secondary == {"B2-P149-L026": "383", "B2-P151-L020": "", "B2-P153-L001": "391"},
            secondary)
    verify_access(unique)
    verify_dates(unique, source, records)
    verify_followup(unique, source, records, bib, links)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check exact URI matches and positions")
    args = parser.parse_args()
    records = {r["定位ID"]: r for r in read(S00)}
    links = inspect(records)[0] if args.pdf else None
    verify(read(FILE), records, links)
    print("PASS 14 entries, 3 secondary links, 15 addresses, 9 indexed dates and 7 events.")
    print("PASS Sharpstar follow-up: T04-12, two more events and four English references.")
    if args.pdf:
        print("PASS PDF-01: 24 exact bibliography matches, one figure credit and three secondary checks.")
