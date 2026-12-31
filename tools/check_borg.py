"""Read two focus charts without inferring individual FITS measurements.

Standard library by default. --sources also checks the captured posts, all
three pairs of copies, axes, coloured traces, plotted points and manuals.
"""
import argparse
from hashlib import sha256
from io import BytesIO
from math import hypot, sqrt
from pathlib import Path
from statistics import mean

from check_forum_versions import ROOT, article, read, require, visible

HERE = ROOT / "review/calculations"


def fit(pairs):
    tx, fy = zip(*pairs)
    t, f = mean(tx), mean(fy)
    ss = sum((x-t)**2 for x in tx)
    slope = sum((x-t)*(y-f) for x, y in pairs) / ss
    offset = f - slope*t
    res = [y - offset - slope*x for x, y in pairs]
    rss = sum(d*d for d in res)
    s = sqrt(rss / (len(pairs)-2))
    return slope, offset, 1 - rss/sum((y-f)**2 for y in fy), s, s/sqrt(ss), res


def first(u, v):
    return (u-924.5)/31, 6200 + (809.5-v)/0.6


def second(u, v):
    return (u+0.5-100)*35/620-25, 6050 + (540-v-0.5)/1.2


def delta(u, v):
    x, y = second(u, v)
    return y - 6342 - 10.4*x


def numbers(rows):
    require([(r["图"], r["序"]) for r in rows] ==
            [(k, str(i+1)) for k, n in (("甲", 20), ("乙", 4)) for i in range(n)], "point order")
    a = [(float(r["横像素"]), float(r["纵像素"])) for r in rows[:20]]
    b = [(int(r["横像素"]), int(r["纵像素"])) for r in rows[20:]]
    require(a == sorted(a) and len(set(a)) == 20 and
            b == [(112, 514), (635, 122), (445, 308), (568, 230)], "coordinates")
    pts = [first(*p) for p in a]
    x, y = zip(*pts)
    slope, offset, r2, s, se, res = fit(pts)
    require(round(max(x)-min(x), 4) == 25.3968 and round((max(y)-min(y))*1.2, 1) == 1064.6, "range")
    require([round(z, 5) for z in (slope, offset, r2, s, se)] ==
            [36.16823, 7160.36568, 0.98804, 30.29981, 0.93786], "OLS")
    require(sum(abs(d) <= 16 for d in res) == 8 and s > 16 and round(16/1.9, 1) == 8.4, "half CFZ")
    leave = [fit(pts[:i]+pts[i+1:])[0] for i in range(len(pts))]
    require((round(min(leave), 3), round(max(leave), 3)) == (36.008, 36.611), "leave one out")
    mid = mean(x)
    stress = []
    for sign in (-1, 1):
        shifted = []
        for (u, v), temp in zip(a, x):
            d = sign if temp > mid else -sign
            shifted.append(first(u+d, v+d))
        stress.append(round(fit(shifted)[0], 3))
    require(stress == [36.474, 35.863], "opposed one-pixel shifts")
    require(round(second(*b[1])[0]-second(*b[0])[0], 2) == 29.52 and
            [round(delta(*p), 2) for p in b[2:]] == [-41.93, -49.14], "second chart")
    print(f"A {slope:.3f} steps/K, R2 {r2:.5f}, residual s {s:.2f} steps, slope SE {se:.3f} steps/K")
    return a, b


def records(folder):
    pages = read(HERE / "Borg-sources.csv")
    require([r["证据键"] for r in pages] == ["BF"+str(i) for i in range(1, 10)], "source ids")
    url, hashes, data = {}, {}, {}
    for i, r in enumerate(pages, 1):
        name, url[i], hashes[i] = r["核验文件名"], r["网址"], r["SHA256"]
        require(Path(name).name == name and int(r["字节"]) > 0 and len(bytes.fromhex(hashes[i])) == 32
                and r["原件定位"] and url[i].startswith("https://"), name)
        if folder:
            b = (folder / name).read_bytes()
            require(str(len(b)) == r["字节"] and sha256(b).hexdigest() == hashes[i], name)
            data[i] = b
    require(len(set(hashes.values())) == 6 and url[3] == url[2][:-4]+"_thumb.png", "source identity")
    for i, stamp in [(4, "20210526133112"), (6, "20210526133112"), (8, "20241119205515")]:
        require(url[i] == f"https://web.archive.org/web/{stamp}id_/"+url[i-1] and
                hashes[i] == hashes[i-1] and pages[i-1]["字节"] == pages[i-2]["字节"], i)
    require("/20210526133113id_/" in url[1] and "/topic/665283-" in url[1]
            and all("FC-100DZ" in url[k] for k in (7, 9)), "thread and manuals")
    return url, data


def posts(url, data):
    raw = data[1].decode("utf8")
    ids = {1: "9441773", 8: "9442592", 9: "9442602", 11: "9442617", 13: "9443191"}
    fragments = {1: ("nearly 1000", "650 mm", "488 mm", "1050 mm", "1.2 microns", "20 pairs",
                     "more than 25 C", "TCF-Si", "Luminance only", "slippage", "f=8.4",
                     "more than 30 Celsius", "65 of the 67", "report.pdf"),
                 8: ("physical movement",), 9: ("dn/dT", "dispersion"),
                 11: ("refractive index", "outside of the dew shield"),
                 13: ("radiative environment",)}
    for k, uid in ids.items():
        body = article(raw, str(k), uid, "2019-06-18" if k == 1 else "2019-06-19")
        text = visible(body)
        require(all(w in text for w in fragments[k]), uid)
        if k == 1:
            require(all(url[j] in body for j in (2, 3, 5)) and all(w in body for w in
                    ("attach-url-1284852-", "attach-url-1284855-", "attach_id=1284864")), "post links")


def manuals(data):
    import pymupdf
    for k, refs in [(7, {22: ("atleast30minutes", "refocusimageswithevery3degreesC")}),
                    (9, {10: ("使用する30分前",), 19: ("30分以上", "星像が落ち着いて", "3℃以上", "合わせ直し")})]:
        with pymupdf.open(stream=data[k], filetype="pdf") as doc:
            for page, needles in refs.items():
                s = "".join(doc[page-1].get_text().split())
                require(all(t in s for t in needles), (k, page))


def frame(image, left, right, top, bottom):
    pix = image.load()
    for y in (top, bottom):
        require(all(max(pix[x, y]) < 175 for x in range(left, right)), ("axis y", y))
    for x in (left, right):
        require(all(max(pix[x, y]) < 175 for y in range(top, bottom)), ("axis x", x))


def colours(im, high, low):
    pix = im.load()
    red, blue = [], []
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = pix[x, y]
            if g < low:
                if r > high and b < low:
                    red.append((x, y))
                if b > high and r < low:
                    blue.append((x, y))
    return red, blue


def blue_dots(im, a):
    red, blue = colours(im, 170, 55)
    trace = [first(x, y) for x, y in red if y < 690 or x < 290]
    require(len(trace) == 5545 and round(fit(trace)[0], 3) == 36.165, "red line")
    counts = [0]*len(a)
    for x, y in blue:
        if 150 < x < 1080 and 180 < y < 810:
            d, i = min((hypot(x-u, y-v), j) for j, (u, v) in enumerate(a))
            require(d < 5.7, "unassigned blue pixel")
            counts[i] += 1
    require(min(counts) >= 28, "blue coverage")
    pix = im.load()
    for u, v in a:
        dark = sum(1 for y in range(round(v)-7, round(v)+8) for x in range(round(u)-7, round(u)+8)
                   if max(pix[x, y]) < 120 and 5 < hypot(x-u, y-v) < 6.8)
        require(dark >= 15, ("dark rim", u, v))


def red_dots(im, b):
    for high, low, tail, count in [(128, 96, 91, 45), (170, 55, 90, 45), (236, 10, 74, 37)]:
        red, blue = colours(im, high, low)
        beta, intercept = fit([second(*p) for p in blue])[:2]
        require(10.403 < beta < 10.404 and 6342.38 < intercept < 6342.40, "blue line")
        xx = [x for x, _ in red]
        require((min(xx), max(xx)) == (109, 638) and (max(xx)-min(xx)+1)*35/619 < 30, "red extent")
        outside = {p for p in red if abs(delta(*p)) > 69.3/2}
        require(len(outside) == tail, ("red pixels", high))
        for i, (u, v) in enumerate(b):
            near = {(x, y) for x, y in red if hypot(x-u, y-v) < 5}
            require(near, ("red support", i))
            if i >= 2:
                require(len(near) == count and near <= outside, ("outlier", high, i))
    # Check both edges on columns away from red clusters. Use the darkest
    # red-channel sample adjacent to the flat interior colour on each side.
    pix = im.load()
    widths = []
    for left, right in ((196, 344), (493, 558), (580, 625)):
        for x in range(left, right):
            interior = [y for y in range(70, 530) if pix[x, y] == (213, 235, 242)]
            lo, hi = min(interior), max(interior)
            upper = min(range(lo-4, lo), key=lambda y: pix[x, y][0])
            lower = min(range(hi+1, hi+5), key=lambda y: pix[x, y][0])
            widths.append(lower-upper)
    require(len(widths) == 258 and set(widths) == {82, 83} and round(mean(widths), 2) == 82.54, "band width")


def charts(data, a, b):
    from PIL import Image, ImageChops, ImageStat
    first_im, thumb, second_im = (Image.open(BytesIO(data[i])).convert("RGB") for i in (2, 3, 5))
    require((first_im.size, thumb.size, second_im.size) == ((1200, 900), (800, 601), (800, 600)), "plots")
    small = first_im.resize(thumb.size, Image.Resampling.LANCZOS)
    dif = ImageStat.Stat(ImageChops.difference(small, thumb)).mean
    require(max(dif) < 1.6, "thumbnail alignment")
    frame(first_im, 150, 1080, 90, 810)
    frame(second_im, 100, 720, 60, 540)
    blue_dots(first_im, a)
    red_dots(second_im, b)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="verify local files listed in Borg-sources.csv")
    args = parser.parse_args()
    urls, files = records(args.sources)
    one, two = numbers(read(HERE / "Borg-points.csv"))
    if args.sources:
        posts(urls, files)
        manuals(files)
        charts(files, one, two)
        print("PASS 5 posts, 2 plots, 258 band sections, 3 matching pairs, 2 manual languages")
    print("PASS Borg 20 approximate centres and 4 landmarks, no recovery of 67 raw observations")
