"""Check saved SRC-01 results and the draft's actual link annotations, offline."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256

from check_bibliography import OUT, ROOT, S00, address, read, require

AUDIT = OUT.with_name("SRC-01-T07.csv")
INDEX = ROOT / "research/images/F-27bb419bbcd6.csv"
HEADER = ("文献号 引用页段 模块内键 书目注释xref 同址署名定位 原址 开始UTC 结束UTC HTTP "
          "跳转次数 返回类型 在线PDF字节 在线SHA256 状态 内容对读 存档定位 存档页数 存档SHA256 缺失影响与修复建议").split()
LIMITED = {"T07-C011", "T07-C014", "T07-C015", "T07-C018", "T07-C024", "T07-C030"}


def check(rows):
    registry = {r["原址"]: r for r in read(INDEX)}
    files = {r["sha256"]: ROOT / r["repo_path"] for r in read(ROOT / "inventory/originals.csv")}
    groups = defaultdict(list)
    for ref in read(OUT):
        url = address(ref["网址"])
        if url in registry:
            groups[url].append(ref)
    require(len(rows) == len(groups) == 28 and list(rows[0]) == HEADER, "SRC-01 table")
    require([r["文献号"] for r in rows] == sorted(registry[url]["文献号"] for url in groups),
            "T07 keys and order")
    totals = Counter()
    lines, annotations = set(), set()
    for r in rows:
        key, uri = r["文献号"], r["原址"]
        require(set(r) == set(HEADER) and all(r[k] and r[k].strip() for k in HEADER
                if k not in ("在线PDF字节", "在线SHA256")), key + " columns")
        url = address(uri)
        require(url in groups and registry[url]["文献号"] == key, key + " URL")
        group, book = groups[url], registry[url]
        require(all(q["网址"] == uri for q in group), key + " preserve query and fragment")
        require(r["引用页段"] == "|".join(q["首定位"] for q in group) and
                r["模块内键"] == " / ".join(q["模块内键"] for q in group), key + " bibliography")
        refs = r["书目注释xref"].split("|")
        require(len(refs) == len(group) and all(s.isdecimal() for s in refs), key + " xrefs")
        annotations.update(refs)
        credits = [] if r["同址署名定位"] == "—" else r["同址署名定位"].split("|")
        lines.update(credits)
        digest = book["SHA256"]
        path = ROOT / r["存档定位"]
        require(r["存档SHA256"] == digest and path == files[digest] and
                r["存档页数"] == book["PDF页数"], key + " local mapping")
        if "#page=" in uri:
            require(1 <= int(uri.split("#page=")[1]) <= int(book["PDF页数"]), key + " page")
        data = path.read_bytes()
        require(sha256(data).hexdigest() == digest and data.startswith(b"%PDF-"), key + " PDF")
        a, b = [datetime.strptime(r[x], "%Y-%m-%dT%H:%M:%SZ") for x in ("开始UTC", "结束UTC")]
        require(a.date() == b.date() == datetime(2026, 12, 27).date() and a <= b and
                r["跳转次数"] == "0", key + " observation")
        if key in LIMITED:
            expected = "受限，旧索引" if key == "T07-C024" else "受限，另见正文"
            require((r["HTTP"], r["返回类型"], r["在线PDF字节"], r["在线SHA256"], r["状态"]) ==
                    ("403", "text/html", "", "", expected), key + " no PDF from denied request")
        else:
            require((r["HTTP"], r["返回类型"], r["在线PDF字节"], r["在线SHA256"], r["状态"]) ==
                    ("200", "application/pdf", str(len(data)), digest, "直取同版"), key + " direct")
        totals[r["状态"]] += len(group)
        totals["署名"] += len(credits)
    require(totals == {"直取同版": 35, "受限，另见正文": 9, "受限，旧索引": 2, "署名": 12} and
            len(annotations) == 46 and len(lines) == 12, "distinct annotations and credit lines")


def check_pdf(rows):
    import pymupdf
    source = {s["定位ID"]: s for s in read(S00)}
    targets = {address(r["原址"]) for r in rows}
    with pymupdf.open(ROOT / "originals/draft-2.pdf") as draft:
        links = {p.number + 1: p.get_links() for p in draft}
    remaining = {x["xref"] for page in links.values() for x in page
                 if address(x.get("uri") or "") in targets}
    require(len(remaining) == 58, "all target URIs in draft")
    for r in rows:
        expected = list(zip(r["引用页段"].split("|"), r["书目注释xref"].split("|")))
        if r["同址署名定位"] != "—":
            expected.extend((k, None) for k in r["同址署名定位"].split("|"))
        for k, ref in expected:
            s = source[k]
            if ref is None:
                require(s["原文合行"].startswith("图 ") and int(s["PDF页"]) >= 162, k + " credit")
            left, top, right, bottom = map(float, s["左上右下pt"].split())
            mid = (top + bottom) / 2
            found = [x for x in links[int(s["PDF页"])] if x["from"].y0 <= mid <= x["from"].y1
                     and x["from"].x0 < right and x["from"].x1 > left and x.get("uri") == r["原址"]]
            require(len(found) == 1 and found[0]["xref"] in remaining and
                    (ref is None or str(found[0]["xref"]) == ref), k + " URI/position")
            remaining.remove(found[0]["xref"])
        with pymupdf.open(ROOT / r["存档定位"]) as doc:
            require(len(doc) == int(r["存档页数"]), r["文献号"] + " size")
            if "#page=" in r["原址"]:
                page = int(r["原址"].split("#page=")[1])
                pixels = doc[page - 1].get_pixmap(colorspace=pymupdf.csGRAY, alpha=False)
                require(min(pixels.samples) < 200, r["文献号"] + " empty target")
    require(not remaining, "unmatched target links")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also match PDF link positions using PyMuPDF")
    args = parser.parse_args()
    rows = read(AUDIT)
    check(rows)
    print("PASS 28 archives, 22 recorded matches and 6 restricted requests. No live network test.")
    if args.pdf:
        check_pdf(rows)
        print("PASS 46 bibliography links, 12 shared credits and 5 nonblank page targets.")
