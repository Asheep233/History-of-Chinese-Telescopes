"""BASE-06. Nine regions per exposure. Rational, synthetic data only."""
import argparse
import csv
from fractions import Fraction as Q
from itertools import product
from math import radians, tan
import sys

from check_bibliography import ROOT, read, require

X, Y = 15, 10  # mm
POINTS = [(x, y) for y in (Y, 0, -Y) for x in (-X, 0, X)]
STOPS = (-40, -20, 0, 20, 40)  # micrometres
CAM = (Q(2, 3), Q(1, 3))
TUBE = (Q(0), Q(-4, 3))
C = Q(1, 25)


def rotate(vector, quarter_turns):
    """Transform tube components into rotating sensor axes."""
    x, y = vector
    for _ in range(quarter_turns % 4):
        x, y = y, -x
    return x, y


def tilt(camera, tube, angle):
    u, v = rotate(tube, angle)
    return camera[0] + u, camera[1] + v


def surface(x, y, t, c=C):
    return t[0]*x + t[1]*y + c*(x*x + y*y)


def width2(z, best):
    return 4 + Q((z-best)**2, 400)


def recover(samples):
    """Estimate the minimum and check the two withheld samples."""
    left, mid, right = (samples[z] for z in (-40, 0, 40))
    k = Q(left + right - 2*mid, 2*40**2)
    require(k > 0, "flat or concave")
    best = Q(left - right, 4*k*40)
    require(-40 < best < 40, "minimum not bracketed")
    base = mid - k*best**2
    require(base >= 0 and all(samples[z] == base + k*(z-best)**2 for z in (-20, 20)),
            "held-out samples disagree")
    return best


def components(grid):
    """Linear terms, x^2, y^2 and xy terms. Check all nine locations."""
    center = grid[0, 0]
    tx = Q(grid[X, 0] - grid[-X, 0], 2*X)
    ty = Q(grid[0, Y] - grid[0, -Y], 2*Y)
    cx = Q(grid[X, 0] + grid[-X, 0] - 2*center, 2*X*X)
    cy = Q(grid[0, Y] + grid[0, -Y] - 2*center, 2*Y*Y)
    xy = sum(i*j*grid[i*X, j*Y] for i, j in product((-1, 1), repeat=2)) / Q(4*X*Y)
    for x, y in POINTS:
        require(grid[x, y] == center + x*tx + y*ty + cx*x*x + cy*y*y + xy*x*y,
                "not a quadratic surface")
    return (tx, ty), (cx, cy, xy)


def grid(angle):
    return {p: surface(*p, tilt(CAM, TUBE, angle)) for p in POINTS}


def rows():
    yield ["机位次序", "相机角度", "同帧焦位μm", "横坐标mm", "纵坐标mm", "假设宽度平方px²", "真值μm"]
    for seq, angle in enumerate((0, 1, 0), 1):
        full = grid(angle)
        for z in STOPS:
            for (x, y), best in full.items():
                yield [seq, angle*90, z, x, y, str(width2(z, best)), str(best)]


def fails(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected inconsistent synthetic data")


def check():
    data = list(rows())
    require(len(data) == 136, "15 frames")
    for seq, angle in enumerate((0, 1, 0), 1):
        a = data[1+(seq-1)*45:1+seq*45]
        recovered = {}
        for x, y in POINTS:
            values = {r[2]: Q(r[5]) for r in a if r[3:5] == [x, y]}
            require(list(values) == list(STOPS), "same five frames")
            recovered[x, y] = recover(values)
        require(recovered == grid(angle), "known focus positions")
        t, terms = components(recovered)
        require(t == tilt(CAM, TUBE, angle) and terms == (C, C, 0), "known surface")
    first, rotated = grid(0), grid(1)
    require(list(first.values()) == [-7, -6, 13, -1, 0, 19, 13, 14, 33], "orientation")
    # Every sample of a centered bowl plus tilt is also on a translated bowl.
    t, _ = components(first)
    dx, dy = (-a / (2*C) for a in t)
    for x, y in POINTS:
        zh = C*((x-dx)**2 + (y-dy)**2 - dx*dx - dy*dy)
        require(zh == first[x, y], "shifted field")
        require(width2(0, zh) == width2(0, -zh), "single frame")
        for z in STOPS:
            avg = (width2(z, zh-5) + width2(z, zh+5))/2
            require(avg == width2(z, zh) + Q(1, 16), "loss of directional information")
    # Ideal, rigid rotation model and a reproducible counterexample.
    t90, _ = components(rotated)
    du, dv = t[0]-t90[0], t[1]-t90[1]
    r, s = (du+dv)/2, (dv-du)/2
    require((r, s) == TUBE and (t[0]-r, t[1]-s) == CAM, "rigid separation")
    for angle in (0, 1, 0, 2):
        alt = (t[0]-du, t[1]-dv) if angle == 1 else t
        equal = grid(angle) == {p: surface(*p, alt) for p in POINTS}
        require(equal == (angle != 2), "repeatable seating change")
    # One pass over nine fields, left to right, top to bottom. Uniform drift
    # of 1 um between fields aliases into an apparent spatial slope.
    drift = {p: Q(i-4) for i, p in enumerate(POINTS)}
    require(components(drift) == ((Q(1, 15), Q(-3, 10)), (0, 0, 0)), "scan drift")
    require(components({p: Q(2) for p in POINTS}) == ((0, 0), (0, 0, 0)), "common snapshot")
    fails(recover, {z: Q(1) for z in STOPS})
    fails(recover, {z: width2(z, 60) for z in STOPS})
    fails(recover, {z: width2(z, 1) + (z == 20) for z in STOPS})
    fails(components, first | {(X, Y): first[X, Y]+1})
    height = 36000 * tan(radians(.05))
    require((round(height, 1), round(height/5, 2), round(height/10, 2)) == (31.4, 6.28, 3.14),
            "independent 108.2 example")
    keys = {r["定位ID"] for r in read(ROOT / "review/decisions/cross-review.csv")}
    for page, line in ((107, 8), (107, 9), (107, 10), (108, 1), (108, 2), (108, 4), (108, 12)):
        require(f"B2-P{page:03}-L{line:03}" in keys, "cross reference")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="write the synthetic observations to stdout")
    args = parser.parse_args()
    check()
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows(rows())
    else:
        print("PASS 15 synthetic frames x 9 fields, directional blur, time drift, rotation and return")
