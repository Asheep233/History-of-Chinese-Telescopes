"""Check the nine FACT-03 Meade entries, source addresses and draft cross-references.

Read-only. No live lookups. --pdf verifies the original layout with PyMuPDF.
"""
import argparse
import re

from check_annex import DATA, EVENTS, INDEX, chronological, compact
from check_bibliography import OUT, ROOT, S00, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = ROOT / "review/screening/FACT-03-meade-production"
HEADER = ("定位ID 索引键 年表原文 底表产品 底表来源 原书目定位 核对事项 核读键 核读链接 "
          "原件日期与位置 支持范围 反证与限制 可信程度及理由 建议写法 正文联动 沿用记录").split()
# Event number -> sources for individual claims, in reading order.
SOURCES = {
    9: "019 013", 17: "019", 20: "019 020",
    26: "052|MW01 052|MW01 052|MW01 052|MW01 052",
    29: "019|052", 32: "020 021 021 021 021 021",
    38: "022|MW10", 45: "022 022 022", 49: "MW10",
}
PRODUCTS = {9: ["200", "300"], 17: ["226", "289", "4450"], 20: ["390", "395", "4500"]}
BODY = "20.10 21.3 21.4 21.5 25.7 25.10 26.7 34.9 34.11 34.12"


def loc(code):
    return "B2-P%03d-L%03d" % tuple(map(int, code.split(".")))


def rows_in_notes(notes):
    return [s[1:-1].split("|") for s in notes.splitlines()
            if re.match(r"^\|\d+\.\d+\|", s) and s.endswith("|")]


def check_notes(notes, events):
    entries = rows_in_notes(notes)
    require([loc(x[0]) for x in entries] == list(events), "proposed rows/order")
    for row in entries:
        require(len(row) == 5 and all(c.strip() for c in row), row)
        code, date, entity, action, scope = row
        event = events[loc(code)]
        num = int(event["ID"][-3:])
        require([date, entity] == [event["事件日期"], event["主体"]], (code, "date or subject"))
        require(scope.endswith("（资料等级A）") and event["可写结论"].endswith("（原评级A）"), code)
        if num in PRODUCTS:
            require(re.findall(r"\d+", action) == PRODUCTS[num], (code, "products"))
        if num in (17, 20):
            require("台湾厂" in action and "折射镜和反射镜" in scope, (code, "product families"))
        if num == 26:
            require("九个月" in action and "低价镜" in action, (code, "cohort"))
            require("望远镜出货台数逾 90%、公司净销售额约 57%，据终稿" in scope, code)
        if num == 29:
            require("226 注为当时称 230" in action and "改名日未定" in scope, code)
        if num == 32:
            require("新约取代旧约" in action and scope.startswith("替代见 §26，采购限制见 §3（"), code)
        if num == 38:
            require("扩建" in action and "2000 财年" in scope, code)
        if num == 45:
            require("整镜、组件和附件" in action and "部分装配" in scope, code)
        if num == 49:
            require("再述" in action and "远东" in action and "未列" in scope, code)
    rates = [s[1:-1].split("|") for s in notes.splitlines()
             if s.startswith("|") and ("低价镜，29 页" in s or "台湾厂制造的望远镜，7–8 页" in s)]
    require([r[1:] for r in rates] == [
        ["低价镜，29 页", "逾 90%", "约 50%"],
        ["低价镜，29 页", "逾 90%", "约 57%"],
        ["台湾厂制造的望远镜，7–8 页", "90%", "53%"],
    ], "versions or populations interchanged")
    require("000758.txt)" in rates[0][0] and "000977.txt)" in rates[1][0], "ratio sources")


def verify(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    index = {r["索引键"]: r for r in read(INDEX)}
    bib = {r["模块内键"]: r for r in read(OUT)}
    ledger = {r["证据键"]: r for r in read(ROOT / "research/cases/M01-395.csv")}
    existing = {r["候选号"]: r["关联定位"] for r in read(STEM.parent / "candidate-checks.csv")}
    for name in ("candidate-history.csv", "history-updates.csv"):
        existing.update({r["提案号"]: r["定位ID"] for r in read(STEM.parent / name)})
    keys = [f"T05-E{n:03d}" for n in SOURCES]
    events = {a: EVENTS[int(i)-1] for a, k, i, *_ in chronological() if k in keys}
    require([v["ID"] for v in events.values()] == keys, "event ledger")
    check_notes(notes, events)
    refs = [(f"T05-E{n:03d}", "|".join(t if t.startswith("MW") else "T05-S" + t
                                       for t in pair.split("|")))
            for n, pairs in SOURCES.items() for pair in pairs.split()]
    require([(r["索引键"], r["核读键"]) for r in rows] == refs, "claim order or evidence")
    require(len({r["核对事项"] for r in rows}) == len(rows), "duplicate claim")
    targets, body, readings = {}, set(), set()
    for r in rows:
        a, key = r["定位ID"], r["索引键"]
        require(list(r) == HEADER and all(v and v.strip() for v in r.values()), (a, "fields"))
        require(a in events and index[key]["定位ID"] == a and events[a]["ID"] == key, key)
        ev = events[a]
        require(r["年表原文"] == DATA[a] and r["底表产品"] == ev["型号"], (a, "printed row or model"))
        original = ev["来源键及原件位置"]
        require(r["底表来源"] == original == index[key]["对读键"], (a, "ledger source"))
        items = [bib[k] for k in original.split() if k.startswith("T05-S")]
        require([b["首定位"] for b in items] == r["原书目定位"].split("|"), (a, "printed reference"))
        targets.update((b["首定位"], b["网址"]) for b in items)
        urls = [ledger[k]["链接"] if k in ledger else bib[k]["网址"] for k in r["核读键"].split("|")]
        require(r["核读链接"].split("|") == urls, (a, "evidence URLs"))
        if key == "T05-E026":
            evidence = r["支持范围"]
            if "净销售额中的比例" in r["核对事项"]:
                require("第三号修订约 50%，终稿约 57%" in evidence, "sales versions")
            if "台湾厂份额" in r["核对事项"]:
                require("净销售额 53%、望远镜出货台数 90%" in evidence, "factory shares")
        readings.update(urls)
        linked = set(r["正文联动"].split("|"))
        prior = r["沿用记录"]
        if prior in ledger:
            require(ledger[prior]["链接"] in urls, (a, prior))
        elif prior == "CON-008":
            require(key == "T05-E020" and existing[prior] == loc("120.6"), (a, prior))
        else:
            require(prior in existing and existing[prior] in linked, (a, prior))
        body.update(linked)
    require(body == set(map(loc, BODY.split())) and body <= source.keys(), "body coverage")
    require(all(f"({url})" in notes for url in readings | set(targets.values())), "notes URLs")
    # The original FY03 scan is a citation target, never the basis for the HTML reading.
    require(targets[loc("147.2")].endswith("#page=18") and targets[loc("147.2")] not in readings,
            "unverified scan credited")
    return source, set(events), body, targets, readings


def check_pdf(source, events, body, targets):
    sections = groups(source)
    with open_book() as book:
        for p in sorted({int(a[4:7]) for a in events | body | targets.keys()}):
            page, items = book[p-1], sections[p]
            lines = text_lines(page, items)
            if events & lines.keys():
                cells = dict(tables(page, items, lines))
                for a in events & lines.keys():
                    require(len(cells[a]) == 4 and compact("｜".join(cells[a])) == compact(DATA[a]),
                            (a, "four printed cells"))
            if targets.keys() & lines.keys():
                links = page_links(page, items)
                for a in targets.keys() & lines.keys():
                    require(links[a]["uri"] == targets[a], (a, "printed link"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    rows = read(STEM.with_suffix(".csv"))
    result = verify(rows, STEM.with_suffix(".md").read_text(encoding="utf-8-sig"))
    source, events, body, targets, readings = result
    if args.pdf:
        check_pdf(source, events, body, targets)
    print(f"PASS {len(rows)} claims, {len(events)} timeline entries, {len(body)} passages, "
          f"{len(targets)} cited and {len(readings)} consulted URLs, PDF={args.pdf}")


if __name__ == "__main__":
    main()
