"""Recompute the BASE-06 examples without reading or modifying a manuscript.

Optional --sources DIR checks the five locally held public PDFs by digest.
No downloads. Their text and figures are not bundled.
"""
import argparse
import hashlib
from fractions import Fraction as F
from pathlib import Path

from check_bibliography import ROOT, read, require
from review_map import source, uniq

CAL = ROOT / "review/calculations"
MICRO = 10**6


def focus(p, q, d):
    """Effective focal length, rear intercept, coordinate from lens 1 (m)."""
    power = p + q - d * p * q
    if power == 0:
        raise ValueError("afocal pair")
    rear = (1 - d * p) / power
    return 1 / power, rear, d + rear


def propagate(p, q, d, h, u):
    # A second path: trace actual ray heights and slopes in air.
    u -= p * h
    h += d * u
    return h, u - q * h


def optics():
    gap, move = F(1, 10), F(10, MICRO)
    expected = [(-13.888657, -27.777315, -17.777315),
                (-13.888657, -6.944329, 3.055671)]
    for i, (p, q) in enumerate(((2, -1), (-1, 2))):
        old = focus(p, q, gap)
        new = focus(p, q, gap + move)
        delta = tuple((y - x) * MICRO for x, y in zip(old, new))
        require(all(abs(float(a) - b) < 0.00000051 for a, b in zip(delta, expected[i])),
                "rounded intercepts")
        require(delta[2] - MICRO * move == delta[1], "detector follows lens 2")
        print(f"p={p:+}, q={q:+}, change (f, b, z) in um",
              *(f"{float(z):+.6f}" for z in delta))
        for d in (gap, gap + move):
            f, b, z = focus(p, q, d)
            for h in (F(1, 500), F(-1, 250)):
                for u in (0, F(1, 1000)):
                    height, slope = propagate(p, q, d, h, u)
                    require(height + b * slope == u * f, "ray intercept")
            # Scaling the complete optical train and the detector together
            # should preserve focus, even if the rear focal distance changes.
            k = F(1001, 1000)
            require(focus(p / k, q / k, d * k) == (k*f, k*b, k*z), "similarity")
            # Test partial derivatives at both spacings via central differences.
            a = 1 - d * p
            for j, derivative in enumerate((-f*f, -a*a*f*f, 1 - (p*f)**2)):
                up, down = [p, q, d], [p, q, d]
                step = F(1, 10**7)
                up[j] += step
                down[j] -= step
                numerical = (focus(*up)[2] - focus(*down)[2]) / (2 * step)
                require(abs(numerical - derivative) < F(1, 10**12), (p, q, d, j))
    require(focus(2, -1, F(0)) == (1, 1, 1), "cemented limit")
    try:
        focus(2, -2, F(0))
    except ValueError as exc:
        require(str(exc) == "afocal pair", exc)
    else:
        raise AssertionError("infinite intercept reported as finite")
    require(700 * 23 * (-10) == -161 * 1000, "700 mm to um")


def gap_change(g0, dt, am=F(23), ag=F("14.3"), diameter=150000):
    """Free, concentric, uniform expansion only. Dimensions in um, rates in ppm/K."""
    bore = diameter + 2 * g0
    delta = F(bore * am - diameter * ag, 2 * MICRO) * dt
    # Directly shrink both surfaces as a check, including the initial clearance.
    glass_after = diameter * (1 + ag * dt / MICRO)
    bore_after = bore * (1 + am * dt / MICRO)
    require((bore_after - glass_after) / 2 == g0 + delta, "diameter vs radius")
    return g0 + delta


def clearance():
    for g0, final in ((20, "6.9408"), (10, "-3.0546")):
        projected = gap_change(g0, -20)
        threshold = -g0 / (gap_change(g0, 1) - g0)
        require(projected == F(final) and gap_change(g0, threshold) == 0, "first touch")
        require((threshold > -20) == (projected < 0), "interference flag")
        print(f"g0={g0} um, free projection {float(projected):+.4f} um,"
              f" zero at {float(threshold):.6f} K relative to start")
    require(gap_change(0, -20) == F("-13.05"), "equal reference diameters")
    require(gap_change(10, -20, F(10)) > 10, "slower bore contraction")
    require(gap_change(10, -20, F("14.3")) == 10 * (1 - F(286, MICRO)), "scale")


def eccentric_clearance():
    """REV-0019. Compare opposite edge coordinates with the gap changes in µm."""
    def gaps(diametral, offset):
        # Bore centered at zero, lens shifted toward the positive end of this diameter.
        radius = F(150000, 2)  # Arbitrary reference radius, cancels on subtraction.
        bore = radius + F(diametral, 2)
        return bore - (offset + radius), (offset - radius) - (-bore)

    start = gaps(50, 5)
    require(start == (20, 30) and gaps(20, 0) == (10, 10), "initial and centered gaps")
    for offset, expected in ((5, (5, 15)), (8, (2, 18)), (10, (0, 20))):
        end = gaps(20, offset)
        require(end == expected and sum(end) == 20, "opposing gaps")
        shift = offset - 5
        change = tuple(b - a for a, b in zip(start, end, strict=True))
        require(change == (-15 - shift, -15 + shift), "fixed or changing offset")
        require((end[0] == 0) == (2 * offset == 20), "one-sided contact")
    print("PASS REV-0019 opposing gaps at fixed offset, changing offset and first contact")


def yoder():
    # Y88, PDF p.8, Eq. (1) and the worked example just below.
    metal, glass = F("13.1") / MICRO, F("3.9") / MICRO  # per degree Fahrenheit
    em, eg = 10 * MICRO, F("11.7") * MICRO  # psi
    d, wall = F(2), F("0.0625")  # inches
    strain = (metal - glass) * (-50)
    compression = strain / (1 / eg + d / (2 * em * wall))
    require(abs(compression - F("-272.9208925")) < F(1, 10**7), "radial contact")
    require(compression * (1 / eg + d / (2 * em * wall)) == strain, "compatibility")
    # Heating opens the unloaded clearance. Do not extend contact into tension.
    opens = (metal - glass) * 50 * d / 2
    require(opens == F("0.000460") and opens * 25400 == F("11.684"), "free opening")
    require(gap_change(0, F(250, 9), metal * MICRO * F(9, 5),
                       glass * MICRO * F(9, 5), d * 25400) == opens * 25400, "units")
    print(f"Y88 cooling {float(compression):.6f} psi, warming {float(opens*25400):.3f} um")


def evidence():
    claims = uniq(source("8c003bf338dc"), "唯一编号")
    refs = uniq(source("96c12cf17614"), "证据ID")
    cross = uniq(read(ROOT / "review/decisions/cross-review.csv"), "定位ID")
    used = {}
    for tail, counts in (("25", (75, 50, 36, 23)), ("26", (130, 96, 50, 36))):
        keys = set()
        for module in ("06", "07"):
            ref = "EVDS" + module + "00" + tail
            hits = {k for k, r in claims.items() if ref in r["证据来源ID及位置"].split("|")}
            require(hits == set(refs[ref]["命题ID"].split("|")), ref)
            require(refs[ref]["阅读状态"] == "仅摘要", ref)
            companion = ref[:-2] + ("01" if tail == "25" else "02")
            require(refs[companion]["证据性质"] == "E1", companion)
            for k in hits:
                require(companion in claims[k]["证据来源ID及位置"].split("|"), k)
            keys |= hits
        places = [claims[k]["定位ID"] for k in keys]
        shared = [z for z in places if z in cross]
        require((len(keys), len(set(places)), len(shared), len(set(shared))) == counts, tail)
        used[tail] = {int(k[-3:]) for k in keys}
    numbers = {int(k[-3:]): r for k, r in claims.items()}
    require(len(claims) == len(numbers) == 211 and used["25"].isdisjoint(used["26"]), "D")
    union = used["25"] | used["26"]
    require(numbers.keys() - union == {26, 30, 31, 51, 69, 191}, "outside these sources")
    locs = {numbers[k]["定位ID"] for k in union}
    require((len(locs), len(locs & cross.keys())) == (141, 55), "position union")
    require(sum(numbers[k]["证据性质"] == "E1" for k in union) == 84, "label E1")
    require({12, 37, 38, 39, 49, 50, 71, 173, 33, 40, 72, 73, 74} <= used["25"], "optical")
    require({35, 41, 42, 43, 75, 95, 161} <= used["26"], "mount")
    for suffix, loc in ((173, "080-L010"), (75, "081-L001"), (95, "092-L014")):
        require(numbers[suffix]["定位ID"] == "B2-P" + loc, suffix)


def fingerprints(folder):
    refs = uniq(read(CAL / "cross-sources.csv"), "键")
    require(set(refs) == {"G46", "AT", "Y88", "Y93", "LS"}, "new readings")
    for key, r in refs.items():
        digest = r["SHA256"]
        require(len(bytes.fromhex(digest)) == 32 and r["来源"].startswith("https://"), key)
        if folder is not None:
            raw = (folder / (key + ".pdf")).read_bytes()
            require(len(raw) == int(r["字节"]) and hashlib.sha256(raw).hexdigest() == digest,
                    f"{key} differs from reading copy")
    if folder is not None:
        print("PASS five supplied PDFs match the reading copies by size and SHA-256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, help="optional directory of public source PDFs")
    evidence()
    fingerprints(parser.parse_args().sources)
    optics()
    clearance()
    eccentric_clearance()
    yoder()
    print("PASS 205 D claims / 141 locations, paraxial pair, free gap and Y88 example")
