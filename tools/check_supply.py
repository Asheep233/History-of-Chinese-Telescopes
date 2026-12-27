"""Check the M01 contract references, worked example and seven Bosma orders."""
import argparse
from hashlib import sha256
from decimal import Decimal
from fractions import Fraction
from html import unescape
import json
from pathlib import Path
import re

from check_bibliography import ROOT, S00, SOURCE, read, require

SENTENCES = {r["定位ID"]: r["原文合行"] for r in read(S00)}
EVENTS = {r["ID"]: r for r in read(ROOT / "research/editorial/F-101426e4f440.csv")}


def provenance():
    items = read(ROOT / "research/cases/M01-395.csv")
    require([r["证据键"] for r in items] == [f"MW{i:02d}" for i in range(1, 14)], "MW keys")
    registry = {r["模块内键"]: r["原址"] for r in read(SOURCE)}
    for r in items:
        key, origin = r["证据键"], r["来源族"]
        require(all(r.values()) and r["链接"].startswith("https://"), key)
        require(set(r["定位ID"].split("|")) <= SENTENCES.keys(), key)
        if origin in ("T05-S020", "T05-S021", "T05-S022"):
            require(r["链接"] == registry[origin], origin)
    require(len({r["链接"] for r in items}) == 9, "document families")
    require("EX-10.17" in items[2]["原件定位"] and "§2A" in items[5]["原件定位"], "agreements")
    require("1994年12月29日" in SENTENCES["B2-P026-L002"] and
            "1995年1月1日" in SENTENCES["B2-P026-L003"], "signature vs effective date")
    require(EVENTS["T05-E032"]["来源键及原件位置"] == "T05-S021", "transition")
    # Deliberately hypothetical. The previous year's purchases are the base,
    # not all suppliers' sales or this year's total orders.
    previous, current = 300_000, 350_000
    limit = Fraction(previous, 5)
    ratio = limit / (limit + current)
    require(limit == 60_000 and ratio == Fraction(6, 41), "example")
    print(f"Example only: other sources <= {limit} / {current + limit} = {float(ratio):.2%}")


def interfaces(directory=None):
    rows = read(ROOT / "research/cases/M01-interfaces.csv")
    table = {r["键"]: r for r in rows}
    require(len(rows) == len(table) == 12 and set(table) ==
            {f"MM{i:02}" for i in range(1, 11)} | {"MH95", "MS97"}, "Meade sources")
    for k, r in table.items():
        require(all(r.values()) and re.fullmatch("[a-f0-9]{64}", r["SHA256"]) and
                set(r["定位ID"].split("|")) <= SENTENCES.keys(), k)
        if k.startswith("MM"):
            require(r["链接"].startswith("https://web.archive.org/web/" + r["归档UTC或出版年"] + "id_/http://")
                    and "meade.com:80/" in r["链接"], k)
    require(table["MM03"]["SHA256"] == table["MM07"]["SHA256"] != table["MM09"]["SHA256"]
            and len({r["SHA256"] for r in rows}) == 11, "capture reuse")
    require(Decimal("25.4") * Decimal("1.25") == Decimal("31.75")
            and Decimal("25.4") * Decimal(".965") == Decimal("24.511"), "two ends")
    case = (ROOT / "research/cases/M01-interfaces.md").read_text(encoding="utf-8")
    ad = [line.strip("|").split("|") for line in case.splitlines()
          if line.startswith(("|左上|", "|右上|", "|中栏|", "|左下|", "|右下|"))]
    kits = {row[1]: row for row in ad}
    require(len(ad) == 5 and set(kits) == {"390", "395", "4500", "227", "285"}, "MH95 model list")
    for model, values in (("390", ("90／1000", "31.8", "7.7", "1,248")),
                          ("395", ("90／1000", "31.8", "12.3", "1,298")),
                          ("4500", ("114／910", "31.8", "12.3", "899")),
                          ("227", ("60／700", "24.5", "3.2", "299")),
                          ("285", ("60／900", "24.5", "9", "698"))):
        row = kits[model]
        require(len(row) == 8 and (row[2], row[4], row[6], row[7]) == values and row[5] == "31.8", model)
    price = {key: int(value[7].replace(",", "")) for key, value in kits.items()}
    require(price["395"] - price["390"] == 50 and
            Decimal(kits["395"][6]) - Decimal(kits["390"][6]) == Decimal("4.6"), "ad differences")
    pound = Decimal("0.45359237")
    require(round((27-17)*pound, 2) == Decimal("4.54") and
            round((40-31)*pound, 2) == Decimal("4.08"), "net and shipping weights")
    if directory is None:
        return

    def content(key, suffix):
        data = (directory / (key + suffix)).read_bytes()
        row = table[key]
        require(len(data) == int(row["字节数"]) and sha256(data).hexdigest() == row["SHA256"], key)
        return data

    # Compare the original response bodies without an archive toolbar.
    pages = {}
    for k in table:
        if k.startswith("MM"):
            html = content(k, ".html").decode("cp1252")
            pages[k] = " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())
    blocks = []
    for key in ("MM03", "MM07", "MM09"):
        text = pages[key]
        first = text.index("Specifications of Model 230")
        last = "Shipping Weight 13 lbs. 30 lbs. 31 lbs. 40 lbs. 40 lbs."
        block = text[first:text.index(last, first) + len(last)]
        require(all(t in block for t in ("Model 390 Model 395 Model 4500", "1000mm; f/I1 1000mm; f/11",
                                         "17 lbs. 27 lbs. 27 lbs.", "230, 285, 390, and 4500"))
                and block.count("D = 90mm, F = 1000mm, f/11") == 2, key)
        blocks.append(block)
    require(len(set(blocks)) == 1 and len(blocks[0]) == 3608, "catalogue segments")
    for k, model, focal in (("MM01", "285", "900"), ("MM06", "230", "700"), ("MM10", "285", "900")):
        text = pages[k]
        require(all(x in text for x in ("Model " + model, "focal length = " + focal + "mm",
                                        "5 x 24 viewfinder", 'eyepieces (1.25"', 'Hybrid diagonal mirror',
                                        '.965" focuser', 'accepts 1.25"')), k)
    for k, model, mount in (("MM02", "390", "Altazimuth"), ("MM04", "395", "German equatorial")):
        require(all(x in pages[k] for x in ("Model " + model, "Mounting : " + mount, "1000mm; f/11",
                                            '1.25" rack and pinion', 'Diagonal mirror (1.25"',
                                            'eyepiece (1.25"', "6 x 30 viewfinder")), k)
    require(all(x in pages["MM05"] for x in ("Model 4500", "910mm", "114mm", 'eyepiece (1.25"'))
            and re.search(r"#931.{1,110}230 and 285.{1,25}#928.{1,85}390 and 395", pages["MM08"]),
            "reflector and optional prisms")
    sec = json.loads(content("MS97", ".json"))
    data = sec["filings"]["recent"]
    entries = [(date, form, end, accession[-6:]) for date, form, end, accession in
               zip(*(data[k] for k in ("filingDate", "form", "reportDate", "accessionNumber")), strict=True)
               if "1997-06-26" <= date <= "1998-05-29" and form in ("DEF 14A", "10-K", "10-Q")]
    require(sec["cik"] == "0001032067" and sorted(entries) == [
        ("1997-06-27", "DEF 14A", "1997-07-31", "001721"),
        ("1997-07-15", "10-Q", "1997-05-31", "001830"),
        ("1997-10-15", "10-Q", "1997-08-31", "002854"),
        ("1998-01-13", "10-Q", "1997-11-30", "000067"),
        ("1998-05-29", "10-K", "1998-02-28", "001668")], "MS97 filing and report dates")
    import pymupdf
    with pymupdf.open(stream=content("MH95", ".pdf"), filetype="pdf") as doc:
        images = {r[0]: (r[2], r[3]) for r in doc[1].get_images()}
        require(not doc.is_repaired and len(doc) == 84 and
                images == {17: (1230, 500), 18: (1230, 500), 19: (1230, 500), 20: (1230, 252)},
                "MH95 p.2, check the five ad blocks visually")
    print("Matched 10 website snapshots, the scanned ad and 5 SEC filing dates.")


def original_orders():
    """Join the split row 5 across printed pp. 74 and 75, keeping the other rows separate."""
    import pymupdf

    path = ROOT / "originals/research/F-1b1eeade522d.pdf"
    require(sha256(path.read_bytes()).hexdigest() ==
            "1b1eeade522db91818a8b0e4c1d5da6a5f8139c955588bf58f36e732d0678b0b", "T07-C010")
    with pymupdf.open(path) as doc:
        pages = ["".join(doc[i].get_text().split()) for i in (74, 75)]
    head = "广州博冠光电科技股份有限公司公开转让说明书"
    require(all(s.startswith(head + str(i)) for i, s in enumerate(pages, 74)), "print pages")
    require("250万元以上的成品采购合同" in pages[0], "domestic unit context")
    # The page break splits every column, so a flat concatenation would
    # attach 合同 to 履行 and put the rest of the name after the date.
    top = ("5", "销售", "博冠", "Leupold&", "双筒望远", "美元477,040.00", "2012/5/28", "履行")
    bottom = ("", "合同", "仪器", "Stevens,Inc.李帕德公司", "镜", "", "", "完毕")
    second = pages[1].removeprefix(head + "75")
    require(pages[0].endswith("".join(top)) and second.startswith("".join(bottom)), "row 5")
    return "".join(a + b for a, b in zip(top, bottom)) + second.removeprefix("".join(bottom))


def orders(check_pdf=False):
    original = original_orders() if check_pdf else ""
    parties = {5: "Leupold&Stevens,Inc.李帕德公司", 10: "昆明腾洋光学仪器有限公司"}
    parties.update(dict.fromkeys((6, 7, 8), "FujifilmNorthAmericaCorporation富士北美公司"))
    parties.update(dict.fromkeys((9, 11), "佛山市南海威宏模具制造有限公司"))
    # T07-C010 print pp.74–75, rows 5–11. No matching of purchases to sales.
    values = [(4, 8, "04-07", "USD", "974037.00", "观靶镜"),
              (5, 11, "04-07", "CNY", "3097425.00", "观靶镜"),
              (7, 5, "05-28", "USD", "477040.00", "双筒望远镜"),
              (8, 9, "05-28", "CNY", "3038774.00", "观靶镜、双筒望远镜"),
              (9, 6, "09-07", "USD", "434775.50", "双筒望远镜"),
              (10, 7, "09-07", "USD", "433245.50", "双筒望远镜"),
              (11, 10, "09-07", "CNY", "2507290.00", "双筒望远镜")]
    for i, (line, no, day, currency, amount, kind) in enumerate(values, 17):
        if check_pdf:
            month, date = map(int, day.split("-"))
            category = "销售" if no < 9 else "采购"
            unit = "美元" if currency == "USD" else ""
            token = (f"{no}{category}合同博冠仪器{parties[no]}{kind}{unit}"
                     f"{Decimal(amount):,.2f}2012/{month}/{date}履行完毕")
            require(original.count(token) == 1, f"T07-C010 row {no}")
        event = EVENTS[f"T03-E{i}"]
        day = "2012-" + day
        summary = f"{currency} {amount} 已履行"
        require(event["来源键及原件位置"].endswith(f" #{no}") and
                event["事件日期"] == day and event["型号"] == kind and
                event["可写结论"] == summary, no)
        cells = SENTENCES[f"B2-P123-L{line:03d}"].split("｜")
        require(cells[0] == day and cells[-1] == summary and len(cells) == 4, line)
        prose = SENTENCES["B2-P032-L005" if line < 9 else "B2-P032-L006"]
        display = f"{Decimal(amount):,.2f}".removesuffix(".00")
        if line in (4, 5):
            display = f"{Decimal(amount) / 10000:.4f}万"
        require(display in prose, display)
    print("Seven separate contracts, amounts and units agree across three tables.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check the full original rows with PyMuPDF")
    parser.add_argument("--interfaces", type=Path, help="verify 12 local records named by source key")
    args = parser.parse_args()
    provenance()
    orders(args.pdf)
    interfaces(args.interfaces)
    if args.pdf:
        print("Matched all seven entries in T07-C010 including the split sale.")
    print("PASS 13 Meade references, 12 interface and filing records, purchasing example, seven Bosma contracts.")
