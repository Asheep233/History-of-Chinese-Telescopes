"""Compare the WO 181 records with two 180 configurations, without downloading images."""
import argparse
import base64
from hashlib import sha1, sha256
import gzip
from html.parser import HTMLParser
from itertools import product
from math import sqrt
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from check_180_plots import CASES, COLS, STATS, delta, moments
from recompute_archive import require, rows

TITLE = "WO-181"
SUPPORT = "https://support.williamoptics.com/products/pleiades-181"
SHOP = "https://williamoptics.com/products/pleiades-181"
CAPTURE = re.compile(r"https://web\.archive\.org/web/(\d{14})id_/(https://.+)")
SHOP_ROWS = ("20240525 20240613 20240810 20241103 20250215 20250506 20250709 "
             "20250810 20250827 20251113 20260220 20260417 20260929").split()
HELP_ROWS = "20250915 20260118 20260520".split()
ART = ("way.jpg way2.jpg long25.jpg new.jpg long.jpg html.jpg longH.jpg size.png parts.png").split()


def manifest():
    ledger = rows(CASES / (TITLE + "-sources.csv"))
    src = {r["文件"]: r for r in ledger}
    require(len(src) == len(ledger) == 29, "source count")
    require(len({r["SHA256"] for r in ledger}) == 28, "distinct payloads")
    for s, stamps, page, tag in (("shop", SHOP_ROWS + [""], SHOP, "商品页"),
                                 ("help", HELP_ROWS + ["26", "27"], SUPPORT, "支持页")):
        for st in stamps:
            r = src[s + st + ".html"]
            if len(st) == 8:
                m = CAPTURE.fullmatch(r["地址"])
                require(m and m[1][:8] == st and m[2] == page
                        and re.fullmatch("[A-Z2-7]{32}", r["CDX摘要"]), (s, st, "capture"))
            else:
                require(r["地址"] == page and not r["CDX摘要"], (s, st, "current"))
            if s == "shop":
                f = "3.7" if st in SHOP_ROWS[:3] else "4.1"
                travel = "" if st in SHOP_ROWS[:7] else "43"
                updated = ""
            else:
                f = "3.7" if st in HELP_ROWS else "4.1"
                travel = "43"
                updated = {"20250915": "Aug 21, 2025", "20260118": "Aug 21, 2025",
                           "20260520": "Mar 3, 2026"}.get(st, "Aug 20, 2026")
            require((r["类型"], r["规格英寸"], r["行程mm"], r["页内更新"]) ==
                    (tag, f, travel, updated), (s, st, "specification"))
    for r in ledger:
        require(re.fullmatch("[0-9a-f]{64}", r["SHA256"]) and int(r["字节"]) > 0, r["文件"])
        require(r["压缩"] in ("", "gzip") and r["地址"].startswith("https://"), r["文件"])
    for key in ART + ["sr20240226.html"]:
        require(not any(src[key][col] for col in ("规格英寸", "行程mm", "页内更新", "压缩")), key)
    for key, date, linked in (("way.jpg", "20240613142309", "new.jpg"),
                              ("way2.jpg", "20240613151206", "new.jpg"),
                              ("long25.jpg", "20250506064655", "long.jpg")):
        m = CAPTURE.fullmatch(src[key]["地址"])
        require(m and m[1] == date and m[2] == (src[linked]["地址"].split("?")[0]
                if key == "way2.jpg" else src[linked]["地址"]), key)
    require(src["way2.jpg"]["SHA256"] == src["way.jpg"]["SHA256"], "same capture")
    return src


class Text(HTMLParser):
    """Retain text and image addresses. Ignore embedded JSON and style blocks."""

    def __init__(self, body):
        super().__init__()
        self.skip = False
        self.bits, self.links = [], []
        self.feed(body)
        self.close()
        self.words = " ".join(" ".join(self.bits).split())

    def handle_starttag(self, tag, attrs):
        if tag in ("style", "script"):
            self.skip = True
        if tag == "img" and dict(attrs).get("src"):
            self.links.append(dict(attrs)["src"])

    def handle_endtag(self, tag):
        if tag in ("style", "script"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.bits.append(data)


def read_page(src, key, body):
    if key == "help20260520.html":
        # CDX matches the full archived payload. Only the trailing app state is truncated.
        require(len(body) == 5242880 and body.index(b"</article>") == 136153
                and b"</body>" not in body, "May capture boundary")
        body = body[:136153 + len(b"</article>")]
    page = Text(body.decode("utf-8"))
    r = src[key]
    if key == "sr20240226.html":
        sr, = [q for q in rows(CASES / "sky-sources.csv") if q["source_id"] == "SR-PRO-G"]
        require(sr["url"] in page.links and "December 15, 2023" in page.words, key)
        return
    start = page.words.index("Focal Length 998 mm Diameter 181 mm")
    spec = page.words[start:start+215]
    fac = re.search(r"Focuser (?:WO )?([34]\.\d)” R&P Focuser", spec)
    require(fac and fac[1] == r["规格英寸"] and ("43 mm" in spec) == bool(r["行程mm"]), key)
    if key.startswith("shop"):
        require("3.7” R&P focuser" in page.words[:start], (key, "description"))
        for fn in ("new.jpg", "long.jpg"):
            require(src[fn]["地址"].removeprefix("https:") in page.links, (key, fn))
    else:
        require("Updated " + r["页内更新"] in page.words and
                "Cosmos Steering Wheel 3.7” R&P Focuser" in page.words, (key, "parts"))
        require("Handle Bar" in page.words and "265" in page.words, (key, "drawing"))
        for fn in ("html.jpg", "longH.jpg", "size.png", "parts.png"):
            link = src[fn]["地址"]
            if key in ("help26.html", "help27.html"):
                require(link in page.links, (key, fn))
            else:
                # The older pages also wrap the support site's image link in a resize URL.
                part = unquote(urlsplit(link).path).split("/")[-1]
                require(any(part in unquote(unquote(u)) for u in page.links), (key, part))


def boxes():
    # Keep only the digits. All 18 rectangles are 80 x 42, no resampling.
    for y, x in product((780, 1753), (685, 1496, 2306)):
        yield x - 40, y - 21, x + 40, y + 21
    for y, x in product((2270, 2330), (583, 863, 1143, 1423, 1703, 1983)):
        yield x - 40, y - 21, x + 40, y + 21


def ink(im):
    grey = im.convert("L")
    for box in boxes():
        raw = grey.crop(box).tobytes()
        mean = sum(raw) / len(raw)
        v = [x - mean for x in raw]
        norm = sqrt(sum(x*x for x in v))
        require(norm > 0, "blank number")
        yield [x/norm for x in v]


def scores(ref, now):
    pairs = []
    for j, data in enumerate(ref):
        vals = [sum(x*y for x, y in zip(data, cand)) for cand in now]
        pairs.append((vals[j], max(vals[:j] + vals[j+1:])))
    return min(u for u, _ in pairs), max(v for _, v in pairs), min(u-v for u, v in pairs)


def check_numbers(note):
    # Manually read the three columns from the archived WO figure before comparing.
    table = [line.split("|")[1:-1] for line in note.splitlines() if line.startswith("| W0")]
    field = rows(CASES / "SR-spot.csv")
    require(len(table) == len(field) == 6, "six fields")
    for n, (row, sr) in enumerate(zip(table, field), 1):
        tag, *vals = [x.strip() for x in row]
        require(tag == f"W0{n}" and sr["position"] == str(n), tag)
        for system, anchor in (("pro", "主光线"), ("saw", "Centroid")):
            expected = [sr[system+"_"+k] for k in ("ima_mm", "rms_radius_um", "geo_radius_um")]
            require(vals == [f"{float(x):.3f}" for x in expected] and sr[system+"_reference"] == anchor, tag)
    test = (998/181, 998/180, 5.5, 5.6)
    radii = [1.22 * .5461 * n for n in test]
    require([round(r, 4) for r in radii] == [3.6735, 3.6939, 3.6643, 3.7310], "nominal comparison")
    require(all(f"{r:.4f}" in note for r in radii), "reported radii")
    lo, hi = 3.7305 / (1.22*.54615), 3.7315 / (1.22*.54605)
    require(5.55 < lo < 5.6 < hi < 5.65, "rounding")
    require(f"{lo:.4f}" in note and f"{hi:.4f}" in note, "printed bounds")
    require(all(x in note for x in ("B2-P115-L006", "FH-004", "SC-117", "90.0000", "待审")), "scope")


def check_colours(images=None):
    lines = rows(CASES / "WO-181-colours.csv")
    require(len(lines) == 9, "outer fields")
    for i, line in enumerate(lines):
        key, ix = ("new", "html", "way")[i//3], i%3
        x, y = (670, 1481, 2291)[ix], 1483
        require([line[k] for k in ("图件", "格", "x", "y")] == [key, str(ix+4), str(x), str(y)], i)
        obs = tuple(int(line[col]) for col in COLS)
        val, low, high = (float(line[col]) for col in STATS)
        require(abs(delta(*obs) - val) < .0000051 and -124 <= low <= val <= high < 0, (key, ix))
        if images:
            im = images[key]
            require(moments(im, x, y, 57) == obs, (key, ix, "pixels"))
            trial = [delta(*moments(im, x+a, y+b, h, t, strict))
                     for h, t, strict, a, b in product((52, 57, 62), (15, 25, 40), (False, True),
                                                       (-3, 0, 3), (-3, 0, 3))]
            require(abs(min(trial)-low) < .0000051 and abs(max(trial)-high) < .0000051, (key, ix, "range"))


def verify(src, folder):
    from PIL import Image
    reports = {}
    for key, row in src.items():
        path = folder / key
        raw = path.read_bytes()
        require(len(raw) == int(row["字节"]) and sha256(raw).hexdigest() == row["SHA256"], key)
        if row["CDX摘要"]:
            actual = base64.b32encode(sha1(raw, usedforsecurity=False).digest()).decode()
            require(actual == row["CDX摘要"], (key, "CDX"))
        if key.endswith(".html"):
            read_page(src, key, gzip.decompress(raw) if row["压缩"] else raw)
        else:
            with Image.open(path) as im:
                expected = {"parts.png": (2482, 1981), "size.png": (2482, 1489)}.get(key, (3289, 2480))
                require(im.size == expected, key)
                im.load()
                if key in ("new.jpg", "way.jpg", "html.jpg"):
                    reports[path.stem] = im.convert("RGB")
    earlier = list(ink(reports["way"]))
    for key, expected in (("new", (.997908, .668093, .330220)),
                          ("html", (.996353, .667551, .329796))):
        now = list(ink(reports[key]))
        result = scores(earlier, now)
        require(tuple(round(x, 6) for x in result) == expected, (key, "number boxes", result))
    print("PASS source bytes, page content, 36 matching and 612 mismatched number pairs")
    return reports


def main(folder):
    note = (CASES / (TITLE + ".md")).read_text(encoding="utf-8")
    src = manifest()
    check_numbers(note)
    check_colours(verify(src, folder) if folder else None)
    print("PASS WO 181 dates, six fields, 18 values, 9 colour readings, conditional Airy radius")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path, help="Pillow and the files in WO-181-sources.csv")
    main(p.parse_args().sources)
