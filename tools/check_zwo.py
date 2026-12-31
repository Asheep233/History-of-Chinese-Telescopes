"""Cross-check the 2016 70SA observations. Local sources only. No image output."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import atan, degrees, pi
from pathlib import Path
import re

from check_sky_scale import ROOT, fit, hipparcos, residuals, rows, spot, tangent, require

CASES = ROOT / "research/cases"
# Target, tangent point (degrees), dimensions, calibration and test counts, reference values.
FIELDS = (
    ("M27", (299.90, 22.72), 4656, 3520, 10, 8, 2.229422, .643, 1.327),
    ("M8m20", (270.80, -23.72), 4656, 3520, 13, 5, 2.231349, 1.315, 2.494),
    ("M31", (10.68, 41.27), 4444, 3447, 12, 5, 2.230350, .367, .481),
)
FILES = {
    "ZWfullM27.jpg": "3bbcbb6b53ad17e868a57cab4db59c09bece972a587d3a3380b93cb0b4120fa2",
    "ZWfullM8m20.jpg": "74344aaad475630b3c5f3f838c16423d2920d990a415abe046ae5698efd3cc40",
    "ZWfullM31.jpg": "862611e0edbf739808a486c536039e07b29d795a51b56f931be6add4426e3bee",
    "ASI1600v1.pdf": "2089c2b7707640c981c955ade8d3483367f30d53bc92631404f0f33216b1349a",
    "ASI1600en.pdf": "1a25ee9cdfb04e5ac99c4b6185af63b75d9b89dfdf5396cf11d05a2c7486c1a6",
}


def use_records():
    book = rows(CASES/"L07-use.csv")
    keys = {r["pid"]: r for r in book}
    require(len(keys) == len(book) == 21, "supplement")
    expected = {"364204": 1, "366717": 8, "379932": 7, "381203": 4, "410092": 1}
    require(Counter(x["来源键"][-6:] for x in book) == expected, "threads")
    for pid, r in keys.items():
        thread, page = r["来源键"][-6:], (int(r["楼层"])-1)//20+1
        target = f"https://bbs.imufu.cn/thread-{thread}-{page}-1.html#pid{pid}"
        require(r["公开地址"] == target and r["限制"] and r["事件时间"], pid)
        if r["末次编辑"]:
            require(r["末次编辑"] >= r["论坛显示"], "edited "+pid)
        if r["引用pid"]:
            src = keys[r["引用pid"]]
            require(src["来源键"] == r["来源键"] and int(src["楼层"]) < int(r["楼层"]), pid)
    for path in (["3913062", "3913036", "3912995", "3912954", "3912948"],
                 ["4115201", "4114855", "4114796", "4114793"],
                 ["4115355", "4114855"], ["4114802", "4114796"], ["4125660", "4125652"]):
        require(all(keys[k]["引用pid"] == v for k, v in zip(path, path[1:])), path)
    moment = lambda pid: datetime.fromisoformat(keys[pid]["论坛显示"])
    require((moment("4114855")-moment("4114796")).total_seconds() == 147*60, "message interval")
    require(keys["3913062"]["署名"] == keys["4125875"]["署名"] == "孔方", "same display name")
    require(keys["4125660"]["论坛显示"] < keys["4125600"]["末次编辑"], "order of versions")
    require(sum([4500, 2700, 400, 1300, 900, 1100]) == 10900 and
            sum([20, 17, 10, 26, 2]) == 75, "proposed kit")
    require([3*(l+3*c) for l, c in [(12, 3), (20, 5), (40, 10)]] == [63, 105, 210], "frames")
    links = rows(ROOT/"review/screening/bibliography.csv")
    require({r["首定位"] for r in links if "thread-379932-" in r["网址"]} ==
            {"B2-P156-L001", "B2-P160-L030"}, "R85")
    passages = rows(ROOT/"review/decisions/cross-review.csv")
    require(sum(r["定位ID"] == "B2-P112-L008" for r in passages) == 1, "BD overlap")
    print("PASS 21 entries in five threads, quote chains, time gap, kit budget and exposure totals")


def verify_posts(folder):
    from bs4 import BeautifulSoup
    for tid in ("364204", "366717", "379932", "381203", "410092"):
        data = [r for r in rows(CASES/"L07-use.csv") if r["来源键"].endswith(tid)]
        page_count = 5 if tid == "379932" else (2 if tid == "366717" else 1)
        posts = []
        for page in range(page_count):
            raw = (folder/("l07t"+tid+("", "b", "c", "d", "e")[page]+".html")).read_bytes()
            soup = BeautifulSoup(raw, "html.parser", from_encoding="utf-8")
            blocks = soup.select("td.t_f")
            if tid == "379932":
                require(len(blocks) == [20, 20, 20, 20, 11][page], (tid, page))
                if page == 0:
                    for num, reply in [(4114793, 4114796), (4114796, 4114855), (4114855, 4115201)]:
                        require(soup.select_one(f'#comment_{num} a[href*="findpost&pid={reply}&"]'),
                                ("thread detail", num))
            for item in blocks:
                pid = item["id"].split("_")[-1]
                posts.append((pid, soup.select_one("#post_"+pid), item))
        for r in data:
            pid, block, item = posts[int(r["楼层"])-1]
            meta = block.select_one(".authi").get_text(" ", strip=True)
            date = re.search(r"发表于\s*(\d+-\d+-\d+ \d+:\d\d)", meta)
            require(pid == r["pid"] and r["署名"] in meta and date and
                    datetime.strptime(date[1], "%Y-%m-%d %H:%M") == datetime.fromisoformat(r["论坛显示"]),
                    ("post", pid))
            if r["引用pid"]:
                require(item.select_one('div.quote a[href*="pid='+r["引用pid"]+'"]'), ("quote", pid))
            if pid == "4114760":
                msg = "".join(item.stripped_strings).replace(" ", "")
                require(all(k in msg for k in ["7月底", "3分钟", "L*12R*3G*3B*3",
                                               "L*20R*5G*5B*5", "L*40R*10G*10B*10", "废片"]), pid)
    pages = []
    for i, selector in [(0, ".elementor-widget-theme-post-content"), (2, ".article__rte")]:
        page = BeautifulSoup((folder/f"zwoR85_{i}.html").read_bytes(), "html.parser")
        article = page.select_one(selector)
        text = "".join(article.get_text().replace("’", "'").split())
        require(len(text) == 669 and sha256(text.encode()).hexdigest() ==
                "fcfd1218e611a0afe87d03e9b31b5da0c540ab981c4b37f1bfb0c0c8fd47f10c", selector)
        links = [a["href"] for a in article.select("a[href]") if "LRGB.jpg" in a["href"]]
        time = (page.select_one('meta[property="article:published_time"]')["content"] if i == 0
                else page.select_one("time[datetime]")["datetime"])
        pages.append((links, datetime.fromisoformat(time.replace("Z", "+00:00"))))
    require(len(pages[0][0]) == 3 and pages[0][0] == pages[1][0] and
            (pages[0][1]-pages[1][1]).total_seconds() == 112574, "English copies")
    print("PASS local posts, detail links and two English versions of one report")


def search(field, im, stars, transform, expected):
    """Start with the training fit and search the full frame before looking at holdout labels."""
    import numpy as np
    from scipy.ndimage import gaussian_filter, maximum_filter
    key, pole, w, h = field[:4]
    a = np.asarray(im, dtype="f")
    smoothed = gaussian_filter(a, 4.2)
    high = maximum_filter(smoothed, size=43)
    y, x = np.nonzero((smoothed >= high) & (smoothed > np.quantile(smoothed, .975)))
    pts = [(int(u), int(v)) for u, v in zip(x, y) if 45 < u < w-46 and 45 < v < h-46]
    centre = complex((w-1)/2, (h-1)/2)
    power, origin = transform
    candidates = {}
    for hip, pos in stars.items():
        if abs(pos[1]-pole[1]) > 2 or abs(pos[0]-pole[0]) > 3:
            continue
        plane = tangent(*pos, pole)
        if abs(plane) > 1.9*3600:
            continue
        pred = (plane-origin)/power
        if abs(pred.real) < centre.real-45 and abs(pred.imag) < centre.imag-45:
            candidates[hip] = pred
    # Use vectorized neighbourhoods only inside the optional whole-frame check.
    dy, dx = np.mgrid[-25:26, -25:26]
    rr = np.hypot(dx, dy)
    mask = np.exp(-.5*(rr/(2.45*4.2))**2)*(rr <= 25)
    found = []
    for i in range(0, len(pts), 64):
        block = np.asarray(pts[i:i+64])
        patch = a[block[:, 1, None, None]+dy, block[:, 0, None, None]+dx]
        sky = np.median(patch[:, rr > 24], axis=1)
        weights = mask*np.maximum(patch-sky[:, None, None], 0.)
        shift = (weights*(dx+1j*dy)).sum((1, 2))/(weights.sum((1, 2))+1e-6)
        found.extend(block[:, 0]+1j*block[:, 1]+shift-centre)
    coords = np.asarray(found)
    matches = {}
    for hip, pred in candidates.items():
        distance = abs(coords-pred)
        j = distance.argmin()
        require(distance[j] < 8, "unmatched "+hip)
        matches[hip] = pts[j]
    duplicates = {k for k, v in matches.items() if list(matches.values()).count(v) != 1}
    require(duplicates == ({"88330", "88333"} if key == "M8m20" else set()), "unresolved pair")
    require({k: v for k, v in matches.items() if k not in duplicates} == expected, "peak assignments")
    tests = [p for hip, p in candidates.items() if int(hip) % 3 == 0]
    total = hits = 0
    for r in (120, 240, 360):
        for direction in (1, 1j, -1, -1j):
            for p in tests:
                q = p+r*direction
                if abs(q.real) < centre.real-45 and abs(q.imag) < centre.imag-45:
                    total += 1
                    hits += int(abs(coords-q).min() < 8)
    require((total, hits) == {"M27": (94, 2), "M8m20": (58, 0), "M31": (57, 1)}[key],
            "shifted controls")
    print(f"{key}: {len(pts)} peaks. Shifted control positions with neighbours {hits}/{total}.")


def check_field(field, data, stars, folder, detect):
    key, pole, w, h, nt, nv, scale, rms, worst = field
    im = None
    if folder:
        from PIL import Image
        name = f"ZWfull{key}.jpg"
        path = folder/name
        require(sha256(path.read_bytes()).hexdigest() == FILES[name], name)
        with Image.open(path) as page:
            require(page.size == (w, h), key)
            if key == "M31":
                require(page.getexif().get(306) == "2016:08:03 17:40:37", "file date")
            im = page.convert("L")
    centre = complex((w-1)/2, (h-1)/2)
    seeds, train, test = {}, [], []
    for r in data:
        if r["发布图"] != key:
            continue
        hip, group = r["HIP"], r["分组"]
        x, y = int(r["起点x"]), int(r["起点y"])
        seeds[hip] = (x, y)
        pt = complex(float(r["光心x_px"]), float(r["光心y_px"]))
        sky = complex(float(r["切平面东_arcsec"]), float(r["切平面北_arcsec"]))
        require(45 < x < w-46 and 45 < y < h-46 and abs(pt-complex(x, y)) < 4, hip)
        if im is not None:
            require(abs(spot(im, x, y, 4.2)-pt) < .000072, "centre "+hip)
        if stars:
            require(abs(tangent(*stars[hip], pole)-sky) < .000708, "star "+hip)
        held = int(hip) % 3 == 0
        require(group == ("留验" if held else "定标"), hip)
        (test if held else train).append((pt-centre, sky))
    require((len(train), len(test)) == (nt, nv) and len(set(seeds.values())) == nt+nv, key)
    transform = fit(train)
    err, peak = residuals(test, transform)
    full = abs(fit(train+test)[0])
    require(abs(err-rms) < .00051 and abs(peak-worst) < .00051 and abs(full-scale) < .000001,
            key+" scale and held-out error")
    fov = [degrees(2*atan(n*full*pi/1296000)) for n in (w, h)]
    print(f"{key}: {full:.6f} arcsec/px. Held-out {nv}, RMS {err:.3f} px. "
          f"Estimated field {fov[0]:.3f} x {fov[1]:.3f} deg.")
    if detect:
        search(field, im, stars, transform, seeds)


def common_field(data):
    """Measure the same on-sky separations directly in two published pixel grids."""
    from itertools import combinations
    from statistics import median

    def points(group, key):
        return {r["HIP"]: complex(float(r["光心x_px"]), float(r["光心y_px"]))
                for r in group if r["发布图"] == key}

    a = points(rows(CASES/"L07-sky.csv"), "J2")
    b = points(data, "M8m20")
    shared = sorted(a.keys() & b.keys())
    require(len(shared) == 11, "shared stars")
    pairs = [(a[k], b[k]) for k in shared]
    slope, origin = fit(pairs)
    distances = sorted((abs(a[i]-a[j]), abs(b[i]-b[j]), i, j) for i, j in combinations(shared, 2))
    ratios = [y/x for x, y, _, _ in distances]
    x, y, i, j = distances[-1]
    require((i, j) == ("88256", "88721") and abs(x-1311.380) < .001 and abs(y-4034.096) < .001,
            "longest pair")
    require(len(ratios) == 55 and abs(median(ratios)-3.076445) < .000001 and
            abs(abs(slope)-3.076458) < .000001 and residuals(pairs, (slope, origin))[1] < .48,
            "relative scale")
    print(f"PASS 11 shared stars, 55 separations, median ratio {median(ratios):.6f}")

def manuals(folder):
    import pymupdf
    for name, rev, page in (("ASI1600v1.pdf", "1.1", 7), ("ASI1600en.pdf", "1.4", 6)):
        path = folder/name
        require(sha256(path.read_bytes()).hexdigest() == FILES[name], name)
        with pymupdf.open(path) as pdf:
            body = "".join(pdf[page-1].get_text().split())
            require(rev in pdf[0].get_text() and "4656×3520" in body and "3.8μm" in body, name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, help="cached HTML, needs Beautiful Soup")
    parser.add_argument("--images", type=Path, help="three local JPEGs, needs Pillow")
    parser.add_argument("--hip", type=Path, help="gzipped HEASARC Hipparcos table")
    parser.add_argument("--manuals", type=Path, help="two PDFs, needs PyMuPDF")
    parser.add_argument("--detect", action="store_true", help="search whole frames with NumPy and SciPy")
    args = parser.parse_args()
    if args.detect and not (args.images and args.hip):
        parser.error("--detect needs --images and --hip")
    use_records()
    if args.reports:
        verify_posts(args.reports)
    if args.manuals:
        manuals(args.manuals)
    data = rows(CASES/"L07-zwo.csv")
    ids = {r["HIP"] for r in data}
    require(len(data) == len(ids) == 53 and not ids & {"88330", "88333"}, "HIP set")
    catalog = hipparcos(args.hip, None if args.detect else ids, epoch=2016.58) if args.hip else None
    common_field(data)
    for field in FIELDS:
        check_field(field, data, catalog, args.images, args.detect)
    print("PASS three 2016 fields. 35 calibration and 18 held-out stars. No repair outcome inferred.")
