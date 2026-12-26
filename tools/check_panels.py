"""Verify plate panels against the T07 archive and optional local web responses.

No network calls. See review/figures/panels.md for external input names.
"""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_components import F, INDEX, correlation, down, local
from check_supplement import ROOT, SCREEN, read, require, table

PHOTOS = ROOT / "research/images/F-e58566967f92.csv"
UNMATCHED = {"14-1", "14-2", "27-1", "102-2"}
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


def records():
    rows = table(F / "panels.csv", "分幅号")
    uses = table(F / "uses.csv", "图号")
    rights = table(F / "rights.csv", "figure")
    plates = table(F / "plates.csv", "图号")
    photos = table(PHOTOS, "图片编号")
    prior = {r["来源键"]: r for r in read(F / "reading-sources.csv") if r["来源键"].startswith("J")}
    bib = {r["模块内键"].split("|")[0]: r["网址"] for r in read(SCREEN / "bibliography.csv")
           if r["模块内键"].startswith("E/")}
    # Remove native figures with dedicated checks, count the remaining panels by position.
    figures = [f for f, u in uses.items() if u["类别"] == "图像或页面" and
               f not in OTHER_DOCS | {"19", "78", "108", "封面"} and not 41 <= int(f) <= 68]
    expected = {f"{f}-{i}": (f, side) for f in figures
                for i, side in enumerate("左中右" if f in TRIPLES else "左右", 1)
                if (i != 1 or f not in {"36", "89"})}
    require(len(figures) == 36 and list(rows) == list(expected) and len(rows) == 81, "panel order")
    require(Counter(r["比对"] for r in rows.values()) == {"T07": 31, "网页": 46, "未对图": 4}, "split")
    require(len({r["来源键"] for r in rows.values()}) == 31 and
            {k for k, r in rows.items() if r["比对"] == "未对图"} == UNMATCHED, "gaps")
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
        require(page in rights[f]["source"].split("；") and r["识别位置"].endswith("。"), key)
        if key in UNMATCHED:
            require(not any(r[k] for k in ("另件号", "原图址", "对照件SHA256", "对照宽高",
                                            "左上右下px", "灰度相关", "通道平均绝对差", "核对日")), key)
            continue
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


def verify(rows, plates, photos, folder):
    index = table(INDEX, "file_id")

    def photo(code):
        return image(local(index, "F-" + photos[code]["SHA256"][:12]))

    def web(key, expected):
        data = (folder / (key + ".img")).read_bytes()
        require(sha256(data).hexdigest() == expected, ("response changed", key))
        return image(data)

    checked = 0
    for key, r in rows.items():
        if key in UNMATCHED or (r["比对"] == "网页" and not folder):
            continue
        master = image(local(index, plates[r["图号"]]["文件编号"]))
        part = master.crop(tuple(map(int, r["左上右下px"].split())))
        other = photo(r["另件号"]) if r["比对"] == "T07" else web(key, r["对照件SHA256"])
        require(f"{other.width}×{other.height}" == r["对照宽高"], key)
        compare(part, other, float(r["灰度相关"]), float(r["通道平均绝对差"]), key)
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
    require(checked == (77 if folder else 31), checked)
    print(f"Compared {checked} panels, 7 alternatives and 2 Equinox versions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pixels", action="store_true", help="compare archive files with Pillow")
    parser.add_argument("--external", type=Path, help="also check 47 local responses with Pillow")
    args = parser.parse_args()
    result = records()
    if args.pixels or args.external:
        verify(*result, args.external)
    print("PASS 36 figures, 81 panel entries, 31 source keys. Four panels unresolved.")


if __name__ == "__main__":
    main()
