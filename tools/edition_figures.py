"""Re-find draft-two figure placements after reflow. Fingerprints are evidence, never approval."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import re

from check_bibliography import require
from pdf_layers import compact, rect_key, region_hash


@dataclass(frozen=True)
class Placement:
    page: int
    box: tuple
    rotation: int
    kind: str
    key: str
    geometry: tuple
    mask: str
    visible: tuple
    label: str
    caption: str

    def position(self):
        return dict(page=self.page, box=self.box, rotation=self.rotation,
                    caption_no=self.label, kind=self.kind)


def fingerprint(text):
    return sha256(compact(text).encode("utf8")).hexdigest()


def caption(rect, lines):
    """A local reading aid for this book's below-frame layout, including two columns."""
    nearby = sorted(((r, s) for r, s in lines if r.x1 > rect.x0 and r.x0 < rect.x1
                     and rect.y1-1 <= r.y0 <= rect.y1+100), key=lambda x: x[0].y0)
    if not nearby:
        return "", ""
    start, title = nearby[0]
    # Parse the raw number before removing the space that may precede a year.
    match = re.match(r"^\s*图\s*(\d{1,3})(?!\d)", title)
    if match and start.y0-rect.y1 > 28:
        return "", ""
    last = start
    for row, text in nearby[1:]:
        if abs(row.y0-last.y0) < 1:
            return "", ""  # competing column or two fragments, do not guess
        if row.y0 > last.y1+5 or abs(row.x0-start.x0) > 3:
            break
        title += text
        last = row
    return match[1] if match else "", fingerprint(title)


def placements(page, pixels):
    """Keep separate occurrences including repeats. No text, image data or paths in the report."""
    import pymupdf as fitz

    blocks = page.get_text("dict")["blocks"]
    lines = []
    for block in blocks:
        for line in block.get("lines", ()):
            text = "".join(s["text"] for s in line["spans"])
            if compact(text):
                lines.append((fitz.Rect(line["bbox"]), text))

    def place(rect, kind, key, geometry, mask=""):
        # Extraction is unrotated but the full-page pixmap is already rotated.
        frame = rect * page.rotation_matrix
        visible = frame.irect & pixels.irect
        view = (visible.width, visible.height, region_hash(pixels, frame))
        return Placement(page.number+1, rect_key(rect), page.rotation, kind, key, geometry,
                         mask, view, *caption(rect, lines))

    for block in blocks:
        if block["type"] == 1:
            mask = block.get("mask")
            yield place(fitz.Rect(block["bbox"]), "raster", sha256(block["image"]).hexdigest(),
                        rect_key(block["transform"][:4]), sha256(mask).hexdigest() if mask else "")

    # Draft two has five labelled charts on filled 900x310 or 900x420 backgrounds.
    # Labels suggest the identity only. The visible crop independently tests the drawing.
    for path in page.get_drawings():
        r = path["rect"]
        if (path["fill"] is None or len(path["items"]) != 1 or path["items"][0][0] != "re"
                or r.width < 100 or min(abs(r.height/r.width-h/900) for h in (310, 420)) > .012):
            continue
        labels = [s for box, s in lines if (box.tl+box.br)/2 in r]
        if len(labels) >= 3:
            yield place(r, "chart", fingerprint("".join(labels)), rect_key((r.width, r.height)))


def reference_order(ref, plates, old):
    """Require an exact join to the independent placement ledger before pairing anything."""
    index = {(p.page, p.box): p for p in old}
    require(len(index) == len(old) == len(plates) == len(ref.plates), "reference placements")
    result = {}
    for row in plates:
        name = row["图号"]
        loc = row["图注定位"]
        item = index.pop((int(row["PDF页"]), tuple(map(float, row["图框pt"].split()))), None)
        require(item is not None and name not in result and ref.plates.get("FIG:"+name) == loc,
                ("reference placement", name))
        expected = fingerprint(ref.rows[loc]["原始行序"].replace("↵", ""))
        require(item.label == ("" if name == "封面" else name) and item.caption == expected,
                ("reference caption", name))
        raster = row["提取字节SHA256"]
        require((item.kind == "raster" and item.key == raster) or
                (item.kind == "chart" and not raster), ("reference image", name))
        result[name] = item
    return result


def pair(old, new):
    """A repeated payload needs a unique whole-caption match on both sides."""
    before, after = defaultdict(list), defaultdict(list)
    for name, item in old.items():
        before[item.kind, item.key].append(name)
    for i, item in enumerate(new):
        after[item.kind, item.key].append(i)
    matches, pending = {}, {}
    for key, names in before.items():
        options = after[key]
        if len(names) == len(options) == 1:
            matches[names[0]] = options[0]
            continue
        counts = Counter(old[n].caption for n in names)
        by_caption = defaultdict(list)
        for i in options:
            by_caption[new[i].caption].append(i)
        for name in names:
            cap = old[name].caption
            hits = by_caption[cap]
            if cap and counts[cap] == len(hits) == 1:
                matches[name] = hits[0]
            else:
                pending[name] = options
    require(len(set(matches.values())) == len(matches), "non-unique placement")
    return matches, pending


def compare_figures(ref, plates, old, new):
    originals = reference_order(ref, plates, old)
    matches, pending = pair(originals, new)
    used = set(matches.values())
    labels = defaultdict(list)
    for i, p in enumerate(new):
        if p.label:
            labels[p.label].append(i)
    identified, unresolved = [], []
    for name, item in originals.items():
        row = dict(figure=name, location=ref.plates["FIG:"+name], before=item.position())
        if name in pending:
            choices = [i for i in pending[name] if i not in used]
            row.update(reason="repeated" if pending[name] else "no_exact_match",
                       possible=[new[i].position() for i in choices],
                       same_number=[new[i].position() for i in labels[item.label]])
            unresolved.append(row)
            continue
        other = new[matches[name]]
        flags = [field for field in ("page", "box", "rotation", "geometry", "mask", "visible")
                 if getattr(item, field) != getattr(other, field)]
        if other.visible[-1] == "outside":
            flags.append("outside")
        if item.label != other.label:
            flags.append("number")
        if item.caption != other.caption:
            flags.append("caption" if other.caption else "unclear_caption")
        if other.label and len(labels[other.label]) > 1:
            flags.append("repeated_number")
        identified.append(dict(row, after=other.position(), flags=flags))
    return dict(matched=identified, unresolved=unresolved,
                unpaired=[p.position() for i, p in enumerate(new) if i not in used],
                flags=dict(Counter(flag for r in identified for flag in r["flags"])))
