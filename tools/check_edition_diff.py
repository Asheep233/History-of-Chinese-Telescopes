"""Offline negative tests for ED-04. --pdf additionally reads draft two and a toy PDF."""
import argparse
from collections import Counter
from dataclasses import replace
import json
from random import Random

from check_bibliography import require, read
from check_originals import BASE, draft
from compare_edition import (Link, PLATES, Reference, Snapshot, capture, changes, compact,
                             covering, digest, link_type, read_pdf, replacements)


def string_checks():
    rng = Random(4108)
    alphabet = "。()，1.618μm−×⁻⁶＋√" + "原焦镜片文字"
    for n in range(150):
        a = "".join(rng.choices(alphabet, k=n))
        b = "".join(rng.choices(alphabet, k=rng.randrange(200)))
        ops = list(replacements(a, b))
        copy = a
        for i, j, k, m in reversed(ops):
            copy = copy[:i] + b[k:m] + copy[j:]
        require(copy == b, "full diff reconstruction")
    require(list(covering((0, 2, 5), 2, 2)) == [0, 1], "insertion on boundary")
    require(list(covering((0, 2, 5), 2, 5)) == [1], "half-open span")
    require(list(covering((0, 2, 5), 5, 5)) == [1], "append")
    require(list(replacements("甲"*1800, "乙"*1800)) == [(0, 1800, 0, 1800)], "broad gap")
    for uri, want in (("https://example.org?x=1", "网页"),
                      ("https://a.example/%EF%BC%9Bhttp://b.example/", "多址拼接"),
                      ("https://a.example/；https://b.example/", "多址拼接"),
                      ("https://[bad", "其他网址"), ("file:///local", "其他网址")):
        require(link_type({"uri": uri, "kind": 2}) == want, want)
    require(link_type({"file": "local", "kind": 3}) == "非网页文件目标", "local")
    require(link_type({"page": -1, "kind": 4}) == "未解析", "bad destination")


def text_checks(ref):
    pages = ["".join(compact(row["原始行序"].replace("↵", "")) for _, row in items)
             for items in ref.pages.values()]
    require(len(pages) == 166 and len(ref.text) == 2318 and ref.offsets[-1] == 122670, "baseline")
    old = Snapshot("a", pages, [], [], [], [], {})
    require(not any(changes(ref, old, old)["changes"].values()), "unchanged")
    expected = {
        "B2-P041-L008": ("115毫米", "151毫米", "数字"),
        "B2-P080-L010": ("10⁻⁶/K", "10⁶/K", "算式或符号"),
        "B2-P095-L001": ("27.5毫米", "27.5微米", "图注"),
        "B2-P100-L008": ("w²+h²", "w²−h²", "算式或符号"),
        "B2-P141-L022": ("1240", "124", "表行"),
    }
    newer = pages[:]
    for k, (before, after, tag) in expected.items():
        record = ref.rows[k]
        number = int(record["PDF页"])-1
        row = compact(record["原始行序"].replace("↵", ""))
        require(row.count(before) == newer[number].count(row) == 1, k)
        newer[number] = newer[number].replace(row, row.replace(before, after))
    modified = replace(old, version="b", pages=newer)
    data = changes(ref, old, modified)
    require(not data["identical_bytes"], "wrong version")
    titles = {k for hit in data["changes"]["text"] for k in hit["locations"]}
    require(titles == expected.keys(), ("text scope", titles))
    for k, (_, _, tag) in expected.items():
        matches = [r for r in data["changes"]["text"] if k in r["locations"]]
        require(all(tag in r["tags"] and "before" not in r for r in matches), k)
    details = changes(ref, old, modified, True)["changes"]["text"]
    require(any("27.5微米" in hit["after"] for hit in details), "optional excerpt")
    # Text can reflow while remaining identical in reading order.
    shifted = pages[:]
    shifted[0], shifted[1] = pages[0][:-4], pages[0][-4:] + pages[1]
    require(not changes(ref, old, replace(old, pages=shifted))["changes"]["text"], "reflow")


def object_checks(ref):
    k, plate = "B2-P095-L001", "FIG:95"
    anchor = "B2-P165-L025"
    item = Link(165, (1, 2, 3, 4), "网页", digest("example.org"), "a")
    ref.link_keys[item] = anchor
    old = Snapshot("a", ["".join(ref.text)], [[]], [item], [(1, "a", 2)], ["a"], {k: "a", plate: "b"})
    for change in (dict(target="moved"), dict(anchor="other"), dict(box=(2, 2, 3, 4))):
        test = replace(old, links=[replace(item, **change)])
        diff = changes(ref, old, test)["changes"]
        require(diff["links"][0]["before"][0]["location"] == anchor, "link change")
    test = replace(old, frames={}, running=[[("x", "y")]], render=["b"], outline=[], links=[])
    diff = changes(ref, old, test)["changes"]
    require(diff["figure_boxes"] == {plate: k} and diff["original_boxes"] == [k], "frames")
    require(diff["running_pages"] == diff["rendered_pages"] == diff["outline_entries"] == [1], "page")
    require(diff["links"][0]["after"] == [], "removed link")
    ref.link_keys.clear()


def reading_checks(ref):
    from edition_readings import groups_for, match_readings
    groups = list(groups_for(ref))
    require(len(groups) == 200 and sum(len(g.keys) for g in groups) == 289, "reading groups")
    tests = 0
    included = set()
    for group in groups:
        for phrase, expected in group.choices.items():
            excerpt = group.left + phrase + group.right
            require(group.match(excerpt) == expected, ("candidate", group.keys, expected))
            included.update(expected)
            tests += 1
        require(group.match(excerpt + excerpt) is None, "duplicate")
        require(group.match(group.left + "另行撰写" + group.right) is None, "unlisted rewrite")
        require(group.match(phrase) is None, "context missing")
    require(len(included) == 328 and tests == 1270, "choice coverage")
    result = match_readings(ref, "".join(ref.text))
    require(len(result["original"]) == 200 and not result["candidates"] and not result["unresolved"],
            "unmodified book")
    print("PASS 200 reading groups, 1270 local choices, 328 pending edit identifiers")


def pdf_checks(ref):
    import pymupdf as fitz
    baseline = draft()
    left, right = read_pdf(baseline, ref, True), read_pdf(baseline, ref)
    diff = changes(ref, left, right)
    require(diff["identical_bytes"] and left.version == BASE and not any(diff["changes"].values()),
            "baseline to baseline")
    require(len(left.frames) == 2428 and len(left.render) == 166, "frame and page hashes")
    require(all(len(h) == 64 for h in left.frames.values()), "missing frame")
    warnings = diff["link_warnings"]["before"]
    require(Counter(w["kind"] for w in warnings) == {"非网页文件目标": 5, "多址拼接": 25}, "risk counts")
    source = read(PLATES)
    require({w["location"] for w in warnings} == {x["署名定位"] for x in
            read(PLATES.with_name("credit-links.csv")) if x["原链接情况"] in ("多址拼接", "本机地址")},
            "warning positions")
    require(len(ref.plates) == len(source) == 110, "all images")
    # Independent, disposable one-page fixtures. No page from the book is rewritten.
    def sample(uri, label, width, point):
        with fitz.open() as book:
            p = book.new_page()
            p.insert_text((80, 80), label, fontsize=15)
            p.draw_rect((80, 110, width, 160))
            p.insert_link({"kind": fitz.LINK_URI, "from": fitz.Rect(point, 67, point+20, 83), "uri": uri})
            book.set_toc([[1, "A", 1]])
            content = book.tobytes()
        with fitz.open(stream=content, filetype="pdf") as fresh:
            return capture(fresh, "fixture", ref)

    args = ("https://example.org/1", "100 mm", 130, 80)
    a = sample(*args)
    b = sample("https://example.org/2", *args[1:])
    c = sample(args[0], "101 mm", *args[2:])
    e = sample(*args[:2], 150, args[3])
    f = sample(*args[:3], 88)
    require(a.pages == b.pages and a.links[0].target != b.links[0].target, "URI without text change")
    require(a.pages != c.pages and a.render != c.render, "visible digits")
    require(a.pages == e.pages and a.render != e.render, "vector-only change")
    require(a.links[0].target == f.links[0].target and a.links != f.links, "moved link")
    require("example.org" not in json.dumps(vars(b.links[0])), "no raw target")
    require(all("file" not in row and "uri" not in row for row in warnings), "private paths")
    print("PASS two independent reads, 166 pages, 2428 frames, 757 links, 30 known warnings,"
          " 229 bookmarks and isolated PDF mutations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", action="store_true", help="include PyMuPDF integration tests")
    options = parser.parse_args()
    reference = Reference()
    string_checks()
    text_checks(reference)
    object_checks(reference)
    reading_checks(reference)
    if options.pdf:
        pdf_checks(reference)
    print("PASS edition diff tests on 2318 draft locations. No revised edition reviewed.")
