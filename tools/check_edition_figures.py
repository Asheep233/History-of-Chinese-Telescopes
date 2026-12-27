"""ED-04 image tests. --pdf also reads draft two and independent, in-memory fixtures."""
import argparse
from collections import Counter
from dataclasses import replace
import json

from check_bibliography import read, require
from check_originals import draft
from compare_edition import PLATES, Reference, read_pdf
from edition_figures import Placement, compare_figures, fingerprint, pair, placements


def ledger_checks(ref, plates):
    # Keep synthetic keys for the five charts. Only an actual PDF read can recover their labels.
    old = []
    for r in plates:
        raster = r["提取字节SHA256"]
        n = r["图号"]
        title = ref.rows[r["图注定位"]]["原始行序"].replace("↵", "")
        old.append(Placement(int(r["PDF页"]), tuple(map(float, r["图框pt"].split())), 0,
                             "raster" if raster else "chart", raster or n, (), "", (1, 1, "ok"),
                             "" if n == "封面" else n, fingerprint(title)))

    def compare(new):
        return compare_figures(ref, plates, old, new)

    require(len(old) == 110 and old[0].key == old[7].key, "cover reused")
    eq = compare(old)
    require(len(eq["matched"]) == 110 and not (eq["flags"] or eq["unpaired"] or eq["unresolved"]),
            "baseline")
    shifted = compare([replace(v, page=v.page+1) for v in reversed(old)])
    require(shifted["flags"] == {"page": 110}, "pure pagination")
    swapped = old[:]
    for a, b in ((41, 42), (42, 41)):
        swapped[a] = replace(old[a], key=old[b].key)
    diff = compare(swapped)
    require(diff["flags"] == {"number": 2, "caption": 2, "box": 2}, "swapped photographs")
    require([r["after"]["caption_no"] for r in diff["matched"][41:43]] == ["42", "41"], "columns")
    copy = old + [replace(old[7], page=167)]
    diff = compare(copy)
    require(len(diff["matched"]) == 109 and len(diff["unpaired"]) == 2 and
            len(diff["unresolved"]) == 1 and diff["unresolved"][0]["figure"] == "07" and
            len(diff["unresolved"][0]["possible"]) == 2, "do not guess by page")
    diff = compare(old[1:])
    require(diff["unresolved"][0]["figure"] == "封面" and not diff["unpaired"] and
            not diff["unresolved"][0]["possible"], "lost cover, no double assignment")
    multi = old[:]
    multi[2] = replace(old[2], label="01", caption="different")
    multi[3] = replace(old[3], mask="mask")
    multi[4] = replace(old[4], label="", caption="")
    multi[5] = replace(old[5], key="new image")
    multi[94] = replace(old[94], visible=(1, 1, "changed"))
    diff = compare(multi)
    require(diff["flags"] == {"number": 2, "caption": 1, "repeated_number": 2,
                              "mask": 1, "unclear_caption": 1, "visible": 1}, "independent warnings")
    require(len(diff["unresolved"]) == len(diff["unpaired"]) == 1 and
            diff["unresolved"][0]["same_number"] == diff["unpaired"], "number alone cannot match")
    require("new image" not in json.dumps(diff) and "different" not in json.dumps(diff), "no content")
    for bad in (old[:-1], old[:-1]+old[:1], [replace(old[0], caption="other")]+old[1:]):
        try:
            compare_figures(ref, plates, bad, old)
        except ValueError:
            continue
        raise AssertionError("bad baseline accepted")
    print("PASS 110 placements, shifted pages, repeats, missing cover, swap, mask and changed chart")


def sample(shift=0, angle=0, overlay=False, label="07", extra=False, rotation=0):
    import pymupdf as fitz
    with fitz.open() as book:
        if shift:
            book.new_page()
        pg = book.new_page(width=500, height=600)
        pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 12, 12), False)
        pix.clear_with(80)
        pg.insert_image((40, 40, 140, 140), stream=pix.tobytes("png"), rotate=angle)
        if overlay:
            pg.draw_line((60, 60), (90, 90))
        pg.insert_text((40, 155), "图 "+label+" 2004 年", fontname="china-s", fontsize=9)
        if extra:
            pg.insert_text((40, 168), "第二行", fontname="china-s", fontsize=9)
        pg.draw_rect((40, 240, 400, 364), fill=(1, 1, 1), color=None)
        for i, txt in enumerate(("two", "distinct", "curves")):
            pg.insert_text((55, 266+i*19), txt)
        pg.draw_line((200, 250), (350, 288 if overlay else 336), width=2)
        pg.insert_text((40, 379), "图 94 chart", fontname="china-s", fontsize=9)
        pg.set_rotation(rotation)
        data = book.tobytes()
    with fitz.open(stream=data, filetype="pdf") as book:
        pg = book[-1]
        return list(placements(pg, pg.get_pixmap()))


def pdf_checks(ref, plates):
    old = read_pdf(draft(), ref, True, True).figures
    again = read_pdf(draft(), ref, figures=True).figures
    report = compare_figures(ref, plates, old, again)
    require(len(report["matched"]) == 110 and not report["flags"], "original placements")
    require(Counter(x.kind for x in old) == {"raster": 105, "chart": 5} and
            len({v.key for v in old if v.kind == "raster"}) == 104, "actual images")
    require({x["figure"] for x in report["matched"] if x["after"]["kind"] == "chart"} ==
            {"94", "96", "98", "106", "107"}, "chart joins")
    left = sample()
    moved = sample(shift=1)
    require([v.label for v in left] == ["07", "94"], "number before year")
    require(all(a == replace(b, page=1) and b.page == 2 for a, b in zip(left, moved)), "insert page")
    touched = sample(overlay=True)
    require(pair({"07": left[0], "94": left[1]}, touched)[0] == {"07": 0, "94": 1}, "same keys")
    require(all(a.visible != b.visible for a, b in zip(left, touched)), "ink over image and chart")
    require(sample(extra=True)[0].caption != left[0].caption and sample(label="08")[0].label == "08",
            "continuation and renumbering")
    turned = sample(angle=90)[0]
    require(turned.key == left[0].key and turned.geometry != left[0].geometry, "image transform")
    require(all(x.rotation == 90 and x.visible[-1] != "outside" for x in sample(rotation=90)),
            "page rotation")
    print("PASS two PDF reads, 105 raster placements, 104 payloads, 5 charts and in-memory fixtures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    reference, ledger = Reference(), read(PLATES)
    ledger_checks(reference, ledger)
    if args.pdf:
        pdf_checks(reference, ledger)
