"""SRC-02. Verify the local T07 PDF and related illustration inventory.

Default: CSV joins and file bytes, standard library only. --pdf: also check
the book's URI rectangles, physical pages, white leaves and selected details
with PyMuPDF. No requests, no publication or rights decisions.
"""
import argparse
from hashlib import sha256
from pathlib import Path

from check_bibliography import OUT, ROOT, S00, address, read, require

LEDGER = ROOT / "review/screening/SRC-02-T07.csv"
DOCS = ROOT / "research/images/F-27bb419bbcd6.csv"
OLD = ROOT / "research/images/F-d47d957d3b1c.csv"
PACKAGE = ROOT / "research/images/F-fa9578aeff33.csv"
HEADER = ("文献号 标题或主体 核查日UTC 原址 书目定位 模块内键 网址页锚 图号 同址图件 版本口径 "
          "文件编号 本地路径 SHA256 PDF页数 核对物理页 全白页 状态 存档支持范围 缺失影响与修复建议").split()
WHITE = {"T07-C001": [2, 115], "T07-C007": [18, 19]}


def index(rows, key):
    found = {r[key]: r for r in rows}
    require(len(rows) == len(found) and all(found), ("duplicate or empty", key))
    return found


def joined(values):
    return "|".join(values) or "—"


def points(value, total):
    pages = list(map(int, value.split("|")))
    require(sorted(set(pages)) == pages and 1 <= pages[0] <= pages[-1] <= total, value)
    return pages


def contains(value, url):
    return any(address(x) == url for x in value.split("；"))


def archived(entry, originals):
    digest = entry["SHA256"]
    info = originals[digest]
    path = (ROOT / info["repo_path"]).resolve()
    require((ROOT / "originals") in path.parents and path.is_file(), info["file_id"])
    require(path.stat().st_size == int(entry["字节"]) and
            sha256(path.read_bytes()).hexdigest() == digest, info["file_id"])
    return info


def book_links():
    from pdf_layers import groups, open_book, page_links
    pages = groups(index(read(S00), "定位ID"))
    links = {}
    with open_book() as book:
        for n in range(142, len(book) + 1):
            for key, link in page_links(book[n - 1], pages[n]).items():
                links[key] = link.get("uri", "")
    return links


def credit_links(plates, links, urls):
    """Separate complete URI targets, concatenated addresses and the ledger-only patent."""
    single, combined = set(), set()
    for plate in plates:
        fig, loc = plate["figure"], plate["credit_loc"]
        expected = {address(u) for u in plate["source"].split("；")} & urls
        if fig == "19":
            require(loc == "B2-P163-L009" and loc not in links and plate["image_id"] == "T07-F0084"
                    and len(expected) == 1 and next(iter(expected)).endswith("/CN2658763Y.pdf"),
                    "figure 19 is a ledger match only")
            continue
        uri = links.get(loc, "")
        # Decode the separator only. Keep escaped parts of individual file names intact.
        parts = uri.replace("%EF%BC%9B", "；").split("；")
        require({address(u) for u in parts} & urls == expected, (fig, "credit sources"))
        if expected:
            (single if len(parts) == 1 else combined).add(fig)
    require(len(single) == 12 and len(combined) == 11 and not single & combined, "credit counts")


def render(path, doc_id, count, checked):
    import pymupdf as fitz
    white, selected = [], {}
    with fitz.open(path) as doc:
        require(len(doc) == count and not doc.needs_pass, doc_id)
        for n, page in enumerate(doc, 1):
            scale = min(0.5, 600 / max(page.rect.width, page.rect.height))
            pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY)
            require(pix.width > 0 and pix.height > 0, (doc_id, n))
            if pix.is_unicolor and pix.pixel(0, 0) == (255,):
                high = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csRGB)
                require(high.is_unicolor and high.pixel(0, 0) == (255, 255, 255), (doc_id, n))
                white.append(n)
            if n in checked:
                selected[n] = " ".join(page.get_text().split())
        require(white == WHITE.get(doc_id, []) and not set(white).intersection(checked), doc_id)
        if doc_id == "T07-C039":
            require(all("2014-20001" in page.get_text() for page in doc), "C039 headers")
            require(all(doc[n-1].get_images() for n in (6, 9, 12)), "C039 WFE pages")
    # Anchors and discriminators, not a substitute for reading the tables.
    probes = {
        "T07-C001": {26: ["S-FPL53"]},
        "T07-C007": {9: ["100mm", "98mm"]},
        "T07-C008": {1: ["M82-APM/LUNT", "152/1200"]},
        "T07-C009": {20: ["180mm", "EDT"], 46: ["11-08-93", "180EDT"]},
        "T07-C022": {15: ["Fin du document.", "3 Mesure avec correcteur"], 21: ["PSF"]},
        "T07-C023": {1: ["27/09/20165", "2016-40002"]},
        "T07-C025": {2: ["M63-APM/LUNT", "M82-APM/LUNT"]},
        "T07-C039": {1: ["2015-47001", "18/11/2015", "TSA102"],
                     6: ["0,947"], 9: ["0,972"], 12: ["0,972"]},
    }
    for n, terms in probes.get(doc_id, {}).items():
        require(all(t in selected[n] for t in terms), (doc_id, n, terms))


def verify(rows, pdf=False):
    documents = index(read(DOCS), "文献号")
    old = index(read(OLD), "编号")
    package = index(read(PACKAGE), "相对路径")
    originals = index(read(ROOT / "inventory/originals.csv"), "sha256")
    images = read(ROOT / "data/images.csv")
    plates = read(ROOT / "review/figures/rights.csv")
    bib = read(OUT)
    require(len(bib) == 592 and list(index(rows, "文献号")) == list(documents) ==
            [f"T07-C{i:03d}" for i in range(1, 41)], "document coverage or order")
    urls = set(index(list(documents.values()), "原址"))
    require(not any(address(b["另址"]) in urls for b in bib), "secondary address now matches T07")
    require(len(urls) == 40 and
            set(documents) - set(old) == {"T07-C039", "T07-C040"} and len(old) == 38, "versions")
    links = book_links() if pdf else {}
    if pdf:
        credit_links(plates, links, urls)
    locations, missing, unlinked, image_ids, numbers = set(), set(), set(), set(), set()
    total = checks = 0
    for r in rows:
        key = r["文献号"]
        require(list(r) == HEADER and all(x and x.strip() for x in r.values()), key)
        d = documents[key]
        url = d["原址"]
        count = int(d["PDF页数"])
        require(all(r[f] == d[f] for f in ("标题或主体", "原址", "SHA256", "PDF页数"))
                and r["版本口径"] == d["日期口径"] and r["核查日UTC"] == "2026-12-27", key)
        if key in old:
            o = old[key]
            require((o["原址或原包"], o["路径"], o["SHA256"], o["页数复核"]) ==
                    (url, d["暂停包路径"], d["SHA256"], str(count)), (key, "earlier inventory"))
        entry = package[d["路径"]]
        require(Path(d["路径"]).name == key + ".pdf" and entry["SHA256"] == d["SHA256"], key)
        info = archived(entry, originals)
        require(r["文件编号"] == info["file_id"] and r["本地路径"] == info["repo_path"], key)
        checked = points(r["核对物理页"], count)
        white = WHITE.get(key, [])
        require(r["全白页"] == joined(map(str, white)) and not set(white).intersection(checked), key)
        total += count
        checks += len(checked)
        refs = [b for b in bib if address(b["网址"]) == url]
        anchors = [b["网址"].split("#page=")[1] for b in refs if "#page=" in b["网址"]]
        require(r["书目定位"] == joined(b["首定位"] for b in refs) and
                r["模块内键"] == joined(b["模块内键"] for b in refs) and
                r["网址页锚"] == joined(anchors) and set(map(int, anchors)) <= set(checked), key)
        state = "已存，书目有键"
        if not refs:
            unlinked.add(key)
            state = "已存，未命中首址"
        for ref in refs:
            loc = ref["首定位"]
            require(loc not in locations, loc)
            locations.add(loc)
            if not ref["T07文献"]:
                state = "已存，书目缺键"
                missing.add((key, loc, ref["模块内键"]))
            else:
                require(ref["T07文献"] == key, (loc, key))
            if pdf:
                require(links[loc] == ref["网址"], (loc, "URI"))
        require(r["状态"] == state, key)

        pics = [i["image_id"] for i in images if contains(i["source_url"], url)]
        used = [a for a in plates if contains(a["source"], url)]
        require(r["同址图件"] == joined(pics) and r["图号"] == joined(a["figure"] for a in used), key)
        if refs and key in old:
            require(all(ref["关联图号"] == r["图号"].replace("—", "") for ref in refs),
                    (key, "figure numbers in bibliography"))
        for i in pics:
            matches = [f for name, f in package.items() if Path(name).name.startswith(i + "_")]
            require(len(matches) == 1, (key, i))
            file_id = archived(matches[0], originals)["file_id"]
            require(all(a["archive_file_id"] == file_id for a in used if a["image_id"] == i), i)
        for a in used:
            require(a["image_id"] in pics, (key, a["figure"]))
            numbers.add(a["figure"])
        image_ids.update(pics)
        if pdf:
            render(ROOT / info["repo_path"], key, count, checked)

    require((total, checks, len(locations), len(unlinked), len(numbers), len(image_ids)) ==
            (892, 174, 46, 12, 24, 27), "coverage")
    require(missing == {("T07-C039", "B2-P162-L014", "D/D53")}, missing)
    used_ids = {r["image_id"] for r in plates}
    require(image_ids - used_ids == {"T07-F0069", "T07-F0085", "T07-F0086"}, "unassigned")
    print("PASS 40 T07 files, 46 bibliography locations, 27 image files and 24 numbered figures.")
    if pdf:
        print("PASS 12 direct and 11 composite credit links, plus figure 19 from the ledger.")
        print("PASS 46 PDF targets, 892 pages rendered, 4 white pages, 174 selected pages.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="read local pages using PyMuPDF")
    verify(read(LEDGER), parser.parse_args().pdf)
