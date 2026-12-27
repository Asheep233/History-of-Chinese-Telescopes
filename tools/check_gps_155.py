"""Recheck 155 accessory identities, paired views and the NGC 281 field. No downloads."""
import argparse
from hashlib import sha256
from html import unescape
from itertools import combinations
import json
from math import atan, atan2, degrees, hypot, pi, radians, tan
from pathlib import Path
import re

from check_sky_scale import fit, hipparcos, residuals, spot, tangent
from check_vine import CASES, ROOT, require, rows, tycho

POLE = (13.15, 56.58)
EPOCH = 2021.92
OUTER = {"3659-671-1", "3676-2213-1"}
IMAGES = {"C314p0": "C314", "E314p1": "E314", "E314p2": "E314", "C230g": "C230",
          "ffp1": "ff", "C301g": "C301", "C300g": "C300", "E300p0": "E300", "C353g": "C353"}
TEXT = {
    "C314": ("155GPS", "LOSMANDY", "VIXEN", "3.7", "延长管"),
    "E314": ("155 APO PRO", "LOSMANDY&VIXEN", "binoviewer"),
    "US": ("1240mm", "no Barlow required", "binoviewers", "11.8 kg", "14.8 kg"),
    "UK": ("1240mm", "F/8", "SR-98654", "1150mm", "1420mm"),
    "CAclean": ("SRO-98654", "1240mm", "F/8", "Vixen", "LOSMANDY", "14.8kg"),
    "C230": ("2021", "M63x1", "M48x0.75", "55毫米", "套筒"),
    "ff": ("155APO PRO", "M63X1", "M48X0.75", "55mm", "380g"),
    "ff2023": ("155APO PRO", "M63X1", "M48X0.75", "Back Focus Diagram(55mm)"),
    "UKff": ("SR-25726", "155APO PRO", "380g", "55mm"),
    "C301": ("910毫米", "728毫米", "M53-M48-T2", "M54x0.75", "45mm"),
    "C300": ("1240毫米", "992毫米", "M53-M48-T2", "M54x0.75", "55mm"),
    "E300": ("0.8x Specialist Reducer for 155GPS",),
    "CAred": ("SRO-25688", "M54 surface", "M92", "55mm"),
    "JP": ("155GPS", "1240mm", "992mm", "M92x1", "M54端面", "1100g"),
    "C353": ("后截距可调版",),
}


def records(folder):
    items = rows(CASES / "GPS-155-sources.csv")
    refs = {r["键"]: r for r in items}
    require(len(refs) == len(items) == 30 and refs.keys() == TEXT.keys() | IMAGES.keys() |
            {"a", "b", "readme", "index", "07", "hip"}, "155 inventory")
    paths = {}
    for key, r in refs.items():
        name = r["核对文件"]
        require(re.fullmatch(r"[\w.-]+\.(html|jpg|png|pdf|txt|gz)", name)
                and name not in paths.values() and re.fullmatch("[0-9a-f]{64}", r["SHA256"])
                and r["查阅日"] == "2026-12-27" and r["核对位置"] and r["地址"].startswith("http"), key)
        if folder:
            path = folder / name
            require(path.stat().st_size == int(r["字节"]) and
                    sha256(path.read_bytes()).hexdigest() == r["SHA256"], key)
        paths[key] = name
    prior = {r["档名"]: r for r in rows(ROOT / "review/calculations/field-sources.csv")}
    for key, name in (("C314p0", "CN155_0.jpg"), ("E314p1", "G155_11.png"), ("E300p0", "RGPS_10.jpg")):
        require(prior[name]["SHA256"] == refs[key]["SHA256"] and prior[name]["公开文件"] == refs[key]["地址"]
                and prior[name]["产品入口"] == refs[IMAGES[key]]["地址"], key)
    for r in rows(CASES / "V100-sources.csv"):
        if r["键"] in ("index", "hip", "readme"):
            require(r["SHA256"] == refs[r["键"]]["SHA256"], r["键"])
    require(refs["ff2023"]["地址"].endswith("20230528205703id_/" + refs["ff"]["地址"]), "snapshot")
    guide, = [r for r in rows(ROOT / "research/images/F-e58566967f92.csv") if r["图片编号"] == "T07-F0314"]
    front = ROOT / "originals/images/F-93fb82cd19d0.jpg"
    require(sha256(front.read_bytes()).hexdigest() == guide["SHA256"] and
            guide["来源网页"] == refs["E314"]["地址"], "155 front")
    if folder:
        return refs, {k: folder / n for k, n in paths.items()}
    return refs, None


def product(html):
    tags = re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)
    obj, = [d for d in map(json.loads, tags) if "offers" in d or "hasVariant" in d]
    return obj


def pages(refs, files):
    raw = {}
    for key, phrases in TEXT.items():
        page = files[key].read_text("gb18030" if re.fullmatch(r"C\d+", key) else "utf8")
        plain = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", page, flags=re.I | re.S)
        text = " ".join(unescape(re.sub(r"<[^>]*>", " ", plain)).split())
        require(all(t in text for t in phrases), (key, [t for t in phrases if t not in text]))
        raw[key] = page
    for key, page in IMAGES.items():
        url = refs[key]["地址"]
        require((url.split(".com")[-1] if page.startswith("C") else url) in raw[page], key)
    require(refs["ffp1"]["地址"] in raw["ff2023"], "same drawing URL")
    for key, sku in (("E314", "98654"), ("E300", "25688")):
        require(product(raw[key])["sku"] == sku, key)
    opts = product(raw["ff"])["hasVariant"]
    for model, n, sku in (("130", "43338296721645", "25727"), ("155", "43338296787181", "25726")):
        title = model + "APO PRO"
        obj, = [v for v in opts if v["name"].endswith(" - " + title)]
        require(obj["offers"]["url"].endswith("variant=" + n) and obj["sku"] == sku, model)
        require('"id":' + n + ',"title":"' + title + '"' in raw["ff2023"], model)
    import pymupdf
    for key, window in (("a", "AR (OSC) IR-Cut (Mono)"), ("b", "AR (Mono) IR-Cut (OSC)")):
        with pymupdf.open(files[key]) as doc:
            words = " ".join(doc[7].get_text().split())
            require(all(v in words for v in ("6248*4176", "3.76μm", "28.3mm", window, "17.5mm")), key)


def photos(files):
    from PIL import Image, ImageChops, ImageStat

    def load(key):
        with Image.open(files[key]) as im:
            return im.convert("L")

    cn = load("C314p0")
    en = load("E314p2")
    require(cn.size == (690, 10108) and en.size == (950, 5358), "sheets")
    en = en.resize((690, round(5358 * 690 / 950)), Image.Resampling.LANCZOS)
    for top, end, target in ((6398, 6545, 3.7794), (6850, 6981, 1.4650), (9155, 9513, 1.5151)):
        patch = cn.crop((0, top, 690, end))
        scores = []
        for shift in range(6200, 6235):
            test = en.crop((0, top-shift, 690, end-shift))
            scores.append((ImageStat.Stat(ImageChops.difference(patch, test)).mean[0], shift))
        scores.sort()
        require(scores[0][1] == 6217 and abs(scores[0][0]-target) < .000051
                and scores[1][0]-scores[0][0] > 1, top)
    return cn.crop((0, 1007, 690, 1465))


def separation(a, b):
    """Angle between gnomonic rays (east, north, 1), not a flat distance in degrees."""
    f = 648000 / pi
    x, y = a / f, b / f
    q = x * y.conjugate()
    return degrees(atan2(hypot(abs(x-y), q.imag), 1 + q.real))


def sensor(points, held):
    spans = sorted((separation(points[i], points[j]), i, j) for i, j in combinations(points, 2))
    angle, a, b = spans[-1]
    require(len(spans) == 2211 and {a, b} == OUTER and OUTER <= held
            and abs(angle-1.36297505) < .0000001, "outer pair")
    for diag in (hypot(6248, 4176)*.00376, 28.3):
        limits = [degrees(2*atan(diag/(2*f))) for f in (1240, 992)]
        require(limits[0] < angle < limits[1], "single frame")
    over = [(i, j) for v, i, j in spans if v > limits[0]]
    require(len(over) == 8 and len({k for ij in over for k in ij}) == 6 and
            sum(i in held and j in held for i, j in over) == 1, "other pairs")
    need = 2*1240*tan(radians(angle)/2)
    require(abs(need-29.49901) < .00001 and 1189.59 < 28.3*1240/need < 1189.61, "sensor span")
    print(f"Outer pair {angle:.6f} deg. Model diagonals {limits[0]:.6f}, {limits[1]:.6f} deg.")


def sky(data, files=None):
    ids = [tuple(map(int, r["TYC"].split("-"))) for r in data]
    require(len(data) == 67 and ids == sorted(set(ids)), "67 unique Tycho-2 entries")
    hip_ids = {r["HIP对应"] for r in data if r["HIP对应"]}
    require(hip_ids == {"3942", "4155", "4264", "4237"}, "HIP")
    if files:
        image = photos(files)
        positions = tycho(files, data, ("07",), EPOCH)
        hip = hipparcos(files["hip"], hip_ids, EPOCH)
    field, held, clear, refs, train, test = {}, set(), [], [], [], []
    seeds = set()
    for i, r in enumerate(data):
        key = r["TYC"]
        x, y = int(r["起点x"]), int(r["起点y"])
        p = complex(float(r["光心x_px"]), float(r["光心y_px"]))
        q = complex(float(r["切平面东_arcsec"]), float(r["切平面北_arcsec"]))
        require(r["图位"] == "NGC281" and r["块"] == "07" and 11 < x < 679 and 11 < y < 447
                and abs(p-complex(x, y)) < .961 and (x, y) not in seeds
                and not (x < 238 and y > 368 or x > 460 and y > 427), key)
        seeds.add((x, y))
        if files:
            require(abs(spot(image, x, y, .9)-p) < .00008
                    and abs(tangent(*positions[key], POLE)-q) < .00008, key)
            if r["HIP对应"]:
                ref = tangent(*hip[r["HIP对应"]], POLE)
                require(abs(ref-q) < .09, key)
                refs.append((p, ref))
        field[key] = q
        require(r["分组"] == ("留验" if i % 3 == 1 else "定标"), key)
        if r["分组"] == "留验":
            held.add(key)
            test.append((p, q))
        else:
            train.append((p, q))
        if not r["HIP对应"]:
            clear.append((p, q))
    rms, worst = residuals(test, fit(train))
    require(len(clear) == 63 and len(test) == 22 and abs(rms-.326) < .0005 and worst < 1.04, "test")
    for pairs, expected in ((train, 6.924651), (clear, 6.924954), (train+test, 6.925006)):
        require(abs(abs(fit(pairs)[0])-expected) < .000001, expected)
    if files:
        require(len(refs) == 4 and residuals(refs, fit(clear))[1] < .26, "HIP validation")
    sensor(field, held)
    print(f"PASS NGC 281, 45 + 22 stars, RMS {rms:.3f} px. No accessory or shipment identified.")


def verify(folder=None):
    refs, files = records(folder)
    require(155*8 == 1240 and 1240*.8 == 992 and 155*7*.8 == 868
            and 130*7*.8 == 728 and 3*10*300/60 == 150, "nominal checks")
    if files:
        pages(refs, files)
        print("PASS 30 source files, 1x variant IDs, 0.8x pages, two camera manuals.")
    sky(rows(CASES / "GPS-155-stars.csv"), files)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="files listed in GPS-155-sources.csv")
    verify(parser.parse_args().sources)
