"""Check the SRC-02 Meade source map and optional local PDFs. No HTTP or OCR."""
import argparse
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import re

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("SRC-02-meade-scan-pages")
FIELDS = ("来源键 书目定位 原表行 PDF对象号 引用定位 原址 检查日UTC 状态 存档时刻UTC 存档定位 "
          "文件字节 文件SHA256 总页数 PDF页 印页 区域 页图对象 页图SHA256 页图所见 缺失影响与修复建议").split()
BOOK = {
    "T05-S023": ("B2-P147-L002", 1089, 503, "https://www.sec.gov/Archives/edgar/vprr/0302/03021076.pdf#page=18"),
    "T01/S14": ("B2-P149-L006", 939, 569, "https://www.sec.gov/Archives/edgar/vprr/0706/07067839.pdf"),
}
ARCHIVES = {
    "T05-S023": ("20250415044557", 64, 4056009,
                 "422a12885331360740b41b01b02489dd8057a6b15b84561353d6884a187af8c4"),
    "T01/S14": ("20210417105642", 91, 3775344,
                "8460993c3922cc43ed67c309e1ed3e58449cb681f2c11fa003a49d24d85db88e"),
}
PAGES = {
    ("T05-S023", 1): ("封面", 5, "147.002"),
    ("T05-S023", 7): ("未标", 30, "147.002"),
    ("T05-S023", 11): ("1", 47, "147.002"),
    ("T05-S023", 17): ("7", 72, "026.007|121.020"),
    ("T05-S023", 18): ("8", 76, "026.007|035.001|121.020"),
    ("T01/S14", 1): ("封面", 5, "149.006|121.027"),
    ("T01/S14", 14): ("10", 60, "061.010|062.001|062.003|121.027"),
    ("T01/S14", 15): ("11", 64, "061.010|062.001|062.003|121.027"),
}
# File-relative physical lines with the header included. The source copies remain untouched.
CROSSWALK = [
    ("chapters/F-71f8ba6e427d", 15, "日期"),
    ("editorial/F-101426e4f440", 74, "发表日期"),
    ("editorial/F-129bf1ca874b", 24, "发表日期"),
    ("editorial/F-5cc2677aeba5", 76, "定位"),
    ("editorial/F-868cd35d8e9a", 29, "日期"),
    ("editorial/F-9975883fea32", 939, "核验记录与限制"),
    ("editorial/F-a0529f24c4a5", 95, "日期"),
    ("editorial/F-dc6538f381af", 24, "发表日期"),
    ("industry/F-1ad82b19b64f", 15, "发表或定位"),
    ("industry/F-2ec638fefcb0", 15, "发表或版本"),
    ("industry/F-992933a2b4dc", 24, "发表日期"),
]


def matrix(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def crosswalk(notes):
    for stem, line, field in CROSSWALK:
        path = ROOT / "research" / (stem + ".csv")
        original, = (ROOT / "originals").glob("*/" + path.name)
        row = matrix(original)
        i = row[0].index(field)
        require("封面收件章06-21" in row[line-1][i], original)
        # Check the rest of the cited record without requiring the misread date in the working copy.
        working = matrix(path)
        other = working[line-1]
        require(row[0] == working[0] and row[line-1][:i] + row[line-1][i+1:] == other[:i] + other[i+1:], stem)
        require(f"research/{stem}.csv#L{line}" in notes, stem)
    downstream = matrix(ROOT / "data/synta.csv")[23]
    source = matrix(ROOT / "research/industry/F-992933a2b4dc.csv")[23]
    require(downstream[0] == "SYNTA-023" and downstream[-1] == "F-992933a2b4dc", "data source")
    require(downstream[1:4] + downstream[5:-1] == source[:3] + source[4:], "event fields")
    saved = ROOT / "originals/research/F-f2b01833c9c4.html"
    require(saved.read_text("utf-8-sig").count("封面收件章06-21") == 2, "historic index")


def verify(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    bib = {r["首定位"]: r for r in read(OUT)}
    raw = read(SOURCE)
    for key, (loc, line, _, url) in BOOK.items():
        item, original = bib[loc], raw[line-2]
        require(item["原表行"] == str(line) and item["模块内键"] == original["模块内键"] == key, loc)
        require(item["网址"] == original["原址"] == url, key)
    data = {(r["来源键"], int(r["PDF页"])): r for r in rows}
    require(len(rows) == len(PAGES) and data.keys() == PAGES.keys(), "page coverage")
    for (key, n), (printed, obj, refs) in PAGES.items():
        r = data[key, n]
        loc, line, xref, url = BOOK[key]
        stamp, count, size, digest = ARCHIVES[key]
        require(list(r) == FIELDS and all(v and v.strip() for v in r.values()), (key, n))
        require((r["书目定位"], r["原表行"], r["PDF对象号"], r["原址"]) ==
                (loc, str(line), str(xref), url), (key, "draft"))
        dt = datetime.strptime(stamp, "%Y%m%d%H%M%S")
        require(r["存档时刻UTC"] == dt.strftime("%Y-%m-%dT%H:%M:%SZ"), stamp)
        expected = "https://web.archive.org/web/" + stamp + "id_/" + url.split("#")[0]
        require(r["存档定位"] == f"{expected}#page={n}", (key, n, "archive"))
        require((r["总页数"], r["文件字节"], r["文件SHA256"]) ==
                (str(count), str(size), digest), (key, "version"))
        require((r["检查日UTC"], r["状态"]) == ("2026-12-29", "存档 200，人工核页图"), key)
        require((r["印页"], r["页图对象"]) == (printed, str(obj)) and
                re.fullmatch("[0-9a-f]{64}", r["页图SHA256"]), (key, n, "image"))
        ids = ["B2-P" + part.replace(".", "-L") for part in refs.split("|")]
        require(r["引用定位"] == "|".join(ids) and all(t in source for t in ids), refs)
    cover = data["T01/S14", 1]
    for stamp in ("RECEIVED 为 JUN 18 2007", "PROCESSED 为 JUN 21 2007"):
        require(stamp in cover["页图所见"], stamp)
    require("2007-06-18 收件和 2007-06-21 处理" in cover["缺失影响与修复建议"], "dates")
    require("供应商多数" in data["T05-S023", 18]["页图所见"] and
            "全部" in data["T01/S14", 15]["页图所见"], "cross-page claims")
    crosswalk(notes)
    return data, source


def check_draft(source):
    by_page = groups(source)
    with open_book() as book:
        for p in (26, 35, 61, 62, 121, 147, 149):
            page, items = book[p-1], by_page[p]
            lines = text_lines(page, items)
            if p == 121:
                grid = dict(tables(page, items, lines))
                for loc in ("B2-P121-L020", "B2-P121-L027"):
                    require(len(grid[loc]) == 4 and "｜".join(grid[loc]) == source[loc]["原文合行"], loc)
            if p in (147, 149):
                actual = page_links(page, items)
                for key, _, obj, uri in BOOK.values():
                    if int(source[key]["PDF页"]) == p:
                        require((actual[key]["xref"], actual[key]["uri"]) == (obj, uri), key)


def check_scan(data, key, path):
    import pymupdf
    _, count, size, digest = ARCHIVES[key]
    require(path.is_file() and path.stat().st_size == size, path)
    file = path.read_bytes()
    require(sha256(file).hexdigest() == digest, (key, "hash"))
    with pymupdf.open(stream=file, filetype="pdf") as doc:
        require(len(doc) == count, key)
        for n, page in enumerate(doc, 1):
            refs = page.get_images()
            require(len(refs) == 1 and not page.get_text().strip(), (key, n, "scan"))
            if (key, n) in data:
                row = data[key, n]
                obj = refs[0][0]
                require(str(obj) == row["页图对象"], (key, n, obj))
                require(sha256(doc.xref_stream_raw(obj)).hexdigest() == row["页图SHA256"], (key, n))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="check draft PDF")
    cli.add_argument("--scans", nargs=2, type=Path, metavar=("FY2003", "FY2007"),
                     help="check draft and two separately supplied historical scan files")
    args = cli.parse_args()
    data, source = verify(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text("utf-8"))
    if args.pdf or args.scans:
        check_draft(source)
    if args.scans:
        for key, path in zip(ARCHIVES, args.scans, strict=True):
            check_scan(data, key, path)
    print(f"PASS {len(PAGES)} page records, {len(CROSSWALK)} source pairs, "
          f"draft={bool(args.pdf or args.scans)}, scans={bool(args.scans)}. Read stamps manually.")
