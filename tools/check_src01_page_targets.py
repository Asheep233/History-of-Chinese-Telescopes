"""Check the SRC-01 page targets offline. Never fetch external documents."""
import argparse
from collections import Counter
from datetime import datetime
import re
from urllib.parse import urldefrag, urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

REPORT = OUT.with_name("SRC-01-page-targets.csv")
FIELDS = ("首定位 模块内键 原表行 PDF对象号 题名 原址 同址组 旧全书号 关联图号 跳页 "
          "直取开始UTC 直取结束UTC 状态链 直取末址 末响应类型 响应字节 响应SHA256 "
          "本次读到 总页数 对照记录 关联定位 原件定位 影响与建议").split()
# Draft 2 annotation, first GET chain, reading level, reported pages, related S00 rows.
# The S00 rows include counterexamples, not only supporting passages.
GLASS_ROWS = "72.10 72.11 74.8 74.9 79.5 79.6 131.4 131.5 131.6"
OBS = {
    405: ("200", "图文", 151, GLASS_ROWS),
    480: ("415", "网页文本", 18, "20.4 126.14"),
    486: ("TLS-EOF", "网页文本", 17, "20.9"),
    487: ("TLS-EOF", "网页文本", 26, "20.7 119.18"),
    489: ("302>403", "网页文本", 10, "20.9"),
    492: ("TLS-EOF", "未读", None, "129.7 129.8"),
    494: ("TLS-EOF", "网页文本", 2, "129.9"),
    496: ("TLS-CERT", "未读", None, "129.11 129.12 129.13 129.14"),
    503: ("403", "仅页数", 64, "26.7 35.1 121.20"),
    504: ("200", "图文", 411, "26.5 120.12 121.6"),
    505: ("403", "网页文本", 10, "120.22 129.17"),
    551: ("403", "未读", None, "23.4 23.6 23.7 23.8 23.9 23.10 121.25"),
    553: ("200", "图文", 70, "24.14 122.17"),
    594: ("200", "图文", 4, "61.4 125.8"),
    699: ("200", "图文", 2, "66.8 125.5 125.15"),
    769: ("301>503", "未读", None, "79.9"),
    899: ("200", "图文", 151, GLASS_ROWS),
    920: ("200", "图文", 16, "80.2 83.2"),
}


def check_scope(rows, refs, records):
    require(len(refs) == 592 and not any("#page=" in a["另址"] for a in refs), "Appendix 10")
    jumps = [a for a in refs if "#page=" in a["网址"]]
    covered = {a["T07文献"] for a in jumps if a["T07文献"]}
    require(len(jumps) == 23 and covered == {f"T07-C{n:03d}" for n in (1, 8, 9, 26, 30)},
            "check coverage against SRC-01 T07")
    selected = [a for a in jumps if not a["T07文献"]]
    require(len(rows) == len(selected) == len(OBS) == 18, "scope")
    source = dict(enumerate(read(SOURCE), 2))
    for r, a, xref in zip(rows, selected, OBS):
        loc = a["首定位"]
        require(list(r) == FIELDS and None not in r.values(), loc)
        for field in ("首定位", "模块内键", "原表行", "旧全书号", "关联图号"):
            require(r[field] == a[field], (loc, field))
        require(r["PDF对象号"] == str(xref) and not (a["另址"] or a["续定位"]), loc)
        require(r["原址"] == a["网址"], loc)
        url = urlsplit(r["原址"])
        require(url.scheme == "https" and url.fragment == "page=" + r["跳页"]
                and re.fullmatch(r"[1-9]\d*", r["跳页"]), loc)
        require(records[loc]["原文合行"] == r["题名"] + " " + url.hostname, loc)
        entries = [source[int(n)] for n in r["原表行"].split("|")]
        require([s["模块内键"] for s in entries] == r["模块内键"].split("|"), loc)
        for s in entries:
            require(all(r[k] == s[k] for k in ("原址", "题名", "同址组")), loc)
        require(r["原件定位"].strip() and r["影响与建议"].strip(), loc)
        related = []
        for pair in OBS[xref][3].split():
            page, line = map(int, pair.split("."))
            key = f"B2-P{page:03d}-L{line:03d}"
            require(key in records and records[key]["原文合行"].strip(), key)
            related.append(key)
        require(related == r["关联定位"].split("|"), loc)


def check_observations(rows):
    seen = {}
    for r in rows:
        loc = r["首定位"]
        status, level, total, _ = OBS[int(r["PDF对象号"])]
        require((r["状态链"], r["本次读到"], r["总页数"]) == (status, level, str(total or "")), loc)
        require(total is None or int(r["跳页"]) <= total, loc)
        start, end = (datetime.strptime(r[k], "%Y-%m-%dT%H:%M:%SZ")
                      for k in ("直取开始UTC", "直取结束UTC"))
        require(start <= end and start.date().isoformat() == end.date().isoformat()
                == "2026-12-27", loc)
        address = urldefrag(r["原址"]).url
        mime = "application/pdf" if status in ("200", "415") else "text/html"
        if status.startswith("TLS-"):
            address, mime = "", ""
        elif status == "302>403":
            address = address.removesuffix(".pdf")
        elif status == "301>503":
            address = "https://www.schott.com/en-gb/request-error?" + urlsplit(address).query
        require((r["直取末址"], r["末响应类型"]) == (address, mime), loc)
        if status == "200":
            require(re.fullmatch(r"[1-9]\d*", r["响应字节"]) and
                    re.fullmatch("[a-f0-9]{64}", r["响应SHA256"]), loc)
        else:
            require(not (r["响应字节"] or r["响应SHA256"]), loc)
        fields = ("直取开始UTC", "直取结束UTC", "响应字节", "响应SHA256", "同址组")
        values = tuple(r[k] for k in fields)
        require(seen.setdefault(r["原址"], values) == values, loc)
    require(len(seen) == 17 and rows[0]["原址"] == rows[-2]["原址"], "OHARA")
    levels = {r["原址"]: r["本次读到"] for r in rows}
    require(Counter(levels.values()) == {"图文": 6, "网页文本": 6, "仅页数": 1, "未读": 4},
            "count each address once")

def check_crossrefs(rows):
    prices = {a["键"]: a for a in read(OUT.with_name("price-sources.csv"))}
    docs = {a["复读键"]: a for a in read(OUT.with_name("candidate-documents.csv"))}
    checks = {a["候选号"]: a["关联定位"] for a in read(OUT.with_name("candidate-checks.csv"))}
    annex = {a["索引键"]: a["定位ID"] for a in read(OUT.with_name("annex.csv"))}
    cases = {a["证据键"]: a for a in read(ROOT / "research/cases/M01-395.csv")}
    for r in rows:
        loc, key, url = r["首定位"], r["模块内键"], r["原址"]
        related = r["关联定位"].split("|")
        for name in filter(None, r["对照记录"].split("|")):
            if name in prices:
                q = prices[name]
                require(q["关联旧键"] == key, loc)
                if name == "Q08":
                    # A separate historical HTTP observation. No downgrade or live request.
                    old = urlsplit(q["网址"])
                    require(old.scheme == "http" and old.fragment == "page=37"
                            and old._replace(scheme="https", fragment="page=2").geturl() == url, loc)
                else:
                    require(q["网址"] == url, loc)
                if name == "Q18":
                    require(q["SHA256"] == r["响应SHA256"] and q["响应字节"] == r["响应字节"], loc)
            elif name == "MW10":
                m = cases[name]
                require(m["链接"] != url and m["链接"].endswith(".htm")
                        and set(m["定位ID"].split("|")) <= set(related), loc)
            else:
                require(checks.get(name, annex.get(name)) in related, (loc, name))
        doc_key = key.removeprefix("T02/")
        if doc_key in ("T05-S008", "T05-S024", "C/C-N42", "T04/T04-07"):
            doc = docs[doc_key]
            require(doc["查阅地址"] == url and doc["页数或像素"] == r["总页数"]
                    and r["跳页"] in doc["PDF页或纵向像素行"].split(","), loc)
            if r["本次读到"] == "图文":
                require(doc["字节"] == r["响应字节"], loc)
                # CIPO issued a different byte stream. Do not assert a change to its fields.
                require((doc["SHA256"] != r["响应SHA256"]) == (key == "T04/T04-07"), loc)
    cross = Counter(t for r in rows for t in r["对照记录"].split("|") if t)
    expected = ("EN11 CAND-P020-L009 T05-E012 CAND-P020-L009 Q07 Q08 MW10 T05-E049 "
                "CAND-P026-L005 T05-E027 T05-E042 Q10 T05-E037 Q12 T05-E054 Q18 "
                "CAND-P024-L014 T05-E065 CAND-P061-L004 T02-22 CAND-P066-L008 T04-E18 T04-E26")
    require(cross == Counter(expected.split()), "cross references")


def check_alternates(rows, records):
    """Check the two lookup copies against their own keys, separate from first GETs."""
    alt = ROOT / "review/independent"
    by_key = {r["模块内键"]: r for r in rows}
    first = next(r for r in read(alt / "pass2-first.csv") if r["定位ID"] == "B2-P079-L009")
    sources = dict(zip(first["证据键"].split("｜"), first["对应来源"].split("｜"), strict=True))
    old, new = by_key["A/N61"], by_key["D/R61"]
    require(urldefrag(new["原址"]).url == sources["154002"] and
            urldefrag(old["原址"]).url != sources["tieAZ"], "TIE-41 editions")
    require(old["跳页"] == "6" and new["跳页"] == "3" and "tieAZ" in old["影响与建议"],
            "TIE-41 page links")
    require("2006年9月" in records["B2-P079-L009"]["原文合行"], "TIE-41 old reference")

    history = (alt / "prices-first.md").read_text(encoding="utf-8-sig")
    report = REPORT.with_suffix(".md").read_text(encoding="utf-8-sig")
    issue = by_key["T05-S069"]
    epa = "https://epa.oszk.hu/03000/03054/00318/pdf/EPA03054_meteor_2004_11.pdf#page=67"
    digest = "7a0f7a9925fee7fa7bb72871690344cfc03d9f46d3ae6f28f3deca6fdeb31a4e"
    q12 = next(r for r in read(OUT.with_name("price-sources.csv")) if r["键"] == "Q12")
    require(issue["原址"] == q12["网址"] != epa and digest != q12["SHA256"], "EPA vs Q12")
    require(any(epa in s and digest in s for s in history.splitlines()), "EPA evidence")
    require("EPA" in issue["影响与建议"] and issue["跳页"] == "67", "EPA page")
    for url, sha in [
        (epa, digest),
        (sources["tieAZ"] + "#page=6",
         "d781b67491b0d4372a9b1c1e8503d290ce88154f8e7a78842cf79f54b09f7399"),
    ]:
        require(any(url in s and sha in s for s in report.splitlines()), url)
    for n, price in enumerate(("217,500", "348,000", "435,000", "638,500", "667,000"), 6):
        loc = f"B2-P023-L{n:03d}"
        require(loc in issue["关联定位"].split("|") and
                records[loc]["原文合行"].endswith("｜" + price), loc)


def check_museum(rows, records):
    """Keep the printed link and the proposed page distinct."""
    by_key = {r["模块内键"]: r for r in rows}
    slides, history = by_key["T05-S008"], by_key["T05-S009"]
    require(slides["跳页"] == "17" and history["跳页"] == "18", "museum draft links")
    proposal = urldefrag(history["原址"]).url + "#page=21"
    report = REPORT.with_suffix(".md").read_text(encoding="utf-8-sig")
    require(any("146.17" in line and history["原址"] in line and
                "](" + proposal + ")" in line for line in report.splitlines()), "museum proposal")
    # Check the recorded scope of the figure separately from the proposed deep link.
    note = [line for line in report.splitlines() if line.startswith("- **146.17 · T05-S009**")]
    advice = history["影响与建议"]
    require(len(note) == 1 and all("第 18 页为生产额图" in t and t.count("出口量") == 1
                                   for t in (note[0], advice)), "museum production value")
    require("。不能由生产额推出天文镜出口量。" in advice and
            "。不能用它表示天文镜出口量。" in note[0], "museum export limitation")
    require("缺天体望远镜专数" in note[0] and
            "1950–1955 年还用望远镜和双筒合计数估算" in note[0], "museum estimate")
    pair = "T05-S009 T05-S037"
    event = next(r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")
                 if r["ID"] == "T05-E012")
    annex = next(r for r in read(OUT.with_name("annex.csv")) if r["索引键"] == event["ID"])
    require(event["来源键及原件位置"] == annex["对读键"] == pair and
            event["事件日期"] == "1986" and event["主体"] == "行业", "T05-E012 sources")
    passage, timeline = history["关联定位"].split("|")
    require(annex["定位ID"] == timeline and records[timeline]["原文合行"].startswith("1986｜行业｜"),
            "T05-E012 timeline")
    require("哈雷彗星热退潮与日元升值" in records[passage]["原文合行"], "20.7 demand")
    rate = next(r for r in read(SOURCE) if r["模块内键"] == "T05-S037")
    require("](" + rate["原址"] + ")" in report, "20.7 exchange rates")


def check_pdf(rows, records):
    from pdf_layers import groups, open_book, page_links, text_lines
    pages = groups(records)
    links = {}
    with open_book() as book:
        targets = {int(records[r["首定位"]]["PDF页"]) for r in rows}
        for p in sorted(targets | {20, 23, 79, 80, 119}):
            page = book[p - 1]
            text_lines(page, pages[p])
            links.update(page_links(page, pages[p]))
        for r in rows:
            loc = r["首定位"]
            link = links[loc]
            require(link["uri"] == r["原址"] and str(link["xref"]) == r["PDF对象号"], loc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also verify the local draft 2 annotations")
    args = parser.parse_args()
    rows = read(REPORT)
    records = {r["定位ID"]: r for r in read(S00)}
    check_scope(rows, read(OUT), records)
    check_observations(rows)
    check_crossrefs(rows)
    check_alternates(rows, records)
    check_museum(rows, records)
    if args.pdf:
        check_pdf(rows, records)
    print("PASS tieAZ and EPA lookup references, five advertised prices. Original GETs unchanged.")
    print("PASS 23 page targets = 5 T07 + 18 entries at 17 URLs. "
          + ("18 draft links checked." if args.pdf else "Offline records only."))


if __name__ == "__main__":
    main()
