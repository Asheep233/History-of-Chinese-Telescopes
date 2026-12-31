"""Check two SRC-02 archive entries, optionally with the draft and two local copies."""
import argparse
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("SRC-02-zeiss-and-shen")
FIELDS = ("来源键 书目定位 原表行 PDF对象号 引用定位 原址 检查日UTC 状态 存档时刻UTC 存档原网址 "
          "存档定位 文件字节 文件SHA256 总页数 PDF页 区域 页图所见 缺失影响与修复建议").split()
Z, C = "T05-S053", "T01/S19"
BOOK = {Z: ("B2-P148-L002", 1119, 535), C: ("B2-P149-L011", 944, 574)}
# Wayback matched a different scheme and host for the claim. Keep this distinction explicit.
COPIES = {
    Z: ("https://www.zeiss.com/content/dam/corporate-new/about-zeiss/history/downloads/the_companys_history_of_zeiss-at_a_glance.pdf",
        "20230214073054", 14, 127921, "a6e1af442c81ba225815980ebe92fc87ab0438f18aac67e1fc38f745d2c929bb"),
    C: ("http://consumerlawgroup.ca/pdf/0/5/5/1/Statement-of-Claim.pdf",
        "20250802132400", 33, 202397, "006b3a17e61f68ce896984f7a8bb3ecff00570cebd415fc6d73161785021380f"),
}
STATE = {Z: "直取 404，同址存档 200，核页图", C: "直取 403，异址存档 200，核页图"}
GROUP = "021.009 022.001 120.007"
PAGES = {
    (Z, 1): "148.002", (Z, 5): "148.002", (Z, 6): "021.009", (Z, 7): "021.009 120.007",
    (Z, 9): GROUP, (Z, 10): GROUP, (Z, 11): GROUP, (Z, 14): GROUP,
    (C, 1): "149.011", (C, 7): "028.002 149.011",
}
CASE = "CV-20-00084692-00CP"
NAME = "Dazhong/Dar Tson “David” Shen"


def check(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    bib = {r["首定位"]: r for r in read(OUT)}
    original = read(SOURCE)
    by_page = {(r["来源键"], int(r["PDF页"])): r for r in rows}
    require(len(rows) == len(PAGES) and by_page.keys() == PAGES.keys(), "page coverage")
    for (key, n), refs in PAGES.items():
        row = by_page[key, n]
        loc, line, xref = BOOK[key]
        alt, stamp, count, size, digest = COPIES[key]
        uri = alt if key == Z else "https://www.consumerlawgroup.ca/pdf/0/5/5/1/Statement-of-Claim.pdf"
        record = original[line - 2]
        require(bib[loc]["模块内键"] == record["模块内键"] == key, loc)
        require(bib[loc]["网址"] == record["原址"] == uri and bib[loc]["原表行"] == str(line), loc)
        dt = datetime.strptime(stamp, "%Y%m%d%H%M%S")
        target = f"https://web.archive.org/web/{stamp}id_/{alt}#page={n}"
        ids = ["B2-P" + t.replace(".", "-L") for t in refs.split()]
        require(all(i in source for i in ids) and target in notes, (key, n, "reference"))
        require(list(row) == FIELDS and all(v and v.strip() for v in row.values()), (key, n))
        fixed = [key, loc, str(line), str(xref), "|".join(ids), uri, "2026-12-29", STATE[key],
                 dt.strftime("%Y-%m-%dT%H:%M:%SZ"), alt, target, str(size), digest, str(count), str(n)]
        require([row[f] for f in FIELDS[:len(fixed)]] == fixed, (key, n, "locator"))
    for pair, term in [((Z, 6), "1990 年 6 月底"), ((Z, 7), "1991 年 10 月"),
                       ((Z, 9), "1995 年 2 月 16 日"), ((Z, 11), "1996 年 10 月 1 日"),
                       ((Z, 14), "1995 至 2000 年"), ((C, 1), CASE), ((C, 7), NAME)]:
        require(term in by_page[pair]["页图所见"] and term in notes, pair)
    events = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}
    for event, date, cited in [("T05-E022", "1995", Z), ("T05-E023", "1995秋", "T05-S054 T05-S055")]:
        require(events[event]["事件日期"] == date and events[event]["来源键及原件位置"] == cited, event)
    claim, = [r for r in read(ROOT / "research/editorial/F-868cd35d8e9a.csv") if r["原键"] == C]
    require((claim["全书号"], claim["分稿键"], claim["日期"], claim["定位"]) ==
            ("25", "S419", "2020-10-13", "诉状第7页第5段"), C)
    require(claim["网址"] == bib[BOOK[C][0]]["网址"] and CASE in claim["文献"], C)
    return source, bib


def draft(source, bib):
    pages = groups(source)
    with open_book() as book:
        for n in (21, 22, 28, 120, 148, 149):
            page, items = book[n-1], pages[n]
            runs = text_lines(page, items)
            if n == 120:
                grid = dict(tables(page, items, runs))
                for loc in ("B2-P120-L007", "B2-P120-L008"):
                    require(len(grid[loc]) == 4 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)
            for loc, _, obj in BOOK.values():
                if int(source[loc]["PDF页"]) == n:
                    link = page_links(page, items)[loc]
                    require((link["xref"], link["uri"]) == (obj, bib[loc]["网址"]), loc)


def local_copy(key, path):
    import pymupdf
    _, _, count, size, digest = COPIES[key]
    require(path.is_file() and path.stat().st_size == size, path)
    data = path.read_bytes()
    require(data.startswith(b"%PDF-") and sha256(data).hexdigest() == digest, (key, "version"))
    with pymupdf.open(stream=data, filetype="pdf") as f:
        require(len(f) == count, key)
        t = {n: " ".join(f[n-1].get_text().split()) for k, n in PAGES if k == key}
    if key == Z:
        require(t[6].endswith("The companies") and t[7].startswith("Jenoptik GmbH"), "6 to 7")
        require(t[7].index("1991") < t[7].index("Stephan Paetrow") < t[7].index("October 1991"), 7)
        require(t[9].index("16 February 1995") < t[9].index("five-pillar") < t[9].index("core competencies"), 9)
        require("1 October 1996" in t[11] and "between 1995 and 2000" in t[14], "implementation")
    else:
        require(all(CASE in page and "13-Oct-2020" in page for page in t.values()), "case header")
        require("STATEMENT OF CLAIM" in t[1] and t[7].startswith("- 7 -"), "caption and folio")
        # An earlier date also ends in "5.". Match the paragraph in its own section.
        para, marker, _ = t[7].partition("A. Synta 5. ")[2].partition(" 6. ")
        require(marker and NAME in para, "case paragraph 5")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="check the draft PDF")
    cli.add_argument("--copies", nargs=2, type=Path, metavar=("ZEISS", "CLAIM"))
    args = cli.parse_args()
    records = read(STEM.with_suffix(".csv"))
    validated = check(records, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        draft(*validated)
    if args.copies:
        local_copy(Z, args.copies[0])
        local_copy(C, args.copies[1])
    print(f"PASS {len(records)} archive locators, draft={args.pdf}, copies={bool(args.copies)}. Review context manually.")
