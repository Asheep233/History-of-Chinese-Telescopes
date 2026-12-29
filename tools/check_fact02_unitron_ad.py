"""Check FACT-02 Unitron against the draft and ledgers. No network, OCR or file writes."""
import argparse
from hashlib import sha256
from pathlib import Path

from check_annex import DATA, INDEX, chronological, compact, enterprises
from check_bibliography import OUT, ROOT, S00, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = ROOT / "review/screening/FACT-02-unitron-ad"
HEADER = "定位ID 原文片段 沿用键 核对事项 核读键 核读链接 原件日期与位置 支持范围 反证与限制 可信程度及理由 建议写法".split()
PARA, EVENT, NAME, PRICE = "B2-P020-L004", "B2-P119-L005", "B2-P126-L014", "B2-P129-L005"
COUNTS = {EVENT: 4, NAME: 3, PRICE: 8}
BOOKS = {"T05-S001": "B2-P146-L009", "T05-S002": "B2-P146-L010"}
AD = "https://company7.com/library/unitron/graphics/Unitron_1951_United_Trading685481.jpg"
AP01 = "https://company7.com/library/unitron/notes.html"
DIGEST = "1cc9c0b405a1ceda88301c8a16087a5becbf973f32ed8704559042e548f21ba2"
# Reading order: two pictures, three products. Do not infer a mount from the left image.
COLUMNS = [
    ["左", "NS 127", "1.6", "折射镜", "75"],
    ["中", "NS 114", "2.4", "经纬式折射镜", "125"],
    ["右", "NS 128", "2.4", "赤道式折射镜", "225"],
]


def check_reference(path):
    import pymupdf

    data = path.read_bytes()
    require(sha256(data).hexdigest() == DIGEST, "different edition of T05-S002")
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        require(len(doc) == 18, "page count")
        anchors = {
            1: ["NS 127, NS 114, and NS 128", "February 1952"],
            2: ["Figure 1", "October 1951"],
            6: ["4-inch Unitron objectives were made by different companies"],
            7: ["5- Polarex 102 F/15 refractor (OTA)", "6- Unitron 102 F/15 refractor Model 132",
                "10- Polarex 60mm F/15 refractor OTA"],
            9: ["Figure 9", "Model 132"], 12: ["Figure 15", "Model 132"],
            13: ["Figure 16", "Model 132"], 18: ["Figure 26", "Polarex 102 mm objective"],
        }
        for p, terms in anchors.items():
            text = compact(doc[p-1].get_text())
            for part in terms:
                require(compact(part) in text, (p, part))


def verify(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    bib = {r["模块内键"]: r for r in read(OUT)}
    prices = {r["键"]: r for r in read(STEM.parent / "price-sources.csv")}
    changes = {r["提案号"]: r for r in read(STEM.parent / "price-changes.csv")}
    index = {r["定位ID"]: r for r in read(INDEX)}
    links = {}
    for k, a in BOOKS.items():
        require(bib[k]["首定位"] == a, (k, a))
        links[k] = bib[k]["网址"]
    require(prices["Q03"]["网址"] == links["T05-S001"], "Q03")
    for k, a in (("PRC-005", PARA), ("PRC-024", PRICE)):
        require(changes[k]["定位ID"] == a and changes[k]["依据键"] == "Q03|Q49", k)
    for a, k, table in ((EVENT, "T05-E001", chronological), (NAME, "EN11", enterprises)):
        old, = [r for r in table() if r[0] == a]
        require(old[1] == index[a]["索引键"] == k and old[4] == index[a]["对读键"], k)
    require(AP01 in (STEM.parent / "annex.md").read_text("utf-8-sig"), "AP01")
    links.update({"T05-S001 放大图": AD, "AP01": AP01, "Q03": prices["Q03"]["网址"]})
    require(all(f"({u})" in notes for u in [*links.values(), prices["Q49"]["网址"]]), "note URLs")
    require(DIGEST in notes and "T-10" in notes and "T-8" in notes, "copy identification")
    require(len(rows) == len({r["核对事项"] for r in rows}) == 14, "claim coverage")
    require({r["定位ID"] for r in rows} == {PARA, EVENT}, "scope")
    for r in rows:
        a, k = r["定位ID"], r["沿用键"]
        require(list(r) == HEADER and all(v and v.strip() for v in r.values()), (a, "fields"))
        require(r["原文片段"] in source[a]["原文合行"], (a, "quotation"))
        require(k in (["T05-E001"] if a == EVENT else ["T05-E001", "EN11", "PRC-005"]), (a, k))
        require([links[x] for x in r["核读键"].split("|")] == r["核读链接"].split("|"),
                (a, "evidence links"))
    table = [s[1:-1].split("|") for s in notes.splitlines() if s.startswith(("|左|", "|中|", "|右|"))]
    require(table == COLUMNS, "ad headings, product order or prices")
    for pos, model, size, kind, usd in table:
        r, = [z for z in rows if z["核对事项"] == f"{pos}栏 {model}"]
        require(r["核读键"] == "T05-S001 放大图|T05-S002", model)
        require(all(s in r["支持范围"] for s in (model, size + " 英寸", kind, " " + usd + " 美元")), model)
    for num, model in ((5, "Polarex 102"), (6, "Unitron 102"), (10, "Polarex 60")):
        row, = [r for r in rows if r["核对事项"].startswith(f"藏品第 {num} 项")]
        require(model in row["支持范围"] and row["核读键"] == "T05-S002", num)
    cells = DATA[PRICE].split("｜")
    require(cells[0] == "1952" and cells[4:7] == ["USD", "125", "回顾价"], PRICE)
    return source, {a: links[k] for k, a in BOOKS.items()}


def check_pdf(source, targets):
    by_page = groups(source)
    with open_book() as book:
        for p in (20, 119, 126, 129, 146):
            page, items = book[p-1], by_page[p]
            lines = text_lines(page, items)
            if COUNTS.keys() & lines.keys():
                cells = dict(tables(page, items, lines))
                for a in COUNTS.keys() & lines.keys():
                    require(len(cells[a]) == COUNTS[a], a)
                    require(compact("｜".join(cells[a])) == compact(DATA[a]), (a, "cells"))
            if p == 146:
                links = page_links(page, items)
                for a, url in targets.items():
                    require(links[a]["uri"] == url, (a, "link"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="verify draft PDF")
    parser.add_argument("--reference", type=Path, help="optional local T05-S002, 18-page edition")
    args = parser.parse_args()
    rows = read(STEM.with_suffix(".csv"))
    result = verify(rows, STEM.with_suffix(".md").read_text("utf-8"))
    if args.pdf:
        check_pdf(*result)
    if args.reference:
        check_reference(args.reference)
    print(f"PASS {len(rows)} claims, {len(COLUMNS)} ad entries, {len(COUNTS)} linked tables, "
          f"draft PDF={args.pdf}, T05-S002={args.reference is not None}. Ad images require visual review.")


if __name__ == "__main__":
    main()
