"""Trace the FRA400/FRA400C names and four distinct URLs in draft two. Offline."""
import argparse
from collections import defaultdict

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require

REPORT = OUT.with_name("NAME-03-fra400.csv")
HEAD = "定位ID 原写法 建议写法或检索名 有效范围 来源键 原厂页 依据位置 例外与处理".split()
BASE = "https://www.sharpstar-optics.com/Products_1/"
OLD, ACCESSORY, C, REDUCER = [BASE + f + ".html" for f in ("34", "52", "FRA400C", "FRA400C_Reducer")]
# Separate citations are adjacent in two sections, but have different model applicability.
REFERENCES = {
    OLD: ("153.5",),
    ACCESSORY: ("146.7", "152.22", "158.14"),
    C: ("146.6", "152.17", "157.1", "158.13"),
    REDUCER: ("152.18", "157.2"),
}
BODY = [
    ("61.5", "FRA400为FRA系列首款", OLD),
    ("66.6", "Askar FRA400", OLD),
    ("100.13", "FRA400C｜400", C),
    ("105.4", "五片空气间隔双ED", C),
    ("105.4", "0.7倍专用减焦镜", REDUCER),
    ("105.4", "机械兼容", "；".join(REFERENCES)),
    ("141.11", "FRA400C｜400", C),
]


def location(short):
    p, n = map(int, short.split("."))
    return f"B2-P{p:03d}-L{n:03d}"


def targets():
    expected = {location(p): url for url, places in REFERENCES.items() for p in places}
    found = [r for r in read(OUT) if r["网址"] in REFERENCES]
    require(len(found) == len(expected) and {r["首定位"]: r["网址"] for r in found} == expected,
            "bibliography links")
    source = read(SOURCE)
    for r in found:
        for n in r["原表行"].split("|"):
            require(source[int(n)-2]["原址"] == expected[r["首定位"]], ("source map", n))
    chapter = read(ROOT / "research/chapters/F-164a91805b05.csv")
    require([(r["键"], r["原键"], r["网址"]) for r in chapter if r["键"] in {"B109", "B114"}]
            == [("B109", "B/N12", REDUCER), ("B114", "B/N11", C)], "chapter keys")
    return found


def check(pdf):
    records = {r["定位ID"]: r for r in read(S00)}
    refs = targets()
    urls = {r["模块内键"]: r["网址"] for r in refs}
    report = read(REPORT)
    require(list(report[0]) == HEAD and len(report) == len(BODY) + len(refs), "report layout")
    for r in report:
        loc = r["定位ID"]
        require(len(r) == len(HEAD) and all(r.values()) and r["原写法"] in records[loc]["原文合行"], loc)
        require(r["原厂页"] == "；".join(urls[k] for k in r["来源键"].split("；")), ("source", loc))
    for r, (key, fragment, url) in zip(report[:len(BODY)], BODY, strict=True):
        require(r["定位ID"] == location(key) and fragment in r["原写法"] and r["原厂页"] == url, key)
    for r, ref in zip(report[len(BODY):], refs, strict=True):
        loc = ref["首定位"]
        require((r["定位ID"], r["来源键"], r["原写法"]) ==
                (loc, ref["模块内键"], records[loc]["原文合行"]), ("citation", loc))
    if pdf:
        from pdf_layers import groups, open_book, page_links, tables, text_lines
        pages, links = groups(records), defaultdict(dict)
        for r in refs:
            key = r["首定位"]
            links[int(key[4:7])][key] = r["网址"]
        with open_book() as book:
            for n in sorted({int(r["定位ID"][4:7]) for r in report}):
                page, items = book[n-1], pages[n]
                tables(page, items, text_lines(page, items))
                if n in links:
                    actual = page_links(page, items)
                    for key, url in links[n].items():
                        require(actual[key]["uri"] == url, ("PDF URI", key))
    print(f"FRA400/FRA400C: 5 passages, 10 citations, 4 manufacturer URLs, PDF={pdf}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="also compare the original draft with PyMuPDF")
    check(parser.parse_args().pdf)
