"""Verify five public video records and sparse previews. Never fetch or play media."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from io import BytesIO
import json
from math import sqrt
from pathlib import Path
from struct import unpack

from check_bibliography import ROOT, read, require

FOLDER = ROOT / "review/screening"
ZONE = timezone(timedelta(hours=8))


def reciprocal(distances, correlations):
    """Keep a pair only on two unique, reciprocal criteria. Ties stay open."""
    def winner(values, best):
        v = best(values)
        return values.index(v) if values.count(v) == 1 else None

    dcols, ccols = list(zip(*distances)), list(zip(*correlations))
    for i, (d, c) in enumerate(zip(distances, correlations, strict=True)):
        j = winner(d, min)
        if (j is not None and winner(c, max) == j and winner(dcols[j], min) == i
                and winner(ccols[j], max) == i):
            yield i+1, j+1, d[j], c[j]


def comparisons(short, long):
    """Mean absolute difference and centred correlation of all interleaved RGB channels."""
    from PIL import ImageChops, ImageStat

    def moments(tile):
        stat = ImageStat.Stat(tile)
        n, total = sum(stat.count), sum(stat.sum)
        return n, total, sum(stat.sum2)

    distances, correlations = [], []
    other = [moments(tile) for tile in long]
    for left in short:
        n, a, aa = moments(left)
        d, c = [], []
        for right, (m, b, bb) in zip(long, other, strict=True):
            count, delta, squared = moments(ImageChops.difference(left, right))
            require(n == count == m == 43200 and delta > 0, "preview size or duplicate")
            product = (aa + bb - squared)/2
            d.append(delta/n)
            c.append((n*product-a*b)/sqrt((n*aa-a*a)*(n*bb-b*b)))
        distances.append(d)
        correlations.append(c)
    return list(reciprocal(distances, correlations))


def verify_files(rows, fetch):
    """fetch(name) supplies local bytes. JPEGs and personal data are never written out."""
    from PIL import Image

    samples = {}
    for r in rows:
        cid, key = r["CID"], r["键"]
        z = json.loads(fetch(cid+".json"))["data"]
        require(str(z["cid"]) == cid and z["bvid"] == r["BVID"] and len(z["pages"]) == 1
                and z["duration"] == int(r["时长秒"])
                and datetime.fromtimestamp(z["pubdate"], ZONE).isoformat() == r["发布时间UTC8"]
                and sha256((z["title"]+"\n"+z["desc"]).encode()).hexdigest() == r["题名及简介SHA256"],
                (key, "check date, version or description"))
        raw = fetch(cid+".bin")
        count = int(r["格数"])
        require(sha256(raw).hexdigest() == r["索引SHA256"] and len(raw) == 2*(count+1), key)
        times = unpack(f">{count+1}H", raw)
        require(times[:2] == (0, 0) and all(a < b for a, b in zip(times[1:], times[2:]))
                and times[-1] < z["duration"], key)
        width, height = int(r["格宽"]), int(r["格高"])
        for k, (size, digest) in enumerate(zip(r["预览字节"].split("|"),
                                              r["预览SHA256"].split("|"), strict=True), 1):
            raw = fetch(f"{cid}-{k}.jpg")
            require(len(raw) == int(size) and sha256(raw).hexdigest() == digest, (key, k))
            with Image.open(BytesIO(raw)) as sheet:
                require(sheet.size == (10*width, 10*height) and sheet.mode == "RGB", key)
                if key in ("V20", "V21"):
                    samples[key] = [sheet.crop((i%10*width, i//10*height, (i%10+1)*width,
                                                (i//10+1)*height)) for i in range(count)]
    pairs = comparisons(samples["V20"], samples["V21"])
    return [(a, b, round(d, 2), round(c, 3)) for a, b, d, c in pairs]


def previews(folder=None):
    rows = read(FOLDER/"155-previews.csv")
    summary = [(r["键"], int(r["时长秒"]), int(r["格数"])) for r in rows]
    require(summary == [("V20", 87, 15), ("V21", 383, 64), ("R08", 52, 10),
                        ("F10", 32, 6), ("V24", 626, 105)], "preview scope")
    notes = (FOLDER/"155-previews.md").read_text("utf8")
    for r in rows:
        require(r["发布页"] in notes and r["CID"] in r["索引地址"], r["键"])
        n = (int(r["格数"])+99)//100
        require(all(len(r[k].split("|")) == n for k in ("预览地址", "预览字节", "预览SHA256")),
                r["键"])
        for value in (r["题名及简介SHA256"], r["索引SHA256"], *r["预览SHA256"].split("|")):
            require(len(bytes.fromhex(value)) == 32, r["键"])
    links = read(FOLDER/"bibliography.csv")
    require(sum(rows[1]["发布页"] in r.values() for r in links) == 2, "two book entries for V21")
    require(list(reciprocal([[1, 2], [2, 1]], [[1, 1], [0, 1]])) == [], "ties in either direction")
    pairs = [line.strip("|").split("|") for line in notes.splitlines() if line.startswith("|格 ")]
    logged = [(int(a[2:]), int(b[2:]), float(d), float(c)) for a, b, d, c, _ in pairs]
    require([(a, b) for a, b, _, _ in logged] ==
            [(4, 6), (5, 7), (8, 10), (9, 12), (11, 13), (12, 15)], "recorded pairs")
    if folder is not None:
        require(verify_files(rows, lambda name: (Path(folder)/name).read_bytes()) == logged,
                "different preview readings")
        print("PASS 5 metadata records, 5 tracks, 6 preview sheets and 960 pixel comparisons")
    print("PASS 5 sources, 200 preview positions and 6 provisional correspondences")
    return logged
