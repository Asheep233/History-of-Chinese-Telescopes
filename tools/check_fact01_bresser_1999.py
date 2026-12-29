"""Cross-check FACT-01 Bresser citations, timeline and archived text without network access."""
import argparse
from hashlib import sha256

from check_annex import DATA, EVENTS, INDEX, chronological, compact
from check_bibliography import OUT, ROOT, S00, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = ROOT / "review/screening/FACT-01-bresser-1999"
HEADER = "原文定位 原文片段 核对事项 核读键 核读链接 原件日期与位置 支持范围 反证与限制 可信程度及理由 建议写法 联动定位 沿用记录".split()
BIB = {
    "143.9": "E/32|原/32", "143.10": "E/33|原/33", "143.11": "E/34|原/34",
    "147.1": "T05-S022", "147.3": "T05-S024",
    "151.16": "T03/C-N13", "151.17": "T03/C-N14",
    "151.24": "T03/33", "151.25": "T03/34", "152.2": "T03/T03-01",
}
TIMELINE = {"120.12": "T05-E027", "120.13": "T03-E01", "120.21": "T03-E02", "121.6": "T05-E042"}
ARCHIVES = {
    "5011bf092c3a": {5308: "Josef Bresser", 5651: "1999", 5658: "Rolf Bresser", 6036: "2009"},
    "e05e39a47a46": {438: "广州生产基地", 444: "昆明晶华", 450: "1997年2月5日"},
    "3d42d2b76ecf": {46: "1999 until 2009", 47: "distributor"},
    "2e7b50e4586f": {274: "2009", 279: "Meade Europe", 281: "Bresser", 284: "one year"},
}
TRANSCRIPT = "0000892569-99-002449 EX-10 转录"


def loc(short):
    return "B2-P%03d-L%03d" % tuple(map(int, short.split(".")))


def archives(notes):
    for key, anchors in ARCHIVES.items():
        f = ROOT / f"originals/research/F-{key}.txt"
        raw = f.read_bytes()
        require(sha256(raw).hexdigest()[:12] == key and f.name in notes, key)
        lines = raw.decode("utf-8-sig").splitlines()
        for n, part in anchors.items():
            require(part in lines[n-1], (key, n))


def timeline(notes):
    ledger = {a: EVENTS[int(i)-1] for a, k, i, *_ in chronological() if k in TIMELINE.values()}
    index = {r["定位ID"]: r for r in read(INDEX)}
    require(list(ledger) == list(map(loc, TIMELINE)), "original timeline order")
    proposed = [s[1:-1].split("|") for s in notes.splitlines() if s.startswith(("|120.", "|121."))]
    require([cells[0] for cells in proposed] == list(TIMELINE), "proposed timeline order")
    for short, date, entity, event, scope in proposed:
        a = loc(short)
        row = ledger[a]
        require(index[a]["索引键"] == row["ID"] == TIMELINE[short], a)
        require(index[a]["对读键"] == row["来源键及原件位置"], (a, "original evidence"))
        require(date.startswith(row["事件日期"]) and all([entity, event, scope]), a)
        if short in ("120.12", "121.6"):
            require(scope.endswith("（资料等级B）") and row["可写结论"].endswith("（原评级B）"), a)
        if short == "120.13":
            require(date == "1997-02-05" and entity == "晶华有限", a)
        if short == "120.21":
            require(date == "1999-09-01" and "两家" in event and "买方年报" in scope, a)
    return set(ledger)


def verify(rows, notes):
    source = {r["定位ID"]: r for r in read(S00)}
    bib = {r["模块内键"]: r for r in read(OUT)}
    targets = {}
    for short, key in BIB.items():
        require(bib[key]["首定位"] == loc(short), key)
        targets[loc(short)] = bib[key]["网址"]
    urls = {k: bib[k]["网址"] for k in BIB.values()}
    for short, alias in zip(("143.9", "143.10", "143.11"), ("T03/C-N13", "T03/33", "T03/34")):
        require(targets[loc(short)] == urls[alias], short)
    ledger = read(ROOT / "research/cases/M01-395.csv")
    urls["MW10"] = next(r["链接"] for r in ledger if r["证据键"] == "MW10")
    urls[TRANSCRIPT] = "https://www.lawinsider.com/contracts/j6R8GhC29xj"
    figure, = [r for r in read(ROOT / "review/figures/rights.csv") if r["figure"] == "21"]
    require(figure["caption_loc"] == loc("31.6") and figure["credit_loc"] == loc("163.11"), 21)
    require(figure["source"].split("；") == [urls["T03/33"], urls["T03/C-N13"]], "image sources")
    existing = {r["候选号"]: r["关联定位"].split("|") for r in read(STEM.parent / "candidate-checks.csv")}
    existing.update({figure["image_id"]: [figure["caption_loc"]]})
    archives(notes)
    events = timeline(notes)
    require(len(rows) == len({r["核对事项"] for r in rows}) == 15, "missing or duplicated claim")
    coverage, used = set(), set()
    for r in rows:
        a = r["原文定位"]
        require(list(r) == HEADER and all(v and v.strip() for v in r.values()), (a, "fields"))
        require(r["原文片段"] in source[a]["原文合行"], (a, "quotation"))
        anchors = {a, *r["联动定位"].split("|")}
        coverage.update(anchors)
        keys = r["核读键"].split("|")
        require([urls[k] for k in keys] == r["核读链接"].split("|"), (a, "links"))
        used.update(keys)
        prior = r["沿用记录"]
        if prior in ("#38", "#45"):
            require(a == loc("31.5") and f"/pull/{prior[1:]})" in notes and "T03/T03-01" in keys, prior)
        else:
            require(anchors.intersection(existing[prior]), (a, prior))
        if TRANSCRIPT in keys:
            require("T05-S022" in keys and "转录" in r["原件日期与位置"], "transcript as original")
    main_claims = {r["核对事项"]: r for r in rows}
    for claim, key, fact in [
        ("有限公司成立日", "T05-S024", "1997-02-05"),
        ("股份公司成立日", "T05-S024", "2014-09-18"),
        ("买方报告的收购日", "T05-S022", "1999-09-01"),
        ("出售者的署名", "T03/C-N13", "Rudolph Bresser"),
        ("从属关系的起讫", "T03/T03-01", "2009-01-27"),
    ]:
        row = main_claims[claim]
        require(key in row["核读键"].split("|") and fact in row["支持范围"], claim)
    body = set(map(loc, "26.5 31.5 31.6 66.11 67.1 163.11".split()))
    require(coverage == body | events and coverage <= source.keys(), "scope")
    require({urls[k] for k in used} == set(urls.values()), "source coverage")
    require(all(f"({url})" in notes for url in set(urls.values())), "source links in notes")
    return source, events, body, targets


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
    result = verify(rows, STEM.with_suffix(".md").read_text(encoding="utf-8"))
    if args.pdf:
        check_pdf(*result)
    print(f"PASS {len(rows)} claims, {len(result[1])} timeline entries, {len(result[2])} other "
          f"locators, {len(result[3])} printed links, {len(ARCHIVES)} archived texts, PDF={args.pdf}")


if __name__ == "__main__":
    main()
