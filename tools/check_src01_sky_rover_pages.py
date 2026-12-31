"""Cross-check Sky Rover references and originals. No network or page replay."""
import argparse
from hashlib import sha256
import re
from urllib.parse import unquote_to_bytes, urlsplit

from check_bibliography import OUT, ROOT, S00, SOURCE, read, require
from pdf_layers import groups, open_book, page_links, text_lines

STEM = OUT.with_name("SRC-01-sky-rover-pages")
HEADER = ("首定位 模块内键 原表行 旧全书号 书目题名 网址 同址另见 对读定位 检查日UTC 起始UTC 原址结果 "
          "索引题名或辨识词 页示日期 另核旧址 旧址起始UTC 旧址结果 旧址字节 旧址SHA256 可对读内容 缺失影响与建议").split()
SELECT = re.compile(r"https://www\.sky-rover\.(?:com|cn)/(?:shownew1?|showimg|projectlist)\.asp\?")
EXCLUDED = {"B2-P149-L026", "B2-P150-L008"}  # #51
# The same hqId on different hosts is not a unique key.
RELATED = {
    "com821": "65.6 125.11", "cn758": "61.4 65.5 124.17", "cnlist": "61.4",
    "com793": "31.3 111.10 112.1 112.10 114.11 124.16", "com803": "65.6 124.18",
    "com807": "65.6 124.18", "com777": "", "cn777": "", "com787": "107.5 117.4 140.5",
    "com783": "112.4 112.5 117.4", "com781": "112.4 112.5 117.4", "com782": "112.4 112.5",
}
ORIGINS = [
    ("9975883fea32", "research", "原址", "模块内键", {278: "C/C-N44", 964: "T02/C/C-N44"}),
    ("c5e2efb84542", "research", "原始URL", "编号", {43: "C-N44"}),
    ("79ac4efbab8b", "research", "原件或存档入口", "键", {9: "C/C-N44"}),
    ("508f301739e5", "research", "原始URL", "编号", {45: "C-N44"}),
    ("1ad82b19b64f", "handover", "网址或档案", "原键", {40: "C/C-N44"}),
    ("0726bd9a1944", "handover", "原始URL", "编号", {45: "C-N44"}),
]


def check_url(url):
    query = urlsplit(url).query
    parts = [v.split("=", 1) for v in query.split("&")]
    require([k for k, _ in parts] == ["LarCode", "MidCode"], query)
    for (key, part), length in zip(parts, [27, 20]):
        decoded = unquote_to_bytes(part)
        require(len(decoded) == length and part.count("%EF%BF%BD") == 6
                and decoded.decode("utf-8").count("\ufffd") == 6, key)
    catalog = {r["file_id"]: r for r in read(ROOT / "research/catalog.csv")}
    for suffix, folder, field, key, expected in ORIGINS:
        name = "F-" + suffix
        meta = catalog[name]
        original = ROOT / "originals" / folder / (name + ".csv")
        require(sha256(original.read_bytes()).hexdigest() == meta["sha256_original"], name)
        for path in (original, ROOT / meta["public_path"]):
            found = {i: r[key] for i, r in enumerate(read(path), 2) if r[field] == url}
            require(found == expected, (name, path.name, found))


def verify(rows, notes):
    refs = [r for r in read(OUT) if SELECT.match(r["网址"]) and r["首定位"] not in EXCLUDED]
    require(len(refs) == len(rows) == 18 and list(rows[0]) == HEADER, "scope or columns")
    sources = dict(enumerate(read(SOURCE), 2))
    book = {r["定位ID"]: r for r in read(S00)}
    locked = (ROOT / "review/independent/catalog-lock.md").read_text("utf-8")
    legacy = dict(re.findall(r"\[([GN]\d+)\]\((http://www\.sky-rover\.com/[^)]+)\)", locked))
    seen, targets, links = {}, set(), {}
    for r, ref in zip(rows, refs):
        loc, url = r["首定位"], r["网址"]
        require(set(r) == set(HEADER) and None not in r.values(), loc)
        require(all(r[k] == ref[k] for k in HEADER[:4] + HEADER[5:7]), (loc, "bibliography"))
        links[loc] = url
        u = urlsplit(url)
        key = u.netloc.split(".")[-1] + ("list" if u.path == "/projectlist.asp" else u.query.split("=")[-1])
        require(book[loc]["原文合行"] == r["书目题名"] + " " + u.netloc, loc)
        pairs = [sources[int(i)] for i in ref["原表行"].split("|")]
        require([z["模块内键"] for z in pairs] == r["模块内键"].split("|")
                and all(z["原址"] == url for z in pairs), (loc, "source map"))
        related = ["B2-P%03d-L%03d" % tuple(map(int, s.split("."))) for s in RELATED[key].split()]
        require(set(related) <= book.keys() and r["对读定位"] == "|".join(related), (loc, "passages"))
        targets.update(related)
        record = [r[f] for f in HEADER[7:]]
        require(seen.setdefault(key, (url, record)) == (url, record), (loc, "inconsistent duplicates"))
        require(f"]({url})" in notes and r["检查日UTC"] == "2026-12-29"
                and re.fullmatch(r"\d\d:\d\d:\d\d", r["起始UTC"]) and "未获 HTTP 响应" in r["原址结果"]
                and r["索引题名或辨识词"] and r["页示日期"] and all(record[-2:]), (loc, "receipt"))
        if key in {"com777", "com781", "com782", "com783", "com787", "com793"}:
            old = legacy[("G" if u.path == "/showimg.asp" else "N") + key[3:]]
            require(old.replace("http:", "https:", 1) == url and old == r["另核旧址"] and f"]({old})" in notes and r["旧址结果"].startswith("200，")
                    and int(r["旧址字节"]) > 0 and re.fullmatch("[a-f0-9]{64}", r["旧址SHA256"])
                    and re.fullmatch(r"\d\d:\d\d:\d\d", r["旧址起始UTC"]), (loc, "legacy page"))
        else:
            require(not any(r[c] for c in HEADER[13:18]), (loc, "no historical HTTP lookup"))
    require(seen.keys() == RELATED.keys() and len(set(links.values())) == 12 and len(targets) == 17, "coverage")
    check_url(seen["cnlist"][0])
    for n in range(1, 5):
        anchor, = re.findall(rf"\[J{n}\]\(([^)]+)\)", locked)
        require("`" + anchor.rsplit("/", 1)[1] + "`" in notes, f"J{n}")
    guide = read(ROOT / "research/cases/L07-guides.csv")
    require([r["来源键"] for r in guide if r["所属页"] == legacy["N777"]]
            == [f"HQ777-{n}" for n in range(1, 5)], "N777")
    return book, links, targets


def verify_pdf(book, links, targets):
    by_page = groups(book)
    with open_book() as doc:
        for p in sorted({int(book[k]["PDF页"]) for k in targets | links.keys()}):
            page, items = doc[p-1], by_page[p]
            text_lines(page, items)
            if p >= 142:
                annotations = page_links(page, items)
                for k, _ in items:
                    if k in links:
                        require(annotations[k]["uri"] == links[k], (k, "PDF annotation"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="check draft text and URI annotations")
    args = parser.parse_args()
    result = verify(read(STEM.with_suffix(".csv")), STEM.with_suffix(".md").read_text("utf-8"))
    if args.pdf:
        verify_pdf(*result)
    print(f"PASS 18 references, 12 addresses, 17 passages, 6 original/public pairs, PDF={args.pdf}. "
          "Network and source interpretation require separate review.")
