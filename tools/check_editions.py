"""Check the H01/H02 edition references. Optional PDF reads use local files only."""
import argparse
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

from check_bibliography import ROOT, SOURCE, read, require
from check_originals import resolve, sources

CASES = ROOT / "research/cases"
H01 = {
    "T07-C015": ("2003-11/12", "429", "F-2080579d81b4", 11, "20031107", {
        1: ("Volume 5 Issue 6", "November / December 2003", "Lawrence Carlino",
            "600mm. Made by Synta", "$429 + shipping", "Continued on page 4"),
        4: ("Page 4 The Spectrum", "Continued from page 1", "Deep-sky performance"),
    }),
    "T07-C014": ("2004-02", "499", "F-2cfa2e7f300f", 10, "20040324", {
        2: ("2/04 - Tom Trusock", "Synta (for Orion US)", "600mm"),
        4: ("$499 for the ota", "September of 2003", "a month later", "Less than a week later"),
        6: ("three units", "two samples", "Company 7"),
        10: ("December 03 / January 04",),
    }),
    "T07-C018": ("2004-04", "499", "F-541271cb8663", 15, "20040512", {
        2: ("4/2004 Tom Trusock",),
        5: ("Orion ED80", "OTA Price - $499.00", "comprehensive review"),
    }),
}
V3 = (829264, "33d3d125ed52a11e988303bb43a5582115191ee0b8444d4b8e5829b2b0cc18db")


def pdf_pages(path, count, created, terms):
    import pymupdf

    with pymupdf.open(path) as document:
        require(len(document) == count, path)
        require(document.metadata["creationDate"].startswith("D:" + created), path)
        pages = [" ".join(page.get_text().split()) for page in document]
        for n, words in terms.items():
            for word in words:
                require(word in pages[n - 1], (path.name, n, word))
        if count == 15:
            require(any(x.get("uri") == "http://www.cloudynights.com/premium2/telescopes.htm"
                        for x in document[4].get_links()), "C018 old directory")
        return pages


def digest(path, size, checksum):
    require(path.stat().st_size == int(size), path.name)
    require(sha256(path.read_bytes()).hexdigest() == checksum, path.name)


def h01(history, use_pdf):
    notes = (CASES / "H01-issues.md").read_text(encoding="utf-8")
    original = sources()
    table = read(CASES / "H01-ed80.csv")
    ad = [r for r in table if r["source_id"] == "H01-FAAC09"]
    require(len(ad) == 2 and all(r["publication"] == "2003-09" and not r["amount_USD"]
                                 for r in ad), "FAAC")
    for n in [1, 2, 5, 12]:
        require(f"Sept_2003.PDF#page={n}" in notes, n)
    for key, (issue, price, fid, count, created, terms) in H01.items():
        row, = [r for r in table if r["source_id"] == key]
        require((row["publication"], row["amount_USD"]) == (issue, price), key)
        match = history[key]
        require(match["catalog_exact_match"] == fid, fid)
        path = resolve(original[fid])
        digest(path, match["bytes"], match["sha256"])
        for n in terms:
            require(f"{path.name}#page={n})" in notes, (fid, n))
        if use_pdf:
            pages = pdf_pages(path, count, created, terms)
            prices = [i for i, s in enumerate(pages, 1) if "$" + price in s]
            require(prices == [int(match["url"].split("#page=")[1])], (fid, prices))
    require("H01-JAN" in notes and "H01-CN2461" in notes and "itemID=6306" in notes, "follow-up")


def h02(history, manual, sheet):
    entries = read(CASES / "H02-editions.csv")
    article = (CASES / "H02-editions.md").read_text(encoding="utf-8")
    versions = {"H02-SR297", "H02-SR297G", "H02-SR-EN", "E/74", "H02-RED", "H02-AT115",
                "H02-AT-M", "H02-R3", "H02-R3-M"}
    counts = Counter({s: 1 for s in versions})
    counts.update(["H02-AT-M", "H02-R3-M"])
    require(Counter(r["来源键"] for r in entries) == counts, "edition keys")
    fields = {r["field"] for r in read(CASES / "H02-115.csv")}
    require(len(fields) == 9 and fields == {s for r in entries for s in r["原表字段"].split("/")},
            "original matrix fields")
    urls = {r["来源键"]: r["网址"] for r in entries}
    require(all(r["网址"] == urls[r["来源键"]] and all(r.values()) for r in entries), "source link")
    for r in read(CASES / "sky-sources.csv"):
        if r["source_id"] in versions:
            require(urls[r["source_id"]] == r["url"], r["source_id"])
    ting, = [r for r in read(SOURCE) if r["模块内键"] == "E/74"]
    require(urls["E/74"] == ting["原址"], "Ting source")
    main = history["H02-AT-M"]
    require(urls["H02-AT-M"] == main["url"], "series version")
    for key, (size, checksum) in (("H02-AT-M", (main["bytes"], main["sha256"])), ("H02-R3-M", V3)):
        require(f"|{key}|" in article and f"|{size}|" in article and checksum in article, key)
    for key, terms in {
        "H02-AT115": ("75 mm", "95 mm", "15.25 lb"),
        "H02-AT-M": ("3.66 英寸", "93 mm", "13 lb", "AT152EDT"),
        "H02-RED": ("M63×1", "55 mm", "644 mm"),
        "H02-R3": ("M92 外牙", "43.8 mm", "55 mm", "644 mm"),
        "H02-R3-M": ("728 mm", "最后光学表面", "54 或 57 mm"),
    }.items():
        material = " ".join(r["核对内容"] + r["差异或边界"] for r in entries if r["来源键"] == key)
        require(all(term in material for term in terms), key)
    require(Decimal("3.66") * Decimal("25.4") == Decimal("92.964"), "inch conversion")
    require(round(Decimal("32.38") * Decimal("25.4")) == 822, "tube with shield extended")
    require(round(Decimal("27.25") * Decimal("25.4")) == 692, "tube with shield retracted")
    require(805 * 8 == 644 * 10 and 644 * 10 == 115 * 56 and 910 * 8 == 728 * 10, "reduction")
    if manual:
        digest(manual, main["bytes"], main["sha256"])
        require(not any(pdf_pages(manual, 4, "20250228", {})), "image-only manual")
    if sheet:
        digest(sheet, *V3)
        pdf_pages(sheet, 2, "20250421", {
            1: ("camera angle adjuster", "644mm", "728mm", "92mm", "55mm"),
            2: ("last optical surface", "54mm", "57mm"),
        })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="read the three H01 PDFs with PyMuPDF")
    parser.add_argument("--manual", type=Path, help="local H02-AT-M file, requires PyMuPDF")
    parser.add_argument("--sheet", type=Path, help="local H02-R3-M file, requires PyMuPDF")
    args = parser.parse_args()
    records = {r["source_id"]: r for r in read(CASES / "history-sources.csv")}
    h01(records, args.pdf)
    h02(records, args.manual, args.sheet)
    print("PASS H01 two issues, two dated reviews, three archive hashes. H02 nine fields, eleven readings.")
    if args.pdf or args.manual or args.sheet:
        print("Local PDF checks:", "H01" if args.pdf else "", "AT-M" if args.manual else "",
              "R3-M" if args.sheet else "", "Image labels require visual review.")
