"""Check figure 108 against five profiles. Only --sources uses Pillow."""
import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path
from urllib.parse import urlsplit

from recompute_archive import ROOT, require, rows

FIG = ROOT / "review/figures"
POSTER = ROOT / "originals/images/F-c05703a0b775.webp"
HASH = "c05703a0b77538a385a1450a923eafb63ed9fc29a44e8afdf25e584e604d28c3"
# File, ring rows, end row, threshold, five half-open x windows (front ring first).
FRAMES = {
    "B09": ("poster", 1148, 1196, 1172, 135, ((518, 535), (581, 602), (497, 511), (670, 685), (420, 431))),
    "A1": ("355A.jpg", 9377, 9479, 9433, 193, ((278, 306), (432, 459), (231, 242), (663, 680), (64, 77))),
    "A2": ("355A.jpg", 9771, 9873, 9824, 193, ((278, 306), (432, 459), (231, 242), (646, 665), (61, 77))),
    "B1": ("355B.jpg", 881, 984, 932, 135, ((406, 430), (257, 294), (441, 465), (45, 70), (620, 640))),
    "B2": ("355B.jpg", 8655, 8762, 8715, 135, ((373, 405), (214, 247), (418, 447), (35, 55), (620, 640))),
}


def relative(data):
    front, rear, shade, end, start = data
    require(front != rear, "collapsed ring span")
    u = tuple((x - front) / (rear - front) for x in (shade, end, start))
    require(u[2] < u[0] < 0 < 1 < u[1], "profile order")
    return u


def read(pixels, y0, y1, y, limit, spans, delta=0, offset=0):
    def bounds(j):
        x0, x1 = spans[j]
        if j < 3:
            a, b, pct = y0, y1, 60
        else:
            a, b, pct = y + offset - 2, y + offset + 3, 40
        xs = [x for x in range(x0, x1)
              if 100 * sum(pixels[x, k] < limit + delta for k in range(a, b)) >= pct * (b - a)]
        require(xs, ("empty feature", j, y))
        return min(xs), max(xs)

    bands = [bounds(j) for j in range(5)]
    f, r, s = (sum(band) / 2 for band in bands[:3])
    return (f, r, s, bands[3][int(f < r)], bands[4][int(f > r)])


def readings(note):
    records = {}
    for line in note.splitlines():
        if not line.startswith("| "):
            continue
        key, *fields = (s.strip() for s in line.strip("|").split("|"))
        if key == "视图":
            continue
        require(key in FRAMES and key not in records and len(fields) == 8, key)
        data = tuple(map(float, fields[:5]))
        for x, (lo, hi) in zip(data, FRAMES[key][-1]):
            require(lo <= x < hi and (x * 2).is_integer(), (key, x))
        require([f"{u:.4f}" for u in relative(data)] == fields[5:], (key, "values"))
        records[key] = data
    require(list(records) == list(FRAMES), "profile inventory")
    u = {k: relative(v) for k, v in records.items()}
    for pair, expected in (("A", (0.001, 0.106)), ("B", (0.003, 0.360))):
        dx = [abs(x - y) for x, y in zip(u[pair+"1"], u[pair+"2"])]
        require(tuple(round(x, 3) for x in dx[:2]) == expected, (pair, dx))
    require(all(u["B09"][2] < u[k][2] and abs(u[k][0] - u["B09"][0]) < .02
                for k in ("A1", "A2")), "preview vs drawings")
    return records


def sources(folder, data):
    from PIL import Image
    items = {r["source_id"]: r for r in rows(ROOT / "research/cases/sky-sources.csv")}
    images = {"poster": Image.open(POSTER).convert("L")}
    for k, name in (("SR-355", "355.html"), ("SR-355A", "355A.jpg"), ("SR-355B", "355B.jpg")):
        p, item = folder / name, items[k]
        raw = p.read_bytes()
        require(len(raw) == int(item["bytes"]) and sha256(raw).hexdigest() == item["sha256"], k)
        if k == "SR-355":
            page = raw.decode("gb18030")
        else:
            require('src="' + urlsplit(item["url"]).path + '"' in page, (k, "reference"))
            images[name] = Image.open(p).convert("L")
    for key, (name, *args) in FRAMES.items():
        pixels = images[name].load()
        require(read(pixels, *args) == data[key], (key, "pixels"))
        variants = [relative(read(pixels, *args, d, j)) for d, j in product((-8, 0, 8), (-3, 0, 3))]
        widths = [max(v) - min(v) for v in zip(*variants)]
        require(max(widths) < .014, (key, widths))
        print(key, "range", *(f"{v:.5f}" for v in widths))
    print("PASS manufacturer files, HTML references, 5 profiles x 9 settings")


def main(folder=None):
    plate, = [r for r in rows(FIG / "plates.csv") if r["图号"] == "108"]
    require((plate["PDF页"], plate["对象号"], plate["文件编号"], plate["嵌入比对"],
             plate["署名链接"], plate["权利结论"]) ==
            ("118", "1092", POSTER.stem, "RGB像素一致", "本机地址", "用途待核，未放行"), "plate 108")
    require(sha256(POSTER.read_bytes()).hexdigest() == HASH, "B09")
    data = readings((FIG / "180SAW.md").read_text(encoding="utf-8"))
    if folder:
        sources(folder, data)
    print("PASS figure 108, 25 image coordinates and 15 relative positions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    main(parser.parse_args().sources)
