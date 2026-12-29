"""Check FACT-02 ES 127 ED provenance. No downloads or writes."""
import argparse
from hashlib import sha256
from pathlib import Path
from unicodedata import normalize

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, tables, text_lines

STEM = OUT.with_name("FACT-02-stark-es127-review")
FIELDS = "定位ID 原文主张 核对事项 来源键 日期或时段 原件位置 原始证据 反证 可信程度及理由 修改建议 核读链接".split()
HOT = "https://www.hotechusa.com/v/vspfiles/assets/images/es127review-craig%20stark.pdf"
FORUM = "https://www.cloudynights.com/forums/topic/336626-made-in-china-127mm-ed-apos/"
ES = "https://web.archive.org/web/20100919163605/http://explorescientific.com/telescopes/ES127Review_v1.pdf"
MIRROR = "https://web.archive.org/web/20160207190050/http://www.hotechusa.com:80/v/vspfiles/assets/images/es127review-craig%20stark.pdf"
BOOK = {
    "B2-P152-L005": ("T03/T03-04", 1024, 660, HOT),
    "B2-P152-L009": ("T03/T03-08", 1028, 664, FORUM),
}
LOCAL = "513f387ac6d9309a1499b006a698b8be0c12c8b78167f9231424174a8703db7b"
EARLY = "8fe79ddd7360223c3a2cdad45dfc6d06dd287a34b5664037d67692690950a5b9"
EVENT = "B2-P125-L024"
PICKUP = "B2-P065-L002"
SPECS = "B2-P065-L003"
CLAIMS = {
    "正文署年": (PICKUP, "署年未见", HOT),
    "领取时点": (PICKUP, "领取日未知", ES + "#page=1"),
    "亲见工序": (PICKUP, "到场时", ES + "#page=1"),
    "逐台概述": (PICKUP, "到货后，送仓前", ES + "#page=1"),
    "现场地点": (PICKUP, "未见领取日", HOT),
    "辨认评测": (SPECS, "两版共见", HOT + "#page=2"),
    "配件辨认": (SPECS, "两版共见", HOT + "#page=3"),
    "可读时间": (EVENT, "2010-09-19T16:36:05Z", ES),
    "转述时间": (EVENT, "2011-08-04T20:28:07Z", FORUM + "#findComment-4322117"),
    "仓内版本": ("B2-P152-L005", "2016-02-07T19:00:50Z", MIRROR),
}


def verify(rows, notes):
    data = {r["核对事项"]: r for r in rows}
    require(len(rows) == len(CLAIMS) and data.keys() == CLAIMS.keys(), "claims")
    source = {r["定位ID"]: r for r in read(S00)}
    for name, (loc, date, link) in CLAIMS.items():
        r = data[name]
        require(list(r) == FIELDS and all(v and v.strip() for v in r.values()), (name, "schema"))
        require(r["定位ID"] == loc and r["原文主张"] in source[loc]["原文合行"], (name, loc))
        key = "T03/T03-08" if loc == EVENT else "T03/T03-04"
        require((r["来源键"], r["日期或时段"], r["核读链接"]) == (key, date, link), name)
    bibliography = {r["首定位"]: r for r in read(OUT)}
    original = read(SOURCE)
    for loc, (key, line, _, url) in BOOK.items():
        item, ref = bibliography[loc], original[line - 2]
        require(item["原表行"] == str(line) and item["模块内键"] == ref["模块内键"] == key, loc)
        require(item["网址"] == ref["原址"] == url, key)
    require(bibliography["B2-P152-L005"]["T07文献"] == "T07-C011", "archived review")
    row, = [r for r in read(OUT.with_name("annex.csv")) if r["定位ID"] == EVENT]
    event = read(ROOT / "research/editorial/F-101426e4f440.csv")[int(row["底表数据行"]) - 1]
    require(event["ID"] == row["索引键"] == "T03-E35" and event["型号"] == "ES 127 ED", EVENT)
    require(event["发表日期"] == event["事件日期"] == "未署年", "do not infer publication")
    require(event["来源键及原件位置"] == row["对读键"] == "T03-04 开箱段", EVENT)
    require("｜".join(event[k] for k in ("事件日期", "主体", "工序或事件", "可写结论"))
            == source[EVENT]["原文合行"], EVENT)
    for term in (LOCAL, EARLY, FORUM + "#findComment-4320723", CLAIMS["转述时间"][2],
                 ES, ES.replace("20100919163605/", "20100919163605id_/"),
                 MIRROR.replace("20160207190050/", "20160207190050id_/"), "取镜日未详"):
        require(term in notes, term)
    return source


def draft(source):
    by_page = groups(source)
    with open_book() as book:
        for p in (65, 125, 152):
            page, items = book[p-1], by_page[p]
            lines = text_lines(page, items)
            if p == 125:
                cells = dict(tables(page, items, lines))[EVENT]
                require(len(cells) == 4 and "｜".join(cells) == source[EVENT]["原文合行"], EVENT)
            if p == 152:
                links = page_links(page, items)
                for loc, (_, _, ref, url) in BOOK.items():
                    require((links[loc]["xref"], links[loc]["uri"]) == (ref, url), loc)


def load_pdf(path, size, expected):
    import pymupdf
    require(path.is_file() and path.stat().st_size == size, path)
    content = path.read_bytes()
    require(sha256(content).hexdigest() == expected, path)
    return pymupdf.open(stream=content, filetype="pdf")


def review(doc, stamp):
    info = doc.metadata
    require(len(doc) == 8 and info["author"] == "Craig Stark", "review")
    require(info["creationDate"] == info["modDate"] == f"D:{stamp}Z00'00'", "metadata")
    pages = [normalize("NFKC", " ".join(p.get_text().split())) for p in doc]
    anchors = {1: ("127 ED", "artificial star", "halfway", "Third,", "warehouse"),
               2: ("952 mm", "f/7.5", "FCD1", "Crayford", "10:1"),
               3: ("Focuser", "Crayford", "10:1", "2” drawtube"),
               8: ("950 mm",)}
    for page, terms in anchors.items():
        for term in terms:
            require(term in pages[page-1], (page, term))
    return pages


def images(doc):
    return [(p.number + 1, sha256(doc.extract_image(i[0])["image"]).hexdigest())
            for p in doc for i in p.get_images()]


def pixels(page):
    import pymupdf
    bitmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
    return bitmap.width, bitmap.height, sha256(bitmap.samples).digest()


def compare(local, pages, other):
    older = review(other, "20100103050332")
    same_text, same_render = [], []
    for n, (a, b) in enumerate(zip(local, other, strict=True), 1):
        if a.get_text() == b.get_text():
            same_text.append(n)
        if pixels(a) == pixels(b):
            same_render.append(n)
    require(same_text == same_render == [1, 2, 7], (same_text, same_render))
    pics = images(local)
    require(images(other) == pics and [n for n, _ in pics] == [1, 2, 4, 6, 7], "images")
    for n, phrase in ((4, "distracted"), (5, "ES has their own"), (8, "presumably the ES")):
        require(phrase in pages[n-1] and phrase not in older[n-1], n)
    print("Same text and 144 dpi rendering on pp. 1, 2, 7. Five identical embedded images.")


def check_pdf(source, external):
    draft(source)
    local = ROOT / "originals/research" / f"F-{LOCAL[:12]}.pdf"
    with load_pdf(local, 876912, LOCAL) as doc:
        pages = review(doc, "20100304201537")
        if external is not None:
            with load_pdf(external, 876653, EARLY) as other:
                compare(doc, pages, other)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf", action="store_true", help="verify draft and T07-C011")
    cli.add_argument("--compare", type=Path, metavar="FILE", help="also compare a local ES v1 PDF")
    args = cli.parse_args()
    result = verify(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text("utf-8"))
    pdf = args.pdf or args.compare is not None
    if pdf:
        check_pdf(result, args.compare)
    print(f"PASS {len(CLAIMS)} claims, T03-E35, PDF={pdf}, ES v1={args.compare is not None}. "
          "Review archive headers and forum separately.")
