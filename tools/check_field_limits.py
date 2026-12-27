"""Match the A/B field rows to both printed tables and test detector corner coverage."""
import argparse
from hashlib import sha256
from math import atan, degrees, hypot, isclose, pi
from pathlib import Path
import re

from check_bibliography import ROOT, read, require
from review_map import source, uniq

CAL = ROOT / "review/calculations"
CROSS = ROOT / "review/decisions/cross-review.csv"
SIDES = (36, 24, 44, 33)


def location(page, line):
    return f"B2-P{page:03}-L{line:03}"


def field(f):
    return [degrees(2 * atan(side / (2 * f))) for side in SIDES] + [648000 * .00376 / (pi * f)]


def fit(w, h, dx=0, dy=0):
    # Full diameter needed to include the farthest corner.
    direct = 2 * max(hypot(dx + i*w/2, dy + j*h/2) for i in (-1, 1) for j in (-1, 1))
    closed = hypot(w + 2 * abs(dx), h + 2 * abs(dy))
    require(isclose(direct, closed, rel_tol=1e-14), "corner enumeration")
    return direct


def matches(a, b):
    return "".join(a.split()) == "".join(b.split())


def check_tables():
    s00 = uniq(source("bddb7fee13b6"), "定位ID")
    a = uniq(read(CAL / "A-cells.csv"), "id")
    b = uniq(source("49ffedfd07ae"), "唯一编号")
    d = uniq(source("8c003bf338dc"), "唯一编号")
    cross = uniq(read(CROSS), "定位ID")
    inputs = source("2cc43d2e968f")
    report = (CAL / "field-limits.md").read_text("utf-8")
    printed = [line.split("|")[1:-1] for line in report.splitlines() if re.match(r"^\|1(?:00|01)\.", line)]
    require(len(printed) == len(inputs) == 16, "report coverage")
    locs = []
    for i, row in enumerate(inputs):
        page, line = (100, 10+i) if i < 9 else (101, i-7)
        k, appendix = location(page, line), location(141, 8+i)
        locs.append(k)
        name, f = row["型号"], int(row["焦距mm"])
        proof = printed[i]
        require(len(proof) == 5 and proof[0] == f"{page}.{line}" and
                matches(proof[1], name) and int(proof[2]) == f, k)
        require(row["像元μm"] == "3.76" and cross[k]["组"] == "AB", k)
        numbers = field(f)
        for pos, digits in ((k, 2), (appendix, 4)):
            fields = s00[pos]["原文合行"].replace(" × ", "｜").split("｜")
            require(len(fields) == 7 and matches(fields[0], name) and int(fields[1]) == f, pos)
            require([float(s) for s in fields[2:]] == [round(x, digits) for x in numbers], pos)
        ka = cross[k]["A复算键"].split("|")
        kb = [u.split()[0] for u in cross[k]["B命题及意见"].split("|")]
        require(len(ka) == len(kb) == 5, k)
        for j, value in enumerate(numbers):
            cell, claim = a[ka[j]], b[kb[j]]
            require(cell["draft_locs"].split("|") == [k, appendix] and
                    matches(cell["object"], name) and abs(float(cell["recomputed"]) - value) < 1e-11, ka[j])
            text = claim["科学命题"]
            suffix = f"{SIDES[j]} {value:.2f}度" if j < 4 else f"角采样 {value:.2f}角秒/px"
            require(claim["定位ID"] == k and matches(text, f"{name} f={f:.1f}mm {suffix}"), kb[j])
    require({k for k, r in cross.items() if r["组"] == "AB"} == set(locs), "AB coverage")

    k = location(101, 10)
    joint = cross[k]
    radii = [fit(36, 24)/2, fit(44, 33)/2]
    cells = joint["A复算键"].split("|")
    require(joint["组"] == "ABD" and len(set(cells)) == len(cells) == 32, k)
    for i, key in enumerate(cells):
        require(abs(float(a[key]["recomputed"]) - radii[i % 2]) < 1e-11, key)
    for group, records in (("B", b), ("D", d)):
        claim, status = joint[group + "命题及意见"].split()
        require(records[claim]["定位ID"] == k and status == "同意", claim)
    require([round(x, 2) for x in radii] == [21.63, 27.50] and
            round(radii[1] - radii[0], 2) == 5.87 and round((44*33/(36*24)-1)*100, 1) == 68.1, k)
    return set(proof[0] for proof in printed)


def check_limits():
    diameters = (fit(36, 24), fit(44, 33))
    report = (CAL / "field-limits.md").read_text("utf-8").splitlines()
    for circle in (40, 43, 44, 45, 48, 55):
        margin = [(circle - required)/2 for required in diameters]
        parts = [r.split("|")[2:4] for r in report if r.startswith(f"|{circle}|")]
        require(len(parts) == 1 and
                [float(n.replace("−", "-")) for n in parts[0]] == [round(x, 4) for x in margin],
                f"printed radial margin {circle}")
        print(f"{circle} mm: {margin[0]:+.4f}, {margin[1]:+.4f} mm radial margin")
    require(diameters[1] == 55 and 43 < diameters[0] < 44, "nominal fields")
    require(round(fit(44, 33, -.1), 4) == 55.1601, "horizontal offset")
    require(fit(44, 33, .08, -.06) == fit(44, 33, -.08, .06), "direction")
    require(isclose(fit(44, 33, .08, -.06), 55.2), "diagonal offset")
    for actual, reconstructed, count in ((250, 51*4.9, 1), (265, 68*3.9, 4), (998, 181*5.5, 1)):
        old, new = field(actual), field(reconstructed)
        changes = [i for i, (v, w) in enumerate(zip(old, new)) if round(v, 2) != round(w, 2)]
        print(f"{actual} vs {reconstructed:g} mm: {len(changes)} changes at 2 dp, "
              f"{old[0]:.4f} vs {new[0]:.4f} deg (36 mm)")
        require(len(changes) == count, "f-number rounding")


def check_sources(folder, positions):
    files = uniq(read(CAL / "field-sources.csv"), "档名")
    require(len(files) == 12 and len({r["二稿行"] for r in files.values()}) == 9, "source set")
    for name, row in files.items():
        require(Path(name).name == name and row["二稿行"] in positions, name)
        require(len(bytes.fromhex(row["SHA256"])) == 32 and int(row["字节"]) > 0, name)
        if name != "ES10.pdf":
            y0, y1 = map(int, row["读取区间"].removeprefix("y=").split(".."))
            require(0 <= y0 < y1 <= int(row["像素"].split("×")[1]), name)
        if folder is not None:
            raw = (folder / name).read_bytes()
            require(len(raw) == int(row["字节"]) and sha256(raw).hexdigest() == row["SHA256"], name)
    if folder is not None:
        print("PASS 11 specification images + 1 manual by size and SHA-256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="optional directory per field-sources.csv")
    opts = parser.parse_args()
    check_limits()
    check_sources(opts.sources, check_tables())
    print("PASS 16 field rows, 80 A/B pairs, 32 repeated A radii, 1 A/B/D location")
