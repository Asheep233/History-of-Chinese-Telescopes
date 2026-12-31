"""Audit the S00 text and the published citation and table exceptions.

The default verifies the exception ledgers offline without external packages.
--pdf repeats the PDF extraction (PyMuPDF). --emit ... only writes to stdout.
"""
import argparse
from collections import Counter
import csv
import sys
from urllib.parse import urlsplit

from check_annex import shape, GLUED, SHIFTED, INDEX
from check_bibliography import OUT, ROOT, S00, SOURCE, read, require, urls
from check_originals import draft
from pdf_layers import compact, inspect

FOLDER = ROOT / "review/screening"
LINKS = FOLDER / "pdf-links.csv"
COLUMNS = FOLDER / "pdf-columns.csv"
LHEAD = "首定位 PDF对象号 判别 原表行 同题同域候选行 同址候选行 实际题名链接 另址未嵌入 处置".split()
CHEAD = "定位ID 表头定位 索引键 栏界或空位 栏名 一 二 三 四 五 六 七".split()
STATUS = {
    "顺序消歧": "首址相同，保留同址来源的全部键",
    "并列网址": "只嵌首址，另址按所引事实另列",
    "网站首页": "首址相同，论及政策另引具体公告",
}


def citation_rows(links=None):
    sources = dict(enumerate(read(SOURCE), 2))
    bib = read(OUT)
    count = 0
    require(len(bib) == 592 and len({r["网址"] for r in bib}) == 406, "bibliography")
    published = {r["首定位"]: r for r in read(LINKS)} if links is None else {}
    for r in bib:
        k = r["首定位"]
        candidates = r["同题同域候选行"].split("|")
        destinations = {n: urls(sources[int(n)])[0] for n in candidates}
        if links is not None:
            target = links[k]["uri"]
            xref = links[k]["xref"]
            count += 1
            require(target == r["网址"], (k, "target"))
            cont = r["续定位"]
            if cont:
                require((cont in links) == (cont == "B2-P162-L008"), (k, "continuation"))
                if cont in links:
                    require(links[cont]["uri"] == target, cont)
                    count += 1
        if r["判别"] == "单址":
            continue
        if links is None:
            target = published[k]["实际题名链接"]
            xref = int(published[k]["PDF对象号"])
        require(target == r["网址"] and 0 < xref and urlsplit(target).scheme in ("http", "https"), k)
        same = [n for n, url in destinations.items() if url == target]
        require(set(r["原表行"].split("|")) <= set(same), k)
        yield [k, str(xref), r["判别"], r["原表行"], r["同题同域候选行"], "|".join(same),
               target, r["另址"], STATUS[r["判别"]]]
    if links is not None:
        require(count == 593, count)


def column_rows(records, cells=None):
    published = {r["定位ID"]: r for r in read(COLUMNS)} if cells is None else {}
    annex = {r["定位ID"]: r["索引键"] for r in read(INDEX)}
    groups = {}
    missing, kinds = Counter(), Counter()
    total = 0
    for k, r in records.items():
        if r["类型"] != "表行":
            continue
        header = groups.setdefault(r["表块"], k)
        names = records[header]["原文合行"].split("｜")
        size = len(names)
        total += size
        line = r["原文合行"]
        expected = shape(k, line).split("｜")
        if cells is not None:
            row = cells[k]
        elif k in published:
            row = [published[k][s] for s in CHEAD[5:5+size]]
        else:
            row = expected
        require(len(row) == size, k)
        # The area and event share a cell. The PDF's literal bar is data, not a separator.
        prepared = [v.replace("｜", " · ") for v in row if v]
        require(list(map(compact, prepared)) == list(map(compact, expected)), ("cell content", k))
        blank = tuple(i + 1 for i, value in enumerate(row) if not value)
        if blank:
            slots = {"B2-P131-L009": (6,), "B2-P133-L023": (3, 5, 6)}
            require(blank == slots.get(k, {3: (3, 5, 6, 7), 5: (5, 6)}.get(len(expected))), k)
            missing[blank] += 1
            kind = "原图空栏"
            fields = "、".join(names[j - 1] for j in blank)
            require(k not in annex and 131 <= int(r["PDF页"]) <= 134, k)
        elif k == SHIFTED:
            kind, fields = "还原跨行型号", "国内线索、海外版本"
        elif k in GLUED:
            kind, fields = "分开相邻两栏", "主体、事项"
        elif len(line.split("｜")) != size:
            require(k in annex and "｜" in row[2], k)
            kind, fields = "保留栏内分隔符", "事项"
        else:
            continue
        kinds[kind] += 1
        yield [k, header, annex.get(k, ""), kind, fields, *row, *([""] * (7 - size))]
    require(len(groups) == 43 and total == 2705, "table dimensions")
    require(kinds == {"还原跨行型号": 1, "分开相邻两栏": 3, "保留栏内分隔符": 45, "原图空栏": 39}, kinds)
    require(missing == {(6,): 1, (5, 6): 17, (3, 5, 6): 1, (3, 5, 6, 7): 20}, missing)


def verify(path, expected):
    with path.open(encoding="utf-8-sig", newline="") as f:
        require(list(csv.reader(f)) == expected, path.name)


def run(full, emit):
    records = {r["定位ID"]: r for r in read(S00)}
    if full or emit:
        links, columns = inspect(records)
        require(Counter(records[k]["类型"] for k in links) ==
                {"封面目录": 62, "文献条目": 593, "图源": 102}, "annotation groups")
        require(len(columns) == 535, "table coverage")
    else:
        draft()
        links, columns = None, None
    results = {"links": (LINKS, [LHEAD, *citation_rows(links)]),
               "columns": (COLUMNS, [CHEAD, *column_rows(records, columns)])}
    citations = results["links"][1][1:]
    require(len({x[1] for x in citations}) == 18 and
            Counter(x[2] for x in citations) == {"顺序消歧": 14, "并列网址": 3, "网站首页": 1}, "refs")
    if emit:
        csv.writer(sys.stdout, lineterminator="\n").writerows(results[emit][1])
        return
    for path, expected in results.values():
        verify(path, expected)
    if full:
        print("PASS 166 pages, 2318 locations, 5938 runs, 229 bookmarks, 62 jumps,",
              "592 citations, 535 table rows and 2705 cells.")
    print("PASS PDF-01/02 archive hash, 18 bibliography checks, 49 column boundaries, 39 sparse rows.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="repeat PyMuPDF extraction")
    parser.add_argument("--emit", choices=("links", "columns"), help="extract and emit a CSV")
    options = parser.parse_args()
    run(options.pdf, options.emit)
