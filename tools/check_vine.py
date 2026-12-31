"""Check the two editions, five panels and two sky fields behind pp. 16–17."""
import argparse
import gzip
from hashlib import sha256
from html import unescape
from math import cos, radians
from pathlib import Path
import re
from statistics import median

from check_sky_scale import ROOT, fit, hipparcos, require, residuals, rows, spot, tangent

CASES = ROOT / "research/cases"
EARLY = ("v15", "v17")
LATER = ("v18", "v20", "v21", "v26", "vnow")
FIGURES = {"p15a": "15-1", "p15b": "15-2", "p15c": "15-3", "m1": "16-1", "m42": "16-2"}
BLOCKS = ("02", "03", "09")
# Projection origin, JPEG height, scale, test RMS, scale after excluding HIP matches.
FIELDS = {"m1": ((83.63, 22.015), 681, 5.242539, .213, 5.242368),
          "m42": ((83.82, -5.40), 683, 6.017571, .560, 6.018636)}
CHECK_STAR = complex(137.04223, -1835.70671)  # HIP 26241, never used in the fit


def records(folder):
    items = rows(CASES / "V100-sources.csv")
    ref = {r["键"]: r for r in items}
    require(len(items) == len(ref) == 21 and set(ref) ==
            set(EARLY + LATER + BLOCKS) | FIGURES.keys() | {"fc", "pair", "xm1", "readme", "index", "hip"},
            "V100 sources")
    gallery = {r["分幅号"]: r for r in rows(ROOT / "review/figures/panels.csv")}
    prev, = [r for r in rows(CASES / "sky-sources.csv") if r["source_id"] == "P1-VINE"]
    require(prev["sha256"] == ref["vnow"]["SHA256"] and prev["url"] == ref["vnow"]["地址"], "P1-VINE")
    for a, b, same in (("v15", "v17", True), ("v17", "v18", False), ("v18", "v20", True)):
        require((ref[a]["SHA256"] == ref[b]["SHA256"]) == same, (a, b))
    files = {}
    for key, r in ref.items():
        name = r["核对文件"]
        require(re.fullmatch(r"[\w.-]+\.(?:html|gz|jpg|pdf|txt)", name)
                and name not in files.values() and r["地址"].startswith("https://")
                and re.fullmatch("[0-9a-f]{64}", r["SHA256"]) and r["查阅日"] == "2026-12-27", key)
        files[key] = name
        if key in FIGURES:
            plate = gallery[FIGURES[key]]
            require(r["SHA256"] == plate["对照件SHA256"] and r["地址"].endswith(
                "id_/" + plate["原图址"].replace("https://", "http://")), key)
        if folder:
            path = folder / name
            require(path.stat().st_size == int(r["字节"]) and sha256(path.read_bytes()).hexdigest() ==
                    r["SHA256"], key)
    return {k: folder / n for k, n in files.items()} if folder else None


def article(path):
    # These Word exports contain both VML sources and ordinary HTML fallbacks.
    raw = path.read_text(encoding="cp1252")
    parts = re.findall(r"<p\b[^>]*>(.*?)</p\s*>", raw, re.S | re.I)
    text = [" ".join(unescape(re.sub(r"<[^>]*>", "", p)).split()) for p in parts]
    images = re.findall(r'<img\b[^>]+?src="SW100EDPro_files/image(\d+)\.jpg"', raw, re.I)
    vml = re.findall(r'<v:imagedata\b[^>]+?src="SW100EDPro_files/image(\d+)\.jpg"', raw, re.I)
    return text, images, vml


def editions(files):
    common = set()
    for key in EARLY + LATER:
        parts, imgs, vml = article(files[key])
        text = " ".join(parts)
        current = []
        for terms in [("slip", "camera attached"), ("in-focus Airy", "either side"),
                      ("257x", "Copernicus"), ("Jupiter", "Ethos 6mm"), ("Rigel", "2.3"),
                      ("M42", "6mm Ethos")]:
            p, = [p for p in parts if all(t in p for t in terms)]
            current.append(p)
        common.add(tuple(current))
        require("87cm" in text and "~3.5 Kg" in text and "Strehl" not in text, key)
        early = key in EARLY
        require(("FS-102" in text) == early and ("FC-100DL" in text) != early
                and ("Nair Al Saif" in text) != early, key)
        require(imgs[:3] == ["002", "004", "006"] and
                imgs[-2:] == (["036", "038"] if early else ["035", "037"])
                and vml[-2:] == (["035", "037"] if early else ["034", "036"]), key)
        if key in ("v18", "v20"):
            require("Updated by Roger Vine 2018" in text, key)
        for obj, exposure in (("M1 ", "75s"), ("M42 ", "45s")):
            line, = [p for p in parts if p.startswith(obj) and "3200" in p]
            require(exposure in line and ("F9" if obj == "M1 " else "F7.5") in line
                    and ("0.85x" in line) == (not early and obj == "M42 "), key)
    require(len(common) == 1, "six paragraphs changed")
    for key in ("fc", "pair"):
        text = " ".join(article(files[key])[0])
        require("Sky-Watcher AZ4" in text and "FC-100DC and FC-100DL" in text
                and not re.search(r"100\s*ED|ED\s*100", text, re.I), key)
        if key == "fc":
            require(re.search(r"FC-100DL side by side with an FC-100DC", text), key)
    import pymupdf
    with pymupdf.open(files["xm1"]) as doc:
        spec = " ".join(doc[138].get_text().split())
        require("23.6 mm × 15.6 mm" in spec and "4,896 × 3,264" in spec, "X-M1")


def catalog(files, data):
    """The main table is split into blocks of 127000 rows, numbered from 00."""
    ids = {r["HIP对应"] for r in data if r["HIP对应"]}
    hip = hipparcos(files["hip"], ids | {"26241"}, 2014.)
    require(abs(tangent(*hip["26241"], FIELDS["m42"][0])-CHECK_STAR) < .0001, "check star")
    return tycho(files, data, BLOCKS, 2014.), hip


def tycho(files, data, blocks, epoch):
    """Read indexed Tycho-2 positions for the selected epoch and table blocks."""
    with gzip.open(files["index"], "rt", encoding="ascii") as src:
        starts = [int(row[:7]) for row in src]
    require(len(starts) == 9538, "Tycho-2 region index")
    points = {}
    for block in blocks:
        lines = gzip.decompress(files[block].read_bytes()).decode("ascii").splitlines()
        require(len(lines) == 127000, block)
        if block == "09":
            star = lines[86658-1]
            require(star.startswith("4778 01401 1|X|") and not star[15:56].replace("|", "").strip()
                    and star[142:148].strip() == "26241", "X flag")
        for row in data:
            if row["块"] != block:
                continue
            i = int(row["块内行"])
            require(1 <= i <= len(lines), i)
            r = lines[i-1]
            region, obj, component = map(int, r[:12].split())
            key = f"{region}-{obj}-{component}"
            require(key == row["TYC"] and starts[region-1] <= int(block)*127000+i < starts[region]
                    and r[13] == " " and r[142:148].strip() == row["HIP对应"] and float(r[123:129]) <= 11.5,
                    key)
            a, b = float(r[15:27]), float(r[28:40])
            years = (epoch-2000.) / 3600000
            points[key] = (a + float(r[41:48])*years/cos(radians(b)), b + float(r[49:56])*years)
    require(len(points) == len(data), "catalog coverage")
    return points


def field(key, data, stars, image):
    pole, height, scale, rms, other = FIELDS[key]
    records = [r for r in data if r["图位"] == FIGURES[key]]
    ids = [tuple(map(int, r["TYC"].split("-"))) for r in records]
    require(len(records) == 62 and ids == sorted(set(ids)), key)
    train, test, pairs, clear, common = [], [], [], [], []
    for i, row in enumerate(records):
        name = row["TYC"]
        x, y = int(row["起点x"]), int(row["起点y"])
        p = complex(float(row["光心x_px"]), float(row["光心y_px"]))
        target = complex(float(row["切平面东_arcsec"]), float(row["切平面北_arcsec"]))
        require(11 < x < 1011 and 11 < y < height-11 and abs(p-complex(x, y)) < .961, name)
        if image is not None:
            require(image.size == (1022, height) and abs(spot(image, x, y, .9)-p) < .00008, name)
        if stars:
            ty, hip = stars
            require(abs(tangent(*ty[name], pole)-target) < .00008, name)
            if row["HIP对应"]:
                ref = tangent(*hip[row["HIP对应"]], pole)
                require(abs(ref-target) < .09, name)
                common.append((p, ref))
        if not row["HIP对应"]:
            clear.append((p, target))
        held = i % 3 == 1
        require(row["分组"] == ("留验" if held else "定标"), name)
        (test if held else train).append((p, target))
        pairs.append((p, target))
    solved = fit(pairs)
    err, worst = residuals(test, fit(train))
    require(len(train) == 41 and len(test) == 21 and abs(err-rms) < .0005 and worst < 1.4, key)
    require(len(clear) == (59 if key == "m1" else 55) and abs(abs(fit(clear)[0])-other) < 1e-6, key)
    if stars:
        require(residuals(common, fit(clear))[1] < 1.41, "HIP check "+key)
    require(abs(abs(solved[0])-scale) < 1e-6, key)
    print(f"{key} 41 + 21, RMS {err:.3f} px, scale {abs(solved[0]):.6f} arcsec/px")
    return solved


def patch(path, x, y, centre, rings, expected):
    """Simple color differences in the distributed JPEG, not calibrated fluxes."""
    from PIL import Image
    with Image.open(path) as im:
        px = im.convert("RGB").load()
        window = [(complex(u, v), px[u, v]) for u in range(x-36, x+37) for v in range(y-36, y+37)]
        core = [p for p, rgb in window if abs(p-centre) < 9 and min(rgb) >= 200]
        require(core and abs(sum(core)/len(core)-centre) < .5, path)
        values = [median(b-g for p, (_, g, b) in window if lo <= abs(p-centre) < hi)
                  for lo, hi in rings]
        require(values == expected, (path, values))


def verify(folder):
    files = records(folder)
    data = rows(CASES / "V100-stars.csv")
    require(len(data) == len({r["TYC"] for r in data}) == 124
            and all(r["HIP对应"] != "26241" for r in data), "star selection")
    stars, pixels = None, {}
    if files:
        from PIL import Image
        editions(files)
        stars = catalog(files, data)
        for key in FIELDS:
            with Image.open(files[key]) as im:
                pixels[key] = im.convert("L")
        patch(files["m42"], 385, 531, 385.01+530.70j, [(4, 8), (30, 36)], [53.5, 4])
        patch(ROOT / "originals/images/F-26c346d8c4e2.jpg", 985, 257, 985+256.8j,
              [(2, 4), (15, 18)], [48.5, 3])
    a, b = [field(key, data, stars, pixels.get(key)) for key in FIELDS]
    point = (CHECK_STAR-b[1])/b[0]
    require(abs(point-(385.01+530.70j)) < .01 and abs(abs(a[0]/b[0])-.871205) < 1e-6, "two fields")
    require(abs(9*.85-7.65) < 1e-12 and round(900/3.5) == 257 and 900/6 == 150,
            "nominal values")
    print("PASS 124 stars, two fields, HIP 26241 excluded from the fit, 21 source records.")
    if files:
        print("PASS article variants, 5 image hashes, Tycho-2, Hipparcos, camera manual and JPEG samples.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="local files named in V100-sources.csv")
    verify(parser.parse_args().sources)
