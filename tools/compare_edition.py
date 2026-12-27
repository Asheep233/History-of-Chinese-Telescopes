"""Compare a locally supplied PDF with draft two. No writes, network, or approval."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from difflib import SequenceMatcher
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from check_bibliography import ROOT, S00, read, require
from check_originals import BASE, draft
from pdf_layers import compact, groups, page_links, text_lines, rect_key, region_hash
from review_map import uniq

PLATES = ROOT / "review/figures/plates.csv"
PUNCT = re.compile(r"[。！？；，、]|[.!?,;](?!\d)")
MATH = re.compile(r"[+＋−–⁻⁺∓\-±×÷*/^=＝≈≠≤≥<>√∑πθλΔ∝∼∞⁰¹²³⁴⁵⁶⁷⁸⁹_‰%％′″°μµ]")
MEASURE = re.compile(r"\d(?:\.\d+)?(?:[A-Za-zμµ]+|毫米|微米|纳米|英寸|角秒|公斤|度|倍)")
MULTI = re.compile(r"[；;]\s*https?://", re.I)


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def offsets(items):
    return tuple(accumulate(map(len, items), initial=0))


def covering(ends, start, stop):
    """Half-open spans. An insertion on a boundary names both neighbours."""
    if start == stop:
        start, stop = max(0, start-1), min(ends[-1], stop+1)
    start = min(len(ends)-2, max(0, bisect_right(ends, start)-1))
    last = min(len(ends)-2, max(start, bisect_right(ends, stop-1)-1))
    return range(start, last+1)


def replacements(left, right):
    """Split on punctuation, then refine the changed spans. Bound quadratic work."""
    if left == right:
        return

    def pieces(text):
        cuts = [0, *(m.end() for m in PUNCT.finditer(text))]
        if cuts[-1] < len(text):
            cuts.append(len(text))
        return cuts, [text[i:j] for i, j in zip(cuts, cuts[1:])]

    x, a = pieces(left)
    y, b = pieces(right)
    for tag, i, j, k, n in SequenceMatcher(None, a, b).get_opcodes():
        if tag == "equal":
            continue
        p, q, r, s = x[i], x[j], y[k], y[n]
        while p < q and r < s and left[p] == right[r]:
            p, r = p+1, r+1
        while p < q and r < s and left[q-1] == right[s-1]:
            q, s = q-1, s-1
        if p == q or r == s or (q-p)*(s-r) > 2_000_000:
            yield p, q, r, s
            continue
        for op, a1, a2, b1, b2 in SequenceMatcher(None, left[p:q], right[r:s],
                                                  autojunk=False).get_opcodes():
            if op != "equal":
                yield p+a1, p+a2, r+b1, r+b2


def classify(left, right, rows):
    # Categories guide review. The complete difference is retained even without a tag.
    tags = set()
    if re.search(r"\d", left + right):
        tags.add("数字")
    if MATH.search(left + right) or any(row["公式检索词"] for row in rows):
        tags.add("算式或符号")
    if MEASURE.search(left) or MEASURE.search(right):
        tags.add("量纲或单位")
    tags.update(row["类型"] for row in rows)
    return sorted(tags)


def link_type(link):
    """Do not dereference a URI or expose a machine-specific path in the report."""
    uri = link.get("uri", "")
    if link.get("file") or link["kind"] == 3:
        return "非网页文件目标"
    if uri:
        try:
            parts = urlsplit(uri)
            if parts.scheme not in ("http", "https") or not parts.hostname:
                return "其他网址"
        except ValueError:
            return "其他网址"
        if MULTI.search(unquote(uri)):
            return "多址拼接"
        return "网页"
    return "页内" if link.get("page", -1) >= 0 else "未解析"


def destination(link):
    target = {key: link.get(key) for key in ("kind", "file", "uri", "page", "nameddest", "zoom")}
    if link.get("to") is not None:
        point = link["to"]
        target["to"] = rect_key(point) if hasattr(point, "x") else str(point)
    return digest(json.dumps(target, sort_keys=True))


@dataclass(frozen=True)
class Link:
    page: int
    box: tuple
    kind: str
    target: str
    anchor: str


@dataclass
class Snapshot:
    version: str
    pages: list
    running: list
    links: list
    outline: list
    render: list
    frames: dict
    figures: list | None = None


class Reference:
    def __init__(self):
        self.rows = uniq(read(S00), "定位ID")
        self.keys = list(self.rows)
        self.pages = groups(self.rows)
        self.text = [compact(row["原始行序"].replace("↵", "")) for row in self.rows.values()]
        self.offsets = offsets(self.text)
        self.boxes = defaultdict(dict)
        for k, row in self.rows.items():
            self.boxes[int(row["PDF页"])][k] = tuple(map(float, row["左上右下pt"].split()))
        self.plates = {}
        for plate in read(PLATES):
            key = "FIG:" + plate["图号"]
            self.plates[key] = plate["图注定位"]
            self.boxes[int(plate["PDF页"])][key] = tuple(map(float, plate["图框pt"].split()))
        self.link_keys = {}

    def locate(self, i, j):
        return [self.keys[u] for u in covering(self.offsets, i, j)]


def extract_page(page, total):
    import pymupdf as fitz
    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    body, running = [], []
    for block in page.get_text("dict", flags=flags)["blocks"]:
        for line in block["lines"]:
            text = compact("".join(span["text"] for span in line["spans"]))
            if not text:
                continue
            box = fitz.Rect(line["bbox"])
            header = box.y1 < 42 and text in {"中国望远镜往事/折射镜特刊", "REFRACTORS·02"}
            footer = box.y0 > page.rect.height-39 and text in {
                "从80ED到180SAW·内部审阅", f"{page.number+1}/{total}"}
            if page.number and (header or footer):
                running.append((rect_key(box), text))
            else:
                body.append((box, text))
    return body, running


def capture(book, version, ref, original=False, figures=False):
    import pymupdf as fitz
    require(book.is_pdf and not book.needs_pass and len(book), "need a readable PDF")
    result = Snapshot(version, [], [], [], [], [], {})
    if figures:
        from edition_figures import placements
        result.figures = []
    for level, title, number, dest in book.get_toc(simple=False):
        result.outline.append((level, digest(title), number, destination(dest)))
    for page in book:
        number = page.number+1
        runs, running = extract_page(page, len(book))
        if original:
            items = ref.pages[number]
            text_lines(page, items)
            require([text for _, text in runs] ==
                    [compact(v) for _, row in items for v in row["原始行序"].split("↵")],
                    ("reference extraction order", number))
            index = {entry["xref"]: key for key, entry in page_links(page, items).items()}
        result.pages.append("".join(text for _, text in runs))
        result.running.append(running)
        for item in page.get_links():
            rect = item["from"]
            center = (rect.tl + rect.br)/2
            anchor = [text for box, text in runs if box.contains(center)]
            link = Link(number, rect_key(rect), link_type(item), destination(item),
                        digest("\n".join(anchor)))
            if original:
                require(len(anchor) == 1 and link not in ref.link_keys, ("link anchor", number))
                ref.link_keys[link] = index[item["xref"]]
            result.links.append(link)
        # RGB, one pixel per PDF point. Include both vector graphics and bitmap figures.
        pixels = page.get_pixmap(colorspace=fitz.csRGB, alpha=False, annots=True)
        result.render.append((rect_key(page.rect), page.rotation, sha256(pixels.samples_mv).hexdigest()))
        if figures:
            result.figures.extend(placements(page, pixels))
        for key, box in ref.boxes.get(number, {}).items():
            result.frames[key] = region_hash(pixels, box)
    if original:
        require(version == BASE, "reference hash")
        require(len(result.pages) == 166 and len(result.outline) == 229 and
                len(ref.link_keys) == len(result.links) == 757, "reference")
    return result


def changes(ref, old, new, excerpts=False):
    before, after = "".join(old.pages), "".join(new.pages)
    require("".join(ref.text) == before, "reference text")
    pages = offsets(new.pages)
    text = []
    for i, j, p, q in replacements(before, after):
        ids = ref.locate(i, j)
        rows = [ref.rows[k] for k in ids]
        focused = classify(before[i:j], after[p:q], rows)
        if MEASURE.search(before[max(0, i-2):j+2]) or MEASURE.search(after[max(0, p-2):q+2]):
            focused = sorted(set(focused) | {"量纲或单位"})
        hit = dict(locations=ids, before_pages=sorted({int(row["PDF页"]) for row in rows}),
                   after_pages=[n+1 for n in covering(pages, p, q)], tags=focused,
                   old_span=[i, j], new_span=[p, q])
        if excerpts:
            hit.update(before=before[max(0, i-12):j+12], after=after[max(0, p-12):q+12])
        text.append(hit)

    def different(a, b):
        return [i+1 for i in range(max(len(a), len(b))) if i >= min(len(a), len(b)) or a[i] != b[i]]

    def link_entry(link, position):
        data = dict(page=link.page, box=link.box, kind=link.kind, target=link.target, anchor=link.anchor)
        if position:
            data["location"] = position
        return data

    def link_list(items, reference):
        return [link_entry(link, ref.link_keys[link] if reference else None) for link in items]

    # Include order, text under the link, geometry and destination. Object numbers may change.
    links = []
    for op, i, j, p, q in SequenceMatcher(None, old.links, new.links, autojunk=False).get_opcodes():
        if op != "equal":
            links.append(dict(before=link_list(old.links[i:j], True), after=link_list(new.links[p:q], False)))
    warnings = {side: link_list([link for link in obj.links if link.kind not in ("页内", "网页")],
                                side == "before")
                for side, obj in (("before", old), ("after", new))}
    frames = [k for k, v in old.frames.items() if new.frames.get(k) != v]
    diff = dict(text=text, links=links, outline_entries=different(old.outline, new.outline),
                running_pages=different(old.running, new.running),
                rendered_pages=different(old.render, new.render),
                original_boxes=[k for k in frames if k not in ref.plates],
                figure_boxes={k: ref.plates[k] for k in frames if k in ref.plates})
    def describe(snapshot):
        return dict(sha256=snapshot.version, pages=len(snapshot.pages),
                    characters=sum(map(len, snapshot.pages)), outline=len(snapshot.outline),
                    links=dict(Counter(link.kind for link in snapshot.links)))
    return dict(before=describe(old), after=describe(new),
                identical_bytes=old.version == new.version, changes=diff,
                link_warnings=warnings, review="待逐项复核，未作验收判断")


def read_pdf(path, ref, original=False, figures=False):
    import pymupdf as fitz
    content = path.read_bytes()
    require(b"%PDF-" in content[:1024], "expected PDF")
    with fitz.open(stream=content, filetype="pdf") as book:
        return capture(book, sha256(content).hexdigest(), ref, original, figures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("after", type=Path, help="local PDF to compare against the pinned draft two")
    parser.add_argument("--proposals", action="store_true", help="also match pending text choices")
    parser.add_argument("--figures", action="store_true", help="also trace moved images and captions")
    parser.add_argument("--reviewer", help="optional reviewer identifier, copied verbatim as supplied")
    parser.add_argument("--excerpts", action="store_true", help="include changed text and local context")
    args = parser.parse_args()
    try:
        ref = Reference()
        old = read_pdf(draft(), ref, True, args.figures)
        new = read_pdf(args.after, ref, figures=args.figures)
        result = changes(ref, old, new, args.excerpts)
        if args.figures:
            from edition_figures import compare_figures
            result["figure_matches"] = compare_figures(ref, read(PLATES), old.figures, new.figures)
        if args.proposals:
            from edition_readings import match_readings
            result["reading_matches"] = match_readings(ref, "".join(new.pages))
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        parser.error(f"comparison not completed ({type(exc).__name__}): {exc}")
    result["reviewer_as_supplied"] = args.reviewer
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    print()
    if not result["identical_bytes"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
