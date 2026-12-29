"""Check the NAME-02 Sky-Watcher crosswalk offline. No ownership inference."""
import argparse
from html import unescape
import re

from check_annex import DATA, EVENTS, INDEX, compact, table
from check_bibliography import OUT, ROOT, S00, read, require

SHEET = INDEX.with_name("NAME-02-sky-watcher.csv")
ARCHIVE = ROOT / "originals/research/F-0485881b3f16.txt"
PROSE = {
    "B2-P028-L006": "Pacific Telescope Corp.申请注册SKY-WATCHER",
    "B2-P028-L007": "信达把Sky-Watcher的推出时间记在1999年",
    "B2-P029-L002": "使用声明在2001年2月12日提交",
    "B2-P061-L007": "1999年推出Sky-Watcher",
    "B2-P061-L009": "1999年出现的商标",
}
ENTERPRISE = "B2-P126-L005"
NUMBERS = (9, 10, 11, 12, 15, 16, 17, 31, 32)
APPLICANT = "Pacific Telescope Corp."
MIDDLE = "Ever Rich Cooperate Limited"
LAST = "Nantong Surglance Enterprise Management Co., Ltd."


def check_record(rows, raw):
    # One-based physical lines of H09-02, not lines in a browser rendering.
    def value(n):
        return unescape(re.sub("<[^>]+>", "", raw[n-1])).strip()

    def match(n, text):
        require(value(n) == text, ("H09-02", n, text))

    for n, field in [(501, "SKY-WATCHER — 0890834"), (649, "0890834"), (655, "TMA541803"),
                     (672, "Word"), (722, "Filed"), (724, rows[9]["时间"]), (739, "Registered"),
                     (741, rows[16]["时间"]), (755, "Current owner"), (758, LAST),
                     (799, "Registered Owner"), (802, APPLICANT.upper()),
                     (812, "Applicant"), (815, APPLICANT.upper()), (825, "Old Owner"),
                     (828, MIDDLE), (1009, "Declaration of Use filed February 12, 2001"),
                     (1064, "Owner Address Change / Changement d'adresse du propriétaire"),
                     (1211, "Advertised"), (1212, rows[12]["时间"]), (1214, "Vol.47 Issue 2376"),
                     (1229, "Registered"), (1230, rows[16]["时间"]),
                     (1253, "Amendment to Registration"), (1254, "2021-05-26"),
                     (1259, "Amendment to Registration"), (1260, "2021-07-22"),
                     (1265, "Agent Changed"), (1266, "2025-06-30")]:
        match(n, field)
    require("correct the owner's address" in value(1101), "address correction")
    require(rows[15]["时间"] == "2001-02-12" and "提交日" in rows[15]["建议范围"], "declaration")
    require(sum("CHANGE IN TITLE /" in line for line in raw) == 2, "transfer count")
    for j, start, action, before, after, src, dst in [
        (31, 1028, 1247, APPLICANT, MIDDLE, "FROM", "TO"),
        (32, 1111, 1271, MIDDLE, LAST, "FROM/DE", "TO/A"),
    ]:
        row = rows[j]
        match(start + 6, "TYPE OF CHANGE / GENRE DE CHANGEMENT: Assignment / Cession")
        posted = value(action + 1)
        match(action, "Change of Title Registered")
        match(start + 11, "DATE REGISTERED / DATE DE L'ENREGISTREMENT: " + posted)
        match(start + 16, "DATE OF CHANGE / DATE DE CHANGEMENT: " + row["时间"])
        original = before.upper() if j == 31 else before
        match(start + 21, "COMMENTS / COMMENTAIRES: " + src + ": " + original)
        match(start + 26, dst + ": " + after)
        require(row["建议主体"] == before and row["建议事项"] == "转至 " + after and
                row["建议范围"] == f"加拿大 TMA541803，{posted} 登载", j)


def check_pdf(book_rows, cells, refs):
    from pdf_layers import groups, open_book, page_links, tables, text_lines
    pages = groups(book_rows)
    wanted = set(PROSE) | set(cells) | set(refs)
    with open_book() as book:
        for n in sorted({int(k[4:7]) for k in wanted}):
            page, items = book[n-1], pages[n]
            lines = text_lines(page, items)
            grid = dict(tables(page, items, lines))
            links = page_links(page, items)
            for loc in wanted.intersection(lines):
                if loc in cells:
                    require(list(map(compact, grid[loc])) == list(map(compact, cells[loc])), loc)
                if loc in refs:
                    require(links[loc]["uri"] == refs[loc], loc)
            wanted.difference_update(lines)
    require(not wanted, wanted)


def check(rows, pdf=False):
    require([r["索引键"] for r in rows] == [f"T01-{n:02d}" for n in NUMBERS], "event order")
    mapping = dict(zip(NUMBERS, rows, strict=True))
    annex = {r["索引键"]: r for r in read(INDEX)}
    events = {r["ID"]: r for r in EVENTS}
    local = {r["ID"]: r for r in table("industry/992933a2b4dc")}
    sources = {"T01/" + r["键"]: r["原址"] for r in table("industry/2ec638fefcb0")}
    bib = {r["模块内键"]: r for r in read(OUT)}
    book_rows = {r["定位ID"]: r for r in read(S00)}
    for loc, fragment in PROSE.items():
        require(fragment in book_rows[loc]["原文合行"], loc)
    cells = {ENTERPRISE: ["苏州信达", "Sky-Watcher", "品牌进入市场与营业登记分列"]}
    require(annex["EN02"]["定位ID"] == ENTERPRISE and DATA[ENTERPRISE] == "｜".join(cells[ENTERPRISE]), "EN02")
    refs = {}
    # Each source plays a distinct role even if more than one reaches EN02.
    targets = {9: (0, 4, 5), 10: (0,), 11: (1, 3, 4, 5), 12: (2,), 15: (2,),
               16: (2, 5), 17: (2,), 31: (5,), 32: (5,)}
    locations = [*PROSE, ENTERPRISE]
    for n, row in mapping.items():
        key, loc = row["索引键"], row["定位ID"]
        item = events[key]
        require(item == local[key] and loc == annex[key]["定位ID"] and loc not in cells, key)
        cells[loc] = [item[k] for k in ("事件日期", "主体", "工序或事件", "可写结论")]
        require([row[k] for k in ("时间", "原主体", "原事项", "原范围")] == cells[loc], loc)
        require(compact("｜".join(cells[loc])) == compact(DATA[loc]), loc)
        keys = ["T01/" + k for k in item["来源键及原件位置"].split()]
        require(keys == row["来源键"].split("|"), key)
        require([bib[k]["首定位"] for k in keys] == row["书目定位"].split("|"), key)
        for k in keys:
            require(bib[k]["网址"] == sources[k], k)
            refs[bib[k]["首定位"]] = sources[k]
        require(None not in row and all(v and v.strip() for v in row.values()), key)
        require(row["联动定位"].split("|") == [locations[i] for i in targets[n]], key)
        if n in (9, 10, 16, 17):
            require(row["建议主体"] == APPLICANT and "SKY-WATCHER" in row["建议事项"], key)
            require(item["可写结论"] in row["建议范围"], key)
        if n in (9, 16):
            require("加拿大" in row["建议范围"], key)
        if n in (10, 17):
            require("美国" in row["建议范围"] and "转录" in row["建议范围"], key)
        if n == 12:
            require(row["建议事项"] == "SKY-WATCHER 公告" and row["建议范围"] == "第47卷第2376期", key)
        if n == 15:
            require(row["建议事项"] == "加拿大使用声明" and "0890834" in row["建议范围"], key)
        if n == 11:
            require(row["时间"] == "1999" and row["建议主体"] == "Synta"
                    and row["建议事项"] == "推出 Sky-Watcher", key)
    require(len(refs) == 4, "references")
    check_record(mapping, ARCHIVE.read_text(encoding="utf-8-sig").splitlines())
    if pdf:
        check_pdf(book_rows, cells, refs)
    print("NAME-02: 9 events, 5 prose locations, EN02, 4 references, 2 assignments OK"
          + (" (PDF checked)" if pdf else ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also check original PDF using PyMuPDF")
    check(read(SHEET), parser.parse_args().pdf)
