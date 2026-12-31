"""Verify plate panels against the T07 archive and optional local web responses.

No network calls. See review/figures/panels.md for external input names.
"""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit

from check_components import F, INDEX, correlation, down, local
from check_supplement import ROOT, SCREEN, read, require, table

PHOTOS = ROOT / "research/images/F-e58566967f92.csv"
TRIPLES = {"04", "09", "15", "23", "33", "38", "39", "73", "77", "92", "101"}
OTHER_DOCS = {"01", "02", "07", "08", "10", "11", "12", "13", "81", "93", "97"}
# Alternate file, grayscale correlation and RGB mean absolute error in the SAME crop.
CONTROLS = {
    "17-1": (133, 0.99471, 9.414), "35-2": (160, 0.73559, 19.716),
    "36-2": (175, 0.85654, 24.111), "39-3": (161, 0.44756, 30.120),
    "40-1": (172, 0.70600, 16.108), "70-2": (194, 0.70167, 53.147),
    "95-1": (119, 0.49837, 54.931),
}
CURRENT_91 = "51681daec8576ee0697e7a5c5eff4b7cf27785fce535c0af837e6119fab18510"

RC_URL = "https://astrobackyard.com/william-optics-redcat-71/"
RC_PHOTO = "https://astrobackyard.com/wp-content/uploads/2021/11/cat71-review.jpg"


SID_PHOTO = "https://explorescientific.com/cdn/shop/files/sidara-lineup-river.jpg?v=1791841405&width=1000"


def check_company(folder, rows, plates):
    """Match both src and enclosing href before comparing alternate framings."""
    from PIL import ImageOps

    class Pairs(HTMLParser):
        def __init__(self, page):
            super().__init__()
            self.page, self.link, self.tags = page, None, set()

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "a" and "href" in a:
                self.link = (urljoin(self.page, a["href"]), a.get("width"), a.get("height"))
            elif tag == "img" and self.link:
                self.tags.add((urljoin(self.page, a.get("src", "")), a.get("width"),
                               a.get("height"), *self.link))

        def handle_endtag(self, tag):
            if tag == "a":
                self.link = None

    page = bibliography()["E/19"]
    small = [rows["14-1"], rows["14-2"]]
    names = ("Orion100edota828187.jpg", "Orion80EDFocuser500476.jpg")
    enlarged = [urljoin(r["原图址"], n) for r, n in zip(small, names, strict=True)]
    left = (small[0]["原图址"], "650", "146", enlarged[0], "828", "187")
    right = (small[1]["原图址"], "300", "300", enlarged[1], "500", "476")
    for name, addr, digest in (
            ("p100", page, "d8983411293cd54edc79d1269aac55848e99fb6ab683849c5e0c2d2fc17ccdc8"),
            ("p80", urljoin(page, "orion80EDf7.5.html"),
             "95e0ae960877cc3f4b35126bba9afa1c68d215af0110df00b2acbea5f918db8b")):
        raw = (folder / (name + ".html")).read_bytes()
        require(sha256(raw).hexdigest() == digest, name)
        parser = Pairs(addr)
        parser.feed(raw.decode("latin1"))
        parser.close()
        require(right in parser.tags and (left in parser.tags) == (name == "p100"), name)

    master = image(local(table(INDEX, "file_id"), plates["14"]["文件编号"]))
    for i, (r, big_hash, sizes, direct) in enumerate((
            (small[0], "b70a2896ba9a3b0dc9677150928cafab8bda24329c2037089749068e062fd03c",
             (61288, 99351), (0.99948, 2.418)),
            (small[1], "24c08abaa32f0a247643c051fc2c62275be11c7a8e08f2886ec914b6d6f4f64b",
             (52574, 88227), (0.83442, 30.295)))):
        key = r["分幅号"]
        raw, large = [(folder / (key + suffix)).read_bytes() for suffix in (".img", "-large.img")]
        require((len(raw), len(large)) == sizes and sha256(raw).hexdigest() == r["对照件SHA256"]
                and sha256(large).hexdigest() == big_hash, key)
        thumb, full = image(raw), image(large)
        require((thumb.size, full.size) == (((650, 146), (828, 187)), ((300, 300), (500, 476)))[i], key)
        part = master.crop(tuple(map(int, r["左上右下px"].split())))
        compare(part, thumb, float(r["灰度相关"]), float(r["通道平均绝对差"]), key)
        compare(part, full, *direct, "unmodified large file")
        if i == 1:
            # Match the width without stretching. Test every whole-pixel vertical offset.
            scores = []
            for top in range(25):
                square = ImageOps.expand(full, (0, top, 0, 24-top), fill="white")
                scores.append(correlation(down(thumb), down(square)))
            require(scores.index(max(scores)) == 24, "square composition")
            compare(thumb, square, 0.99997, 1.884, "padded large vs small")
            compare(part, square, 0.99924, 5.825, "padded large vs draft")
    print("Verified Company Seven HTML pairs, 4 JPEGs and 25 square alignments.")


def check_menu(path):
    class Menu(HTMLParser):
        def __init__(self):
            super().__init__()
            self.in_nav = False
            self.target = self.canonical = ""
            self.matches = []

        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "link" and a.get("rel") == "canonical":
                self.canonical = a["href"]
            if tag == "nav":
                self.in_nav = True
            if tag == "a":
                self.target = a.get("href", "")
            if tag == "img" and self.in_nav and "https:" + a.get("src", "") == SID_PHOTO:
                self.matches.append((self.target, a.get("alt")))

        def handle_endtag(self, tag):
            if tag == "a":
                self.target = ""
            if tag == "nav":
                self.in_nav = False

    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == "8ab4fba8c1c3a7ed5a21331d6e864b5fa7b4266bda1d4658403785288f99fba7",
            "Explore Scientific snapshot changed")
    parser = Menu()
    parser.feed(raw.decode("utf8"))
    parser.close()
    expected = ("/collections/sidara-series-telescopes", "Sidara Series telescopes set up beside a river")
    require(parser.canonical == bibliography()["E/68"] and expected in parser.matches, "Sidara navigation")
    print("Verified the Sidara link and the riverside photo in the FCD1 page navigation.")


def check_article(path):
    class Tags(HTMLParser):
        def __init__(self):
            super().__init__()
            self.tags = []

        def handle_starttag(self, tag, attrs):
            if tag in ("link", "img", "meta"):
                self.tags.append((tag, dict(attrs)))

    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == "f79ca54234f9dd6d3969c3e9ad240b299a86aab18b24e4f3d611e1c151b06edb",
            "RedCat 71 article snapshot changed")
    parser = Tags()
    parser.feed(raw.decode("utf8"))
    parser.close()
    require(any(tag == "link" and a.get("rel") == "canonical" and a.get("href") == RC_URL
                for tag, a in parser.tags), "RedCat page")
    require(any(tag == "img" and a.get("data-src") == RC_PHOTO and a.get("width") == "688" and
                a.get("height") == "360" and a.get("alt") == "William Optics Cat 71"
                for tag, a in parser.tags), "RedCat photo")
    meta = {a.get("property"): a.get("content", "") for tag, a in parser.tags if tag == "meta"}
    require(meta["article:published_time"][:10] == "2021-11-16" and
            meta["article:modified_time"][:10] == "2025-02-24" and
            meta["og:image"].endswith("/william-optics-redcat71-review.jpg"), "RedCat dates or preview")
    print("Verified the RedCat 71 article and its 688 x 360 in-text image link.")


def bibliography():
    bib = {r["模块内键"].split("|")[0]: r["网址"] for r in read(SCREEN / "bibliography.csv")
           if r["模块内键"].startswith("E/")}
    # Editorial supplements are not new keys in the frozen second-draft bibliography.
    bib["P/RC71"] = RC_URL
    return bib


def records():
    rows = table(F / "panels.csv", "分幅号")
    uses = table(F / "uses.csv", "图号")
    rights = table(F / "rights.csv", "figure")
    plates = table(F / "plates.csv", "图号")
    photos = table(PHOTOS, "图片编号")
    prior = {r["来源键"]: r for r in read(F / "reading-sources.csv") if r["来源键"].startswith("J")}
    bib = bibliography()
    # Remove native figures with dedicated checks, count the remaining panels by position.
    figures = [f for f, u in uses.items() if u["类别"] == "图像或页面" and
               f not in OTHER_DOCS | {"19", "78", "108", "封面"} and not 41 <= int(f) <= 68]
    expected = {f"{f}-{i}": (f, side) for f in figures
                for i, side in enumerate("左中右" if f in TRIPLES else "左右", 1)
                if (i != 1 or f not in {"36", "89"})}
    require(len(figures) == 36 and list(rows) == list(expected) and len(rows) == 81, "panel order")
    require(Counter(r["比对"] for r in rows.values()) == {"T07": 31, "网页": 50}, "split")
    require(len({r["来源键"] for r in rows.values()}) == 32, "sources")
    seen = set()
    for key, r in rows.items():
        f, side = expected[key]
        u, p = uses[f], plates[f]
        require((r["图号"], r["分幅"], r["图注定位"], r["图库号"]) ==
                (f, side, p["图注定位"], u["图库号"]), key)
        require(p["嵌入比对"] == "字节一致" and p["文件编号"] == u["文件编号"] and
                p["提取字节SHA256"] == photos[u["图库号"]]["SHA256"] and
                r["出版状态"] == u["出版状态"] == "未放行", key)
        page = bib[r["来源键"]]
        require(r["识别位置"].endswith("。"), key)
        if key == "102-2":
            require(page == RC_URL and r["原图址"] == RC_PHOTO and rights[f]["source"] == bib["E/62"] and
                    page != bib["E/62"] and rows["102-1"]["来源键"] == "E/62" and
                    r["对照件SHA256"] == "ec673f1c0a97cbaaacbf986ccde696fe0972edda59bfd0f5ae3a6d9535112a17" and
                    r["左上右下px"] == "700 38 1392 400" and "RedCat 71" in u["核对要点"], key)
        else:
            require(page in rights[f]["source"].split("；"), key)
        if key == "27-1":
            require(r["原图址"] == SID_PHOTO and r["对照件SHA256"] ==
                    "259daa07ab9e51c94ab527a64568071f9a827b292e926f3c8bc76aedd3d33928" and
                    r["左上右下px"] == "68 0 624 370" and "Sidara" in u["核对要点"], key)
        locator = urlsplit(r["原图址"])
        require(locator.scheme == "https" and locator.hostname and not locator.username and
                not locator.password and r["核对日"] == "2026-12-27", key)
        file_id, digest = r["另件号"], r["对照件SHA256"]
        require(re.fullmatch("[a-f0-9]{64}", digest) and re.fullmatch(r"\d+×\d+", r["对照宽高"]), key)
        require(0.95 < float(r["灰度相关"]) <= 1 and 0 < float(r["通道平均绝对差"]) < 9, key)
        x, y, x1, y1 = map(int, r["左上右下px"].split())
        master = photos[r["图库号"]]
        require(0 <= x < x1 <= int(master["图像宽度"]) and 0 <= y < y1 <= int(master["图像高度"]), key)
        if r["比对"] == "T07":
            alt = photos[file_id]
            require(digest == alt["SHA256"] and r["原图址"] == alt["原图地址"] and
                    r["对照宽高"] == alt["图像宽度"] + "×" + alt["图像高度"], key)
            if key == "91-1":
                require(file_id == "T07-F0255" and "/used-" in alt["来源网页"] and
                        "/used-" not in page and digest != CURRENT_91, key)
            else:
                require(alt["来源网页"] == page, key)
        elif file_id:
            was = prior[file_id]
            seen.add(file_id)
            require((was["图号"], was["原址"], was["SHA256"], was["拼图内框px"], was["通道平均绝对差"]) ==
                    (f, r["原图址"], digest, r["左上右下px"], r["通道平均绝对差"]), key)
    require(seen == set(prior), "existing image comparisons")
    for key, f in (("15-3", "43"), ("17-1", "45"), ("17-2", "46"), ("35-2", "55")):
        require(rows[key]["另件号"] == uses[f]["图库号"], (key, f))
    return rows, plates, photos


def image(data):
    from PIL import Image
    with Image.open(BytesIO(data)) as src:
        canvas = Image.new("RGBA", src.size, "white")
        canvas.alpha_composite(src.convert("RGBA"))
        return canvas.convert("RGB")


def compare(part, other, score, mad, label):
    from PIL import Image, ImageChops, ImageStat
    r = correlation(down(part), down(other))
    aligned = other.resize(part.size, Image.Resampling.LANCZOS)
    delta = ImageStat.Stat(ImageChops.difference(part, aligned)).mean
    error = sum(delta) / 3
    require(abs(r - score) < 0.001 and abs(error - mad) < 0.08, (label, r, error))
    return error


def peaks(im, limit):
    from PIL import ImageFilter
    grey = im.convert("L")
    pixels = grey.tobytes()
    maxima = grey.filter(ImageFilter.MaxFilter(7)).tobytes()
    w, h = grey.size
    points = []
    # Prefer brighter local maxima, then the earlier pixel in scan order.
    for _, i in sorted((-v, i) for i, v in enumerate(pixels) if v >= 40 and v == maxima[i]):
        x, y = i % w, i // w
        if (8 <= x < w-8 and 8 <= y < h-8 and
                all((x-a)**2 + (y-b)**2 > 144 for a, b in points)):
            points.append((x, y))
            if len(points) == limit:
                break
    return points


def aligned_peaks(part, reference):
    from PIL import Image
    bright = peaks(part, 50)
    candidates = peaks(reference.resize(part.size, Image.Resampling.LANCZOS), 100)
    return sum(any((x-s)**2 + (y-t)**2 <= 4 for s, t in candidates) for x, y in bright)


def verify(rows, plates, photos, folder, controls=False):
    index = table(INDEX, "file_id")

    def photo(code):
        return image(local(index, "F-" + photos[code]["SHA256"][:12]))

    def web(key, expected):
        data = (folder / (key + ".img")).read_bytes()
        require(sha256(data).hexdigest() == expected, ("response changed", key))
        return image(data)

    checked = 0
    for key, r in rows.items():
        if r["比对"] == "网页" and not folder:
            continue
        master = image(local(index, plates[r["图号"]]["文件编号"]))
        part = master.crop(tuple(map(int, r["左上右下px"].split())))
        other = photo(r["另件号"]) if r["比对"] == "T07" else web(key, r["对照件SHA256"])
        require(f"{other.width}×{other.height}" == r["对照宽高"], key)
        compare(part, other, float(r["灰度相关"]), float(r["通道平均绝对差"]), key)
        if controls and key == "27-1":
            larger = web("27-wide", "d30189558b0e3a019459acd7dd2762fa0dd77d2a14e4cc6e906d8e496324cb9b")
            require(larger.size == (2400, 1600), key)
            compare(part, larger, 0.99819, 4.853, "Sidara wider response")
        if key == "102-2":
            if controls:
                preview = web("102-og", "1cce89feaa5bede6586f100ac3f51ef5efcd9a5cfb9e44aeb3953bfd93be63d9")
                require(preview.size == (1200, 628), key)
                compare(part, preview, -0.22739, 63.574, "RedCat preview")
            for other_key, corr, delta in (("102-1", 0.06840, 73.860), ("101-2", 0.24696, 68.455)):
                control = web(other_key, rows[other_key]["对照件SHA256"])
                compare(part, control, corr, delta, (key, other_key))
            print("Figure 102 right, RedCat 71. Controls: 102 left and 101 middle.")
        if key == "16-1":
            control = web("16-2", rows["16-2"]["对照件SHA256"])
            hits, negative = aligned_peaks(part, other), aligned_peaks(part, control)
            require(hits >= 34 and negative <= 3, (key, hits, negative))
            print(f"Figure 16 left, bright peaks within two pixels: {hits}/50 vs {negative}/50.")
        if key in CONTROLS:
            number, corr, mad = CONTROLS[key]
            alt = photo(f"T07-F{number:04}")
            compare(part, alt, corr, mad, (key, number))
            require(float(r["灰度相关"]) > corr and float(r["通道平均绝对差"]) < mad, key)
        if key == "91-1" and folder:
            current = web(key, CURRENT_91)
            require(current.size == other.size == (800, 800), key)
            compare(other, current, 0.999997, 0.182, "91 shared address")
            compare(part, current, 0.99996, 0.361, "91 current")
        checked += 1
    a, b = photo("T07-F0145"), photo("T07-F0133")
    require((a.size, b.size) == ((1022, 680), (1024, 680)), "two Equinox plates")
    resampled = compare(a, b, 0.99572, 8.695, "resize")
    for x, corr, mad in ((0, 0.99430, 10.023), (1, 0.99546, 9.009), (2, 0.99419, 9.932)):
        require(resampled < compare(a, b.crop((x, 0, x + a.width, 680)), corr, mad, x), x)
    require(checked == (81 if folder else 31), checked)
    print(f"Compared {checked} panels, 7 alternatives and 2 Equinox versions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pixels", action="store_true", help="compare archive files with Pillow")
    parser.add_argument("--external", type=Path, help="also check 51 local responses with Pillow")
    parser.add_argument("--company", type=Path, help="two Company Seven HTML files and four JPEGs")
    parser.add_argument("--article", type=Path, help="check the local RedCat 71 article snapshot")
    parser.add_argument("--menu", type=Path, help="check the Explore Scientific menu snapshot")
    parser.add_argument("--controls", action="store_true", help="also compare 27-wide.img and 102-og.img")
    args = parser.parse_args()
    if args.controls and not args.external:
        parser.error("--controls requires --external")
    if args.menu:
        check_menu(args.menu)
    if args.article:
        check_article(args.article)
    result = records()
    if args.company:
        check_company(args.company, *result[:2])
    if args.pixels or args.external:
        verify(*result, args.external, args.controls)
    print("PASS 36 figures, 81 panel entries with comparison images, 32 source keys.")


if __name__ == "__main__":
    main()
