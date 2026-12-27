"""Trace the eight P1 records and verify the two star-test counterexamples."""
from cmath import exp as phasor
from collections import Counter, defaultdict
from math import exp as decay, isclose, pi, sin

from check_bibliography import ROOT, read, require
from check_rehearsal import P1
from review_map import uniq

FOLDER = ROOT / "review/decisions"


def trace():
    queue = uniq(read(FOLDER / "queue.csv"), "统一编号")
    scopes = uniq(read(FOLDER / "bd-scope.csv"), "命题ID")
    grouped = defaultdict(set)
    first = Counter()
    notes = (FOLDER / "priority-options.md").read_text("utf-8")
    for code, issue in queue.items():
        if issue["原等级"] != "P1":
            continue
        k = issue["定位ID"]
        grouped[k].add(code[4:])
        scope = scopes[issue["命题ID"]]
        require(scope["定位ID"] == k and scope["问题号"] == code, code)
        first[scope["初次问题意见"]] += 1
        require(scope["初次问题意见"] == issue["问题意见"] and scope["逐段问题意见"] == "同意", k)
        filename, n = scope["命题判据索引"].split("#")
        record = read(ROOT / "review/independent" / filename)[int(n)-2]
        require(record["唯一编号"] == issue["命题ID"] and record["独立意见"] == scope["初次命题意见"],
                (code, filename, n))
        require(f"../independent/{filename}#L{n}" in notes and code in notes, code)
        require(issue["专业裁定"] == "待派" and issue["编辑验收"] == "未决" and
                issue["本次写回"] == "无" and issue["正文回归"] == "未做", code)
    require(first == {"同意": 4, "保留": 4}, first)
    require({k: set(r[0].split()) for k, r in P1.items()} == grouped, grouped)
    for k, (_, codes) in P1.items():
        require(f"second-pass.md#{k.lower()}" in notes and all(c in notes for c in codes), k)
    for a, b in (("0022", "0143"), ("0052", "0127")):
        left, right = [queue["REV-" + n] for n in (a, b)]
        require(left["命题复核编号"] in right["命题复核编号"].split("|") and
                left["定位ID"] == right["定位ID"], (a, b))


def axial(waves, split=False):
    """Exact on-axis intensity. Fixed observation plane and piston-removed defocus."""
    t = 2 * pi * waves
    if not split:
        return (sin(t/2)/(t/2))**2 if t else 1.
    # u = rho**2 is uniform in pupil area. The central interval has half the area.
    if not t:
        return .5
    middle = 2 * sin(t/4)/t
    outer = 2 * (sin(t/2) - sin(t/4))/t
    return middle**2 + outer**2


def quadrature(waves, split, n=16384):
    """Direct complex sum at equal-area midpoint samples, independent of the antiderivative."""
    require(n % 4 == 0, "sample boundaries")
    amplitude = 0j
    for i in range(n):
        u = (i + .5)/n
        phi = (pi/4 if .25 < u < .75 else -pi/4) if split else 0.
        amplitude += phasor(1j * (phi + 2*pi*waves*(u-.5)))
    return abs(amplitude/n)**2


def star():
    require(isclose(axial(.25), 8/pi**2) and round(axial(.25), 2) == .81, "quarter wave")
    for pupil in (False, True):
        for a in (0, .125, .25, .5, .625, 1, 1.375, 2, 4):
            for w in (a, -a):
                value = axial(w, pupil)
                require(abs(value - quadrature(w, pupil)) < 1.5e-8, (w, pupil))
                require(value <= axial(0, pupil) + 1e-14 and value == axial(a, pupil), "peak")
    print(f"Axial ratios: W=+/-0.25 wave {axial(.25):.8f}, split pupil at best focus {axial(0, True)}")


def timing():
    # Equal final temperatures do not determine the order or speed of arrival.
    t = 5
    for tube, glass in ((2, 20), (20, 2), (5, 5)):
        def temperature(tau):
            return -10 * (1 - decay(-t/tau))
        a, b = temperature(tube), temperature(glass)
        require((a < b) == (tube < glass) and (a == b) == (tube == glass), "response order")
        print(f"time constants {tube}, {glass} min: at 5 min {a:.4f}, {b:.4f} K")
    require(isclose(110*5.95, 654.5) and 770-655 == 115, "f-number vs focal length")
    require(isclose(11.8 + 2.6 + .4, 14.8) and isclose(17.1-13.25, 3.85), "mass scopes")
    require(isclose(27.5**2, 22**2 + 16.5**2), "field radius")


if __name__ == "__main__":
    star()
    timing()
    trace()
    print("PASS 8 P1 issues, 6 passages, 2 shared mechanisms. Decisions pending.")
