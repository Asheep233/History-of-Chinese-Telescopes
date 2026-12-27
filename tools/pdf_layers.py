"""Read only the hash-verified draft. This module needs PyMuPDF only at run time."""
from collections import Counter, defaultdict
from hashlib import sha256

from check_bibliography import ROOT, read, require
from check_originals import draft


def compact(text):
    # Only remove whitespace. Preserve case, digits, punctuation and mathematical symbols.
    return "".join(text.split())


def rect_key(rect):
    return tuple(round(v, 2) for v in rect)


def region_hash(pixels, coords):
    # Hash the visible portion of a rectangle in rendered page coordinates.
    import pymupdf as fitz
    area = fitz.Rect(coords).irect & pixels.irect
    if area.is_empty:
        return "outside"
    data = pixels.samples_mv
    h = sha256()
    for y in range(area.y0, area.y1):
        start = (y - pixels.y)*pixels.stride + (area.x0 - pixels.x)*pixels.n
        h.update(data[start:start+area.width*pixels.n])
    return h.hexdigest()


def open_book():
    import pymupdf
    book = pymupdf.open(draft())
    require(len(book) == 166, "draft pagination")
    return book


def groups(records):
    pages = defaultdict(list)
    for key, item in records.items():
        pages[int(item["PDF页"])].append((key, item))
    require(set(pages) == set(range(1, 167)), "page coverage")
    return pages


def page_links(page, items):
    import pymupdf as fitz
    boxes = {k: fitz.Rect(*map(float, r["左上右下pt"].split())) for k, r in items}
    found = {}
    for link in page.get_links():
        rect = link["from"]
        center = (rect.tl + rect.br) / 2
        keys = [k for k, box in boxes.items() if box.contains(center)]
        require(len(keys) == 1 and keys[0] not in found, (page.number + 1, link["xref"]))
        found[keys[0]] = link
    return found


def text_lines(page, items):
    import pymupdf as fitz
    # Several locators share a bounding box edge. Match complete lines within it,
    # in extraction order, consuming every physical run exactly once.
    runs = []
    for block in page.get_text("dict", flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)["blocks"]:
        for line in block["lines"]:
            text = compact("".join(span["text"] for span in line["spans"]))
            if text:
                runs.append((fitz.Rect(line["bbox"]), text))
    mapped = {}
    for key, row in items:
        box = fitz.Rect(*map(float, row["左上右下pt"].split()))
        used = []
        for value in row["原始行序"].split("↵"):
            for j, (rect, text) in enumerate(runs):
                if box.contains((rect.tl + rect.br) / 2) and compact(value) == text:
                    used.append(rect)
                    del runs[j]
                    break
            else:
                raise ValueError(("unmatched run", key, len(used)))
        union = fitz.Rect(used[0])
        for rect in used[1:]:
            union |= rect
        require(max(abs(a - b) for a, b in zip(union, box)) <= 0.051, ("coordinates", key))
        mapped[key] = used
    n = page.number + 1
    if n > 1:
        # Do not silently dismiss extra text as a header or footer.
        require(len(runs) == 4 and all(s.startswith(("中国望远镜往事", "REFRACTORS", "从80ED"))
                                       or s == f"{n}/166" for _, s in runs), ("running matter", n))
    else:
        require(not runs, "cover")
    return mapped


def tables(page, items, lines):
    import pymupdf as fitz
    blocks = defaultdict(list)
    for key, row in items:
        if row["类型"] == "表行":
            blocks[row["表块"]].append((key, row))
    if not blocks:
        return
    chars = [(ch["origin"][0], ch["origin"][1], ch["c"])
             for b in page.get_text("rawdict", flags=0)["blocks"] for ln in b["lines"]
             for span in ln["spans"] for ch in span["chars"]]
    for rows in blocks.values():
        header_key, header = rows[0]
        starts = sorted({round(box.x0, 1) for box in lines[header_key]})
        require(len(starts) == len(header["原文合行"].split("｜")), ("header", header_key))
        for key, row in rows:
            rect = fitz.Rect(*map(float, row["左上右下pt"].split()))
            cells = [""] * len(starts)
            for x, y, c in chars:
                if rect.y0 - 0.05 <= y <= rect.y1 + 0.05:
                    column = sum(x >= left - 0.4 for left in starts[1:])
                    cells[column] += c
            yield key, [s.strip() for s in cells]


def navigation(book, records, links):
    toc = book.get_toc()
    chapters = read(ROOT / "data/chapters.csv")
    require(Counter(level for level, _, _ in toc) == {1: 34, 2: 195}, "outline")
    for level, category in ((1, "标题"), (2, "小节")):
        expected = ([(compact(r["title"]), int(r["start"])) for r in chapters] if level == 1
                    else [(compact(r["原文合行"]), int(r["PDF页"]))
                          for r in records.values() if r["类型"] == category])
        actual = [(compact(text), page) for depth, text, page in toc if depth == level]
        require(actual == expected, ("outline section", level))
    jumps = defaultdict(list)
    for key, link in links.items():
        if records[key]["类型"] == "封面目录":
            jumps[link["nameddest"]].append((link["page"] + 1, compact(records[key]["原文合行"])))
    require(len(jumps) == 31, "paired jumps")
    for i, r in enumerate(chapters[3:]):
        page = int(r["start"])
        anchors = jumps["s" + str(i)]
        title = compact(r["title"])
        if 1 <= i <= 19:
            title = f"第{i:02d}章" + title[2:]
        if i > 20:
            title = f"附录{i - 20:02d}" + title
        require(sorted(anchors) == sorted([(page, title), (page, str(page))]), (i, anchors))
        heading = records[f"B2-P{page:03d}-L002"]
        require(heading["类型"] == "标题" and compact(heading["原文合行"]) == compact(r["title"]), i)


def inspect(records):
    links, cells, runs = {}, {}, 0
    pages = groups(records)
    with open_book() as book:
        for page in book:
            items = pages[page.number + 1]
            links.update(page_links(page, items))
            lines = text_lines(page, items)
            runs += sum(len(seq) for seq in lines.values())
            cells.update(tables(page, items, lines))
        navigation(book, records, links)
    require(len(records) == 2318 and runs == 5938, "S00 runs")
    require(len(links) == len({l["xref"] for l in links.values()}) == 757, "link objects")
    return links, cells
