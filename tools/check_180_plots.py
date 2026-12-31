"""Compare the printed 180 mm plots. No wavelength or ray coordinates inferred."""
import argparse
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path

from recompute_archive import ROOT, require, rows

CASES = ROOT / "research/cases"
FIG = ROOT / "review/figures"
COLS = ("M和", "M矩", "R和", "R矩")
STATS = ("行差px", "试算最小px", "试算最大px")
GRIDS = {
    "old": ((220, 486, 751), (171, 490), 19),
    "pro": ((220, 486, 751), (171, 490), 19),
    "saw": ((165, 323, 482), (8110, 8300), 12),
    "plate": ((866, 1015, 1165), (96, 275), 11),
}


def locations():
    for key, (xs, ys, h) in GRIDS.items():
        for i, (y, x) in enumerate(product(ys, xs), 1):
            yield key, i, x, y, h
    yield "inset", 1, 206, 4797, 27
    yield "inset", 5, 496, 4793, 27


def files():
    src = {r["source_id"]: r for r in rows(CASES / "sky-sources.csv")}
    for key, name in (("SR-355", "355.html"), ("SR-355A", "355A.jpg"), ("SR-PRO-G", "180dian.jpg")):
        yield name, src[key]["sha256"]
    yield "blog.html", "6dc8e19a3423295bc1e543185f6556ffdd61bb216a59497b057e0795b8b43535"
    yield "180tu.jpg", "7124d7b2271d3f1adc1e0c6bf1d56181151349fa481ed16aa0bed3370f5ba0cb"


def archive():
    index = rows(ROOT / "research/images/F-7cbcc9916736.csv")
    post, = [r for r in index if r["网页键"] == "AN12"]
    b = (ROOT / "originals/research/F-be03b77f9a0d.txt").read_bytes()
    require(sha256(b).hexdigest() == post["SHA256"] and "thread-819824-" in post["网址"], "AN12")
    lead = b.decode("utf8").split("postmessage_5067179", 1)[1].split("postmessage_5067181", 1)[0]
    require(all(x in lead for x in ("1032123", "1032124", "180F5.6点列图 拷贝.jpg", "1.08 MB",
                                    "2023-11-9 15:28", "摄影F/5.6", "专用减焦平场镜", "55mm")), "lead")
    plate, = [r for r in rows(FIG / "plates.csv") if r["图号"] == "95"]
    panels = [r for r in rows(FIG / "panels.csv") if r["图号"] == "95"]
    require([p["另件号"] for p in panels] == ["T07-F0120", "T07-F0121"], "two panels")
    hashes = [plate["提取字节SHA256"]] + [p["对照件SHA256"] for p in panels]
    paths = [ROOT / "originals/images" / f"F-{d[:12]}.jpg" for d in hashes]
    require([sha256(p.read_bytes()).hexdigest() for p in paths] == hashes, "archive")
    require(len(set(hashes + list(dict(files()).values()))) == 8, "distinct files")
    return paths, panels


def moments(im, x, y, h, level=25, strict=False):
    """Integer zeroth and first moments. Positive offsets point down the page."""
    require(h <= x < im.width-h and h <= y < im.height-h, "outside image")
    pixels = im.load()
    sm = ym = sr = yr = 0
    for j in range(-h, h+1):
        for i in range(-h, h+1):
            r, g, b = pixels[x+i, y+j]
            m = max(0, min(r, b)-g-level)
            w = max(0, r-(max(g, b) if strict else b)-level)
            sm += m
            ym += j*m
            sr += w
            yr += j*w
    return sm, ym, sr, yr


def delta(sm, ym, sr, yr):
    require(sm > 0 and sr > 0, "missing colour")
    return ym / sm - yr / sr


def check(data, images=None):
    fields = rows(CASES / "SR-spot.csv")
    limits = []
    for p in fields:
        r = float(p["pro_rms_radius_um"])
        require(r == float(p["saw_rms_radius_um"]), p["position"])
        limits.append(sqrt(2*r*.001))
    require([round(v, 4) for v in limits] == [.0618, .0656, .071, .0762, .0781, .0806], "rounding")
    require(len(data) == 26 and len(fields) == 6, "chart size")
    for row, (k, i, x, y, h) in zip(data, locations()):
        require(row["图件"] == k and float(row["像高mm"]) == float(fields[i-1]["pro_ima_mm"])
                and tuple(int(row[f]) for f in ("格", "x", "y", "半宽")) == (i, x, y, h), (k, i))
        stats = tuple(int(row[f]) for f in COLS)
        sm, ym, sr, yr = stats
        require(0 < sm <= (2*h+1)**2*230 and 0 <= sr <= (2*h+1)**2*230
                and abs(ym) <= h*sm and abs(yr) <= h*sr, (k, i, "moments"))
        im = (images or {}).get(k)
        if im:
            require(stats == moments(im, x, y, h), (k, i, "pixels"))
        if i < 4:
            require(not any(row[f] for f in STATS), (k, i, "omit inner fields"))
            continue
        gap, lo, hi = [float(row[f]) for f in STATS]
        require(abs(delta(*stats)-gap) <= .000501 and -2*(h+2) <= lo <= gap <= hi <= 2*(h+2)
                and (lo > 0 if k in ("saw", "inset") else hi < 0), (k, i, "direction"))
        if im:
            values = [delta(*moments(im, x, y, h+n, t, strict))
                      for n, t, strict in product((-2, 0, 2), (15, 25, 40), (False, True))]
            require(abs(min(values)-lo) <= .000501 and abs(max(values)-hi) <= .000501, (k, i, "range"))
    print("PASS 26 windows, 13 outer comparisons. Pixel sources:", sorted(images or {}))


def images(paths, panels, folder):
    from PIL import Image, ImageChops, ImageStat

    def load(path):
        with Image.open(path) as im:
            return im.convert("RGB")

    plate, left, old = map(load, paths)
    out = {"plate": plate, "old": old}
    if folder:
        for name, digest in files():
            require(sha256((folder / name).read_bytes()).hexdigest() == digest, name)
        blog = (folder / "blog.html").read_text("utf-8")
        require(all(p["原图址"] in blog for p in panels), "blog images")
        require("20261217092752855285.jpg" in (folder / "355.html").read_text("gb18030"), "355")
        out["saw"] = out["inset"] = load(folder / "355A.jpg")
        out["pro"] = load(folder / "180dian.jpg")
        for a, b, expected in ((left, load(folder / "180tu.jpg"), 1.88323), (old, out["pro"], .44614)):
            require(a.size == b.size == (1080, 820), "same size")
            mae = sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3
            require(abs(mae-expected) <= .0000051, ("same coordinates", mae))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pixels", action="store_true", help="Pillow, archived panels")
    parser.add_argument("--sources", type=Path, help="Pillow, plus five public files (see SR-180.md)")
    args = parser.parse_args()
    paths, panels = archive()
    files_read = images(paths, panels, args.sources) if args.pixels or args.sources else None
    check(rows(CASES / "SR-180-colours.csv"), files_read)
