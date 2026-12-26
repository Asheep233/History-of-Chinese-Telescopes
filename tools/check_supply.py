"""Check the M01 contract references, worked example and seven Bosma orders."""
import argparse
from hashlib import sha256
from decimal import Decimal
from fractions import Fraction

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
    args = parser.parse_args()
    provenance()
    orders(args.pdf)
    if args.pdf:
        print("Matched all seven entries in T07-C010 including the split sale.")
    print("PASS 13 references, Meade purchasing example, seven Bosma contracts.")
