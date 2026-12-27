"""Compare the GPS 130 plate photograph, drawing and region-specific descriptions."""
import argparse
from hashlib import sha256
from html import unescape
from pathlib import Path
import re
from statistics import median

from check_sky_scale import ROOT, fit, require, rows

CASES = ROOT / "research/cases"
ENGLISH = "450 mm-long plate"
LABELS = {
    "CN": ("130GPS F/7", "v2023", "130APO PRO", "Losmandy", "450毫米"),
    "EN": (ENGLISH, "compatible with Losmandy"),
    "EN102": ("narrow dovetail plate",),
    "EN155": ("two dovetail plates", "LOSMANDY&VIXEN"),
    "CEN": ("SRO-98639", ENGLISH, "Losmandy", "Vixen-compatible dovetail", "Vixen and Arca",
            "212mm Minimum Length 8000mm", "11kg", "2.3kg"),
    "CFR": ("SRO-98639", "450 mm", "Losmandy", "standard compatible Vixen", "Vixen et Arca",
            "212mm Longueur minimale 800mm", "11kg", "2,3kg"),
    "UK": ("130GPS-98639", "450mm-long Losmandy-compatible", "Vixen style dovetail"),
    "US": ("SKU: SR130GPS", "Losmandy-compatible, 450mm", "Vixen & Arca", "212mm", "800mm",
           "(11 kg)", "(2.3 kg)", "(13.3 kg)"),
    "RU": ("09808-98639-R", "Losmandy длиной 450", "Комплект поставки", "без учёта редуктора"),
}


def inventory(folder):
    items = rows(CASES / "GPS-130-sources.csv")
    rec = {r["键"]: r for r in items}
    require(len(rec) == len(items) == 15 and set(rec) == LABELS.keys() | {
        "UK0", "CN315", "BW", "BP", "CW", "CP"}, "GPS sources")
    earlier = (ROOT / "review/decisions/priority-options.md").read_text("utf-8")
    for k, name in (("UK0", "flo130.html"), ("CN315", "GPS130I0.jpg")):
        require(f"|{name}|{rec[k]['字节']}|\x60{rec[k]['SHA256']}\x60|" in earlier, name)
    require(rec["UK0"]["地址"] == rec["UK"]["地址"] and rec["UK0"]["SHA256"] != rec["UK"]["SHA256"],
            "two UK snapshots")
    for k, item in rec.items():
        name = item["核对文件"]
        require(name.startswith(k+".") and re.fullmatch(r"[A-Z0-9]+\.(?:html|webp|jpg|png)", name)
                and item["查阅日"] == "2026-12-27" and re.fullmatch(r"[0-9a-f]{64}", item["SHA256"])
                and item["核对位置"], k)
        if folder:
            b = (folder / name).read_bytes()
            require(len(b) == int(item["字节"]) and sha256(b).hexdigest() == item["SHA256"], k)
    return rec


def stores(rec, folder):
    pages, text = {}, {}
    for key, terms in list(LABELS.items()) + [("UK0", LABELS["UK"])]:
        enc = {"CN": "gb18030", "UK": "latin1", "UK0": "latin1", "RU": "cp1251"}.get(key, "utf-8")
        page = (folder / rec[key]["核对文件"]).read_text(enc)
        stripped = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", page, flags=re.S | re.I)
        words = " ".join(unescape(re.sub(r"<[^>]*>", " ", stripped)).split())
        require(all(t in words for t in terms), key)
        pages[key], text[key] = page, words
    for key in ("CEN", "CFR"):
        require('data-product-id="15393744617701"' in pages[key] and
                all(rec[lang]["地址"] in pages[key] for lang in ("CEN", "CFR")), key)
    for key, pictures in (("EN", ("BP", "BW")), ("CEN", ("CP", "CW"))):
        for photo in pictures:
            require(rec[photo]["地址"] in pages[key], photo)
    require(rec["CN315"]["地址"].split(".com")[1] in pages["CN"], "CN image")
    pack = text["RU"].split("Комплект поставки", 1)[1].split("Похожие товары", 1)[0]
    require(all(t in pack for t in ("Losmandy", "0,8х", "11 кг")), "RU kit")
    weights = re.findall(r"\(([\d.]+) kg\)", text["US"].split("OTA Weight")[-1])
    require(weights[:3] == ["11", "2.3", "13.3"], "US weight columns")
    pairs = [re.findall(r"<tr><td>([^<]+)</td><td>([^<]+)</td></tr>", pages[k]) for k in ("UK", "UK0")]
    require(len(pairs[0]) == 14 and pairs[0] == pairs[1] and dict(pairs[0])["Size"] == "800 mm (shortest)",
            "UK comparison")


def points(data, chart=None, back=None):
    """Solve a single similarity with the four outer points. Score all other points in photo pixels."""
    require(len(data) == 26, "plate feature count")
    fit_set, check, seen = [], [], [set(), set()]
    for i, r in enumerate(data, 1):
        kind = "定位" if i in (1, 4, 13, 16) else "核对" if i <= 16 else "中线"
        require(r["点号"] == f"GP{i:02}" and r["用途"] == kind, i)
        pair = []
        for j, (label, image, level) in enumerate((("孔图", chart, 191), ("背照", back, 155))):
            p = complex(float(r[label+"x"]), float(r[label+"y"]))
            require(p not in seen[j], i)
            seen[j].add(p)
            if image:
                q = centre(image, p, level)
                require(abs(q.real-p.real) <= .05001 and abs(q.imag-p.imag) <= .05001, (i, label, q))
            pair.append(p)
        (fit_set if kind == "定位" else check).append((pair, float(r["残差px"])))
    s, c = fit([a for a, _ in fit_set])
    require(abs(s-1.701754j-.002505) < .000001, "alignment")
    for (p, q), recorded in fit_set + check:
        require(abs(abs(s*p+c-q)-recorded) <= .000501, (p, q))
    rms = (sum(abs(s*p+c-q)**2 for (p, q), _ in check)/len(check))**.5
    require(abs(rms-1.885) < .0005 and max(r for _, r in check) == 3.495, "unfitted holes")
    print(f"Plate: 4 anchors, {len(check)} other holes, RMS {rms:.3f} photo pixels.")


def centre(im, near, threshold):
    """Centre of the bright opening, not the position of the drilled axis."""
    seed = round(near.real), round(near.imag)
    pix = im.load()
    require(pix[seed] > threshold, seed)
    todo, selected = [seed], {seed}
    while todo:
        x, y = todo.pop()
        for u in (x-1, x, x+1):
            for v in (y-1, y, y+1):
                if (u, v) not in selected and pix[u, v] > threshold:
                    selected.add((u, v))
                    todo.append((u, v))
                    require(len(selected) < 1200, "open component")
    return sum(complex(x, y) for x, y in selected)/len(selected)


def spacing(back):
    px = back.load()
    lengths = [sum(sum(px[x, y] < cutoff for x in range(370, 590)) > 100
                   for y in range(5900, 7350)) for cutoff in (40, 65, 90)]
    require(lengths == [1395, 1396, 1398], "apparent plate length")
    # A bright inner island on the lower screws can be disconnected from
    # the rim. Test both fixed seeds instead of moving them to force agreement.
    ranges = []
    for offset in (-10j, 0j):
        distances = []
        for level in (140, 155, 175):
            bolts = [centre(back, q + offset, level) for q in (422+6243j, 540+6244j, 424+6903j, 541+6903j)]
            gap = (sum(bolts[2:])-sum(bolts[:2])).imag/2
            distances.extend(gap*450/n for n in lengths)
        ranges.append((round(min(distances), 1), round(max(distances), 1)))
    require(ranges == [(212.2, 212.7), (212.1, 212.7)], ranges)
    # The long central slot distinguishes the two ends. Reversing the plate
    # would place the second bright interval at the opposite, dark end.
    for y, bright in ((6098, True), (6360, True), (6826, False), (7092, False)):
        value = median(px[x, v] for x in range(476, 485) for v in range(y, y+85))
        require((value > 200 if bright else value < 40), y)
    print("Scale check only. Bolt centres under a 450 mm length assumption:",
          ranges, "mm (rim, centre)")


def sources(files, folder, data):
    from PIL import Image, ImageChops, ImageStat

    def photo(k):
        with Image.open(folder / files[k]["核对文件"]) as im:
            return im.convert("RGB")

    chart, back = photo("BP"), photo("BW")
    for key, ref, h, expected in (("CP", chart, 1638, .7594), ("CW", back, 7461, .8219)):
        other = photo(key)
        require(other.size == (950, h), key)
        delta = ImageChops.difference(ref.crop((0, 0, 950, h)), other)
        require(abs(sum(ImageStat.Stat(delta).mean)/3-expected) < .000051, key)
    points(data, chart.convert("L"), back.convert("L"))
    spacing(back.convert("L"))


def verify(folder=None):
    rec = inventory(folder)
    data = rows(CASES / "GPS-130-points.csv")
    if folder:
        stores(rec, folder)
        sources(rec, folder, data)
    else:
        points(data)
    require(round(8.7+2.3, 1) == 11 and round(11+2.3, 1) == 13.3, "two weight conventions")
    print("PASS 15 records, 26 landmarks. No inference about any shipment.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="files named in GPS-130-sources.csv")
    verify(parser.parse_args().sources)
