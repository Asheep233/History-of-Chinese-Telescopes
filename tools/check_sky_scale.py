"""Recompute the four 70SA JPEG scales and the comet comparison. No network or writes."""
import argparse
from datetime import datetime, timedelta
import csv
import gzip
from hashlib import sha256
from math import cos, exp, hypot, pi, radians, sin, sqrt
from pathlib import Path
from statistics import median

from check_addenda import ROOT, require, rows
from check_catalog_proofs import gallery_check


TABLE = ROOT / "research/cases/L07-sky.csv"
# Name, image size, tangent point (deg), spot width, matches, scale, held-out radial RMS.
FIELDS = (
    ("J1", 5472, 3648, (302.78, 37.48), 1.65, 72, 3.838534, 0.845),
    ("J2", 2026, 1344, (270.83, -23.78), 1.42, 19, 6.861925, 0.759),
    ("J3", 2026, 1344, (327.04, 47.56), 1.26, 31, 6.861772, 0.504),
    ("J4", 1013, 672, (76.29, 35.15), 0.88, 13, 13.727505, 0.328),
)
# JPL Horizons #54, geocentre, ICRF, 2014 July UT. Last column in tangent-plane arcsec.
TRACK = (
    ("22 18:00", 80.732253799, 30.401814414, 20495.9),
    ("27 03:00", 78.646390728, 33.243905789, 8367.2),
    ("29 18:00", 77.222536118, 35.177813008, 209.1),
    ("29 19:20", 77.190515010, 35.220900860, 27.7),
    ("29 19:30", 77.186506204, 35.226293509, 5.1),
    ("29 19:40", 77.182496023, 35.231687643, 17.9),
    ("29 21:00", 77.150364934, 35.274894212, 199.8),
)
HEAD = complex(526.1, 144.5)


def tangent(ra, dec, pole):
    """Gnomonic coordinates in arcsec on the east-north plane."""
    a, b = radians(ra - pole[0]), radians(dec)
    b0 = radians(pole[1])
    den = sin(b0)*sin(b) + cos(b0)*cos(b)*cos(a)
    require(den > 0, "behind tangent plane")
    return (648000/pi) * complex(cos(b)*sin(a), cos(b0)*sin(b) - sin(b0)*cos(b)*cos(a)) / den


def hipparcos(path, ids, epoch=2014.57):
    """The HEASARC RA_Deg and Dec_Deg columns refer to J1991.25."""
    columns, stars = [], {}
    with gzip.open(path, "rt", encoding="latin-1") as f:
        for line in f:
            if line.startswith("field["):
                columns.append(line.split("[", 1)[1].split("]", 1)[0])
            if line.strip() == "<DATA>":
                break
        fields = ["hip_number", "ra_deg", "dec_deg", "pm_ra", "pm_dec"]
        idx = [columns.index(k) for k in fields]
        for line in f:
            if line.strip() == "<END>":
                break
            parts = line.split("|", max(idx)+1)
            key = parts[idx[0]]
            if ids is None and not all(parts[i].strip() for i in idx):
                continue
            if ids is None or key in ids:
                require(key not in stars, "duplicate HIP")
                a, b, ma, mb = (float(parts[i]) for i in idx[1:])
                dt = (epoch-1991.25)/3600000
                stars[key] = (a + ma*dt/cos(radians(b)), b + mb*dt)
    require(ids is None or stars.keys() == ids, "missing reference stars")
    return stars


def spot(image, u, v, width):
    """Integer pixel centres, top left origin. Local sky outside the inner radius."""
    r = round(width*6)
    px = image.load()
    values = [(complex(x, y), hypot(x-u, y-v), px[x, y])
              for x in range(u-r, u+r+1) for y in range(v-r, v+r+1)]
    sky = median(t for _, rho, t in values if rho > r-1)
    weighted = [(p, max(t-sky, 0)*exp(-0.5*(rho/(2.45*width))**2))
                for p, rho, t in values if rho <= r]
    return sum(p*w for p, w in weighted)/sum(w for _, w in weighted)


def head_check(folder):
    from PIL import Image
    with Image.open(folder / "J4.jpg") as im:
        px = im.convert("RGB").load()
        for threshold, count in ((235, 63), (248, 37), (251, 22)):
            head = [complex(x, y) for x in range(505, 542) for y in range(128, 165)
                    if hypot(x-523, y-146) < 18 and min(px[x, y]) >= threshold]
            require(len(head) == count and abs(sum(head)/count - HEAD) < .25, threshold)


def fit(pairs):
    """Least-squares similarity mapping a pixel to its tangent-plane position."""
    n = len(pairs)
    x0 = sum(x for x, _ in pairs)/n
    y0 = sum(y for _, y in pairs)/n
    power = sum(abs(x-x0)**2 for x, _ in pairs)
    require(n >= 3 and power > 0, "degenerate fit")
    slope = sum((x-x0).conjugate()*(y-y0) for x, y in pairs)/power
    return slope, y0-slope*x0


def residuals(pairs, transform):
    slope, intercept = transform
    distances = [abs((y-intercept)/slope-x) for x, y in pairs]
    return sqrt(sum(v*v for v in distances)/len(distances)), max(distances)


def field(meta, records, stars, image):
    key, w, h, pole, width, n, scale, sigma = meta
    records = [r for r in records if r["发布图"] == key]
    ids = [int(r["HIP"]) for r in records]
    require(len(ids) == n and ids == sorted(set(ids)), key)
    centre = complex((w-1)/2, (h-1)/2)
    pairs, train, test = [], [], []
    for i, row in enumerate(records):
        hip = row["HIP"]
        x, y = int(row["起点x"]), int(row["起点y"])
        pt = complex(float(row["光心x_px"]), float(row["光心y_px"]))
        target = complex(float(row["切平面东_arcsec"]), float(row["切平面北_arcsec"]))
        require(10 < x < w-11 and 10 < y < h-11 and
                abs(pt.real - x) < 1 and abs(pt.imag - y) < 1, hip)
        if image is not None:
            q = spot(image, x, y, width)
            require(abs(q-pt) < .0008, "centroid "+hip)
        if stars is not None:
            q = tangent(*stars[hip], pole)
            require(abs(q-target) <= .0071, "sky "+hip)
        held = i % 3 == 1
        require(row["分组"] == ("留验" if held else "定标"), hip)
        pair = pt-centre, target
        pairs.append(pair)
        (test if held else train).append(pair)
    rms, worst = residuals(test, fit(train))
    full = fit(pairs)
    require(abs(rms-sigma) <= .00051 and worst < 2, key+" held-out residuals")
    require(abs(abs(full[0])-scale) < .000001, "scale "+key)
    print(f"{key} {n-len(test)}+{len(test)} stars, held-out RMS {rms:.3f} px, "
          f"all-star scale {abs(full[0]):.6f} arcsec/px")
    return full[0], full[1] - full[0]*centre


def ephemeris(path):
    text = path.read_text(encoding="utf-8")
    for marker in ("Jacques (C/2014 E2)", "JPL#54", "GEOCENTRIC", "R.A.___(ICRF)", "DEC____(ICRF)"):
        require(marker in text, marker)
    data = text.split("$$SOE", 1)[1].split("$$EOE", 1)[0].strip()
    coords = [(r[0].strip(), (float(r[3]), float(r[4]))) for r in csv.reader(data.splitlines())]
    require(len(coords) == len(dict(coords)), "repeated time")
    return dict(coords)


def grid(start, step, n):
    # Horizons uses English month names even on non-English installations.
    months = ("Jul", "Aug")
    expected = set()
    for i in range(n):
        d = start + timedelta(minutes=i*step)
        expected.add(f"2014-{months[d.month-7]}-{d.day:02d} {d.hour:02d}:{d.minute:02d}")
    return expected


def manuals(folder):
    import pymupdf as fitz

    note = (TABLE.parent / "L07-fields.md").read_text("utf-8")
    for filename in ("Q8en.pdf", "Q8te.pdf", "Q8zh.pdf", "Q8src.pdf"):
        digest = sha256((folder / filename).read_bytes()).hexdigest()
        require(any(line.startswith("|"+filename+"|") and digest in line
                    for line in note.splitlines()), filename)
    with fitz.open(folder / "Q8en.pdf") as a, fitz.open(folder / "Q8te.pdf") as b:
        require(len(a) == len(b) == 22, "English sheets")
        for x, y in zip(a, b, strict=True):
            require(x.get_text() == y.get_text() and
                    x.get_pixmap().samples == y.get_pixmap().samples, x.number+1)
        color = " ".join(a[16].get_text().split())
        guide = " ".join(a[21].get_text().split())
        require("2x2,4x4" in color and "grayscale" in color and "1x1" in color, "colour")
        require("False BIN11" in guide and "2*2" in guide and "zoomed in" in guide, "guider")
    with fitz.open(folder / "Q8zh.pdf") as book:
        require(len(book) == 4 and "均返回单色图像" in book[2].get_text()
                and "False BIN11" in book[3].get_text(), "Chinese sheets")
    with fitz.open(folder / "Q8src.pdf") as doc:
        spec = " ".join(doc[0].get_text().split())
        for label, w, h in [("effective", 3040, 2024), ("active", 3032, 2016),
                            ("recommended recording", 3000, 2000)]:
            require(f"{label} pixels: {w} (H) × {h} (V)" in spec, label)
    print("PASS Four local PDFs, 22 pairs of page renders and three sensor areas.")


def verify(args):
    if args.manuals:
        manuals(args.manuals)
    records = rows(TABLE)
    ids = {r["HIP"] for r in records}
    require(len(ids) == len(records) == 135, "comparison stars")
    stars = hipparcos(args.hip, ids) if args.hip else None
    if args.gallery:
        from PIL import Image
        gallery_check(args.gallery)
        head_check(args.gallery)
    fitted = {}
    for meta in FIELDS:
        key = meta[0]
        image = None
        if args.gallery:
            with Image.open(args.gallery / (key+".jpg")) as f:
                image = f.convert("L")
        fitted[key] = field(meta, records, stars, image)
    planet = {}
    for path in args.horizons or []:
        data = ephemeris(path)
        require(all(planet.get(k, v) == v for k, v in data.items()), "overlap")
        planet.update(data)
    if args.horizons:
        require(planet.keys() == (grid(datetime(2014, 7, 18), 180, 113) |
                                  grid(datetime(2014, 7, 29, 18), 10, 31)), "ephemeris grid")
    slope, offset = fitted["J4"]
    obj = slope*HEAD+offset
    for date, ra, dec, diff in TRACK:
        if args.horizons:
            require(planet["2014-Jul-"+date] == (ra, dec), date)
        sep = abs(tangent(ra, dec, FIELDS[3][3])-obj)
        require(abs(sep-diff) < .051, date)
    if args.horizons:
        pos = {stamp: abs(tangent(*point, FIELDS[3][3])-obj) for stamp, point in planet.items()}
        require(min(pos, key=pos.get) == "2014-Jul-29 19:30", "nearest sample")
    edits = {r["提案号"]: r["提议文字"] for r in rows(ROOT / "review/screening/science-extra.csv")}
    for key in ("J1", "J2", "J3"):
        require(f"{abs(fitted[key][0]):.2f}角秒" in edits["CAM-002"], key+" reading")
    require("3032×2016个工作像元" in edits["CAM-003"], "active pixels")
    print("PASS 135 matches, 44 internal holdouts and 7 ephemeris checks. No exposure time inferred.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gallery", type=Path, help="folder of J1.jpg through J4.jpg")
    parser.add_argument("--hip", type=Path, help="HEASARC Hipparcos .tdat.gz")
    parser.add_argument("--horizons", nargs="+", type=Path, help="two Horizons text responses")
    parser.add_argument("--manuals", type=Path, help="four PDFs named in L07-fields.md")
    verify(parser.parse_args())
