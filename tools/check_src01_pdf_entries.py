"""Check the SRC-01 PDF entries offline. Never request external documents."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

REPORT = OUT.with_name("SRC-01-pdf-entries.csv")
FIELDS = ("首定位 模块内键 原表行 PDF对象号 题名 原址 同址组 旧全书号 关联图号 "
          "直取开始UTC 直取结束UTC 状态链 直取末址 末响应类型 响应字节 响应SHA256 "
          "本次读到 总页数 本次核对物理页 对照记录 关联定位 原件定位 影响与建议").split()
# Draft object number -> first GET, reading level, page count, pages read, cross-references, S00.
# A page supplied only by a prior record does not belong in the pages-read column.
OBS = {
    358: ("200", "图文", "21", "12|14", "Q25|Q24", "7.6 9.5 69.9 69.10"),
    446: ("403", "网页文本", "7", "2|3", "", "58.6 96.6"),
    535: ("404", "同址索引文本", "", "", "CAND-P021-L009|T05-E022", "21.9 22.1 120.7"),
    552: ("200", "图文", "7", "4|7", "Q13|T05-E061",
          "23.14 24.5 24.12 122.10 130.11 130.12 130.17"),
    555: ("200", "图文", "167", "26|27", "T01/S02|CAND-P028-L002|T01-01|T01-05|T01-18",
          "27.10 28.2 29.3 119.16 120.2 121.16"),
    569: ("403", "仅页数", "91", "", "T01-23", "62.3 121.27"),
    574: ("403", "网页文本", "33", "1|7", "", "28.2"),
    749: ("200", "图文", "1", "1", "SC-122", "74.9 131.9"),
    976: ("200", "图文", "28", "22", "BF7|BF8|BF9", "81.3 82.5"),
}
# The other three byte streams are checked against existing tables below.
DIRECT = {
    358: ("2233845", "45fbee4f22340ad56a968e164566760fd63c378d471fda297f9adf7f88d3cd95"),
    749: ("242499", "491f5374a7869d733cc960af808682a88fd93a8e8311730815ee773b7af51da6"),
}


def select_entries(refs, source):
    def is_pdf(url):
        return urlsplit(url).path.lower().endswith(".pdf")

    require(len(refs) == 592 and not any(".pdf" in a["另址"].lower() for a in refs), "Appendix 10")
    entries = [a for a in refs if is_pdf(a["网址"])]
    require(len(entries) == 70 and len({a["网址"] for a in entries}) == 51, "PDF paths")
    for a in entries:
        require(all(source[int(n)]["原址"] == a["网址"] for n in a["原表行"].split("|")),
                a["首定位"])
    # D/D53 lacks a T07 field in the bibliography. Check the URL in the test report register.
    tests = read(ROOT / "research/images/F-068caa91b80e.csv")
    c039 = {t["原始网址"] for t in tests if t["本包号"] == "T07-C039"}
    extra = [a for a in entries if a["网址"] in c039]
    require(len(c039) == len(extra) == 1 and extra[0]["模块内键"] == "D/D53"
            and extra[0]["首定位"] == "B2-P162-L014" and not extra[0]["T07文献"], "C039")
    t07 = [a for a in entries if a["T07文献"]] + extra
    jumps = [a for a in entries if not a["T07文献"] and "#page=" in a["网址"]]
    rest = [a for a in entries if a not in t07 and a not in jumps]
    for part, count, unique in ((t07, 46, 28), (jumps, 15, 14), (rest, 9, 9)):
        require(len(part) == count and len({a["网址"] for a in part}) == unique, "coverage")
    return rest


def check_scope(rows, refs, records):
    source = dict(enumerate(read(SOURCE), 2))
    selected = select_entries(refs, source)
    require(len(rows) == len(selected) == len(OBS), "scope")
    for r, a, xref in zip(rows, selected, OBS):
        loc = a["首定位"]
        require(list(r) == FIELDS and None not in r.values(), loc)
        for field in ("首定位", "模块内键", "原表行", "旧全书号", "关联图号"):
            require(r[field] == a[field], (loc, field))
        require(r["PDF对象号"] == str(xref) and not (a["另址"] or a["续定位"]), loc)
        require(r["原址"] == a["网址"], loc)
        url = urlsplit(r["原址"])
        require(url.scheme == "https" and not url.fragment, loc)
        require(records[loc]["原文合行"] == r["题名"] + " " + url.hostname, loc)
        entries = [source[int(n)] for n in r["原表行"].split("|")]
        require([s["模块内键"] for s in entries] == r["模块内键"].split("|"), loc)
        for s in entries:
            require(all(r[k] == s[k] for k in ("原址", "题名", "同址组")), loc)
        require(r["原件定位"].strip() and r["影响与建议"].strip(), loc)
        related = []
        for pair in OBS[xref][-1].split():
            page, line = map(int, pair.split("."))
            key = f"B2-P{page:03d}-L{line:03d}"
            require(key in records and records[key]["原文合行"].strip(), key)
            related.append(key)
        require(related == r["关联定位"].split("|"), loc)


def check_observations(rows):
    previous = None
    for r in rows:
        loc, obj = r["首定位"], int(r["PDF对象号"])
        fields = ("状态链", "本次读到", "总页数", "本次核对物理页", "对照记录")
        require(tuple(r[k] for k in fields) == OBS[obj][:-1], loc)
        for n in filter(None, r["本次核对物理页"].split("|")):
            require(1 <= int(n) <= int(r["总页数"]), loc)
        start, end = (datetime.strptime(r[k], "%Y-%m-%dT%H:%M:%SZ")
                      for k in ("直取开始UTC", "直取结束UTC"))
        require(start <= end and start.date().isoformat() == end.date().isoformat()
                == "2026-12-27" and (previous is None or previous <= start), loc)
        previous = end
        ok = r["状态链"] == "200"
        require(r["直取末址"] == r["原址"], loc)
        require(r["末响应类型"] == ("application/pdf" if ok else "text/html"), loc)
        if not ok:
            require(not (r["响应字节"] or r["响应SHA256"]), loc)
        if obj in DIRECT:
            require((r["响应字节"], r["响应SHA256"]) == DIRECT[obj], loc)
    require(Counter(r["本次读到"] for r in rows) ==
            {"图文": 5, "网页文本": 2, "仅页数": 1, "同址索引文本": 1}, "reading levels")


def check_crossrefs(rows):
    prices = {a["键"]: a for a in read(OUT.with_name("price-sources.csv"))}
    docs = {a["复读键"]: a for a in read(OUT.with_name("candidate-documents.csv"))}
    checks = {a["候选号"]: a for a in read(OUT.with_name("candidate-checks.csv"))}
    annex = {a["索引键"]: a for a in read(OUT.with_name("annex.csv"))}
    borg = {a["证据键"]: a for a in read(ROOT / "review/calculations/Borg-sources.csv")}
    proposals = {a["建议号"]: a for a in read(ROOT / "review/decisions/science-changes.csv")}
    columns = {a["定位ID"]: a for a in read(OUT.with_name("pdf-columns.csv"))}
    for r in rows:
        loc, key, url = r["首定位"], r["模块内键"], r["原址"]
        size, digest = r["响应字节"], r["响应SHA256"]
        related = r["关联定位"].split("|")
        for name in filter(None, r["对照记录"].split("|")):
            if name in ("Q24", "Q25"):
                ref = prices[name]
                old, number = ("A/N01", "37147") if name == "Q24" else ("C/C-N06", "19109.4")
                require(ref["关联旧键"] == old and number in ref["证据与限制"]
                        and ref["网址"] != url, name)
            elif name == "Q13":
                ref = prices[name]
                require((ref["关联旧键"], ref["网址"], ref["响应字节"], ref["SHA256"])
                        == (key, url, size, digest), loc)
            elif name == "T01/S02":
                ref = docs[name]
                require(key == name and ref["格式"] == "PDF" and ref["查阅地址"] == url
                        and ref["页数或像素"] == r["总页数"]
                        and ref["PDF页或纵向像素行"] == r["本次核对物理页"].replace("|", ",")
                        and (ref["字节"], ref["SHA256"]) == (size, digest), loc)
            elif name.startswith("BF"):
                ref = borg[name]
                if name == "BF9":
                    require(ref["SHA256"] != digest and "日文" in ref["原件定位"], name)
                else:
                    expected = url if name == "BF7" else "https://web.archive.org/web/20241119205515id_/" + url
                    require((ref["网址"], ref["字节"], ref["SHA256"]) == (expected, size, digest), name)
            elif name == "SC-122":
                ref = proposals[name]
                target = ref["拟改定位ID"]
                col = columns[target]
                require(target in related and "0.5379" in ref["建议片段"] and col["一"] == "H-FK61"
                        and col["栏名"] == "PgF" and col["栏界或空位"] == "原图空栏"
                        and not col["六"], name)
            elif name in checks:
                ref = checks[name]
                require(set(ref["关联定位"].split("|")) <= set(related)
                        and key in ref["复读键"].split("|"), name)
            else:
                ref = annex[name]
                require(ref["定位ID"] in related and key.removeprefix("T01/") in
                        ref["对读键"].split(), name)


def check_zeiss(rows, records):
    """The search result fragments do not establish the PDF pagination."""
    row = next(r for r in rows if r["模块内键"] == "T05-S053")
    note = row["原件定位"]
    require("#page=7 指向 1991" in note and "#page=9 指向 1995-02-16" in note, "ZEISS notes")
    left, right, timeline = row["关联定位"].split("|")
    candidate = next(r for r in read(OUT.with_name("candidates.csv"))
                     if r["候选号"] == "CAND-P021-L009")
    require(records[left]["后项"] == right and records[right]["前项"] == left, "21.9-22.1")
    require(candidate["关联定位"] == f"{left}|{right}" and
            candidate["依据与追查入口"] == row["模块内键"], "ZEISS candidate")
    require(candidate["原文连读"] == " ".join(records[k]["原文合行"] for k in (left, right)),
            "ZEISS split passage")
    event = next(r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")
                 if r["ID"] == "T05-E022")
    require(event["来源键及原件位置"] == row["模块内键"] and event["型号"] == "五大业务",
            "T05-E022 source")
    prefix = "｜".join(event[k] for k in ("事件日期", "主体", "工序或事件"))
    require(event["事件日期"] == "1995" and records[timeline]["原文合行"].startswith(
            prefix + "｜公司层面"), "120.7")


def check_s02(rows, path):
    """Only parse the registered file. A PDF media type can accompany an HTML response."""
    row = next(r for r in rows if r["模块内键"] == "T01/S02")
    size = int(row["响应字节"])
    with path.open("rb") as source:
        data = source.read(size + 1)
    require(data.startswith(b"%PDF-"), "T01/S02 missing PDF header")
    require(len(data) == size, "T01/S02 unexpected size")
    require(sha256(data).hexdigest() == row["响应SHA256"], "T01/S02 different edition or content")
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        require(len(doc) == int(row["总页数"]), "T01/S02 page count")
        first, second = map(int, row["本次核对物理页"].split("|"))
        name = "".join(doc[first - 1].get_text().split())
        jobs = "".join(doc[second - 1].get_text().split())
        require("1-1-25" in name and "沈达忠" in name, "T01/S02 director")
        require(all(s in jobs for s in ("1-1-26", "中山科学院", "台湾幸达科技有限公司",
                                        "苏州信达光电科技有限公司")), "T01/S02 continuation")


def check_pdf(rows, records):
    from pdf_layers import groups, open_book, page_links, text_lines
    pages = groups(records)
    links = {}
    with open_book() as book:
        targets = {int(records[r["首定位"]]["PDF页"]) for r in rows}
        for p in sorted(targets | {21, 22, 120}):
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
    parser.add_argument("--s02", type=Path, metavar="FILE", help="verify a local copy of T01/S02 (PyMuPDF)")
    args = parser.parse_args()
    rows = read(REPORT)
    records = {r["定位ID"]: r for r in read(S00)}
    check_scope(rows, read(OUT), records)
    check_observations(rows)
    check_crossrefs(rows)
    check_zeiss(rows, records)
    if args.pdf:
        check_pdf(rows, records)
    if args.s02:
        check_s02(rows, args.s02)
        print("PASS T01/S02: local edition, 167 pages and director entry on PDF pages 26-27.")
    print("PASS ZEISS: split passage and timeline checked. External page hints only.")
    print("PASS 70 PDF paths at 51 URLs = 46 T07 + 15 other page links + 9 entries. "
          + ("9 draft links checked." if args.pdf else "Draft link check not requested."))


if __name__ == "__main__":
    main()
