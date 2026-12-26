"""S-A independent pilot. Read S00 and the four archived inputs only.

Use CPython 3.11+ and the standard library. Run python -B tools/verify_a_independent.py.
The optical coefficients are manually transcribed from the editions in A-review.md.
"""
import csv
import hashlib
import math
import re
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path

SCIENCE = Path(__file__).resolve().parents[1] / "research" / "science"
INPUTS = {
    "3420181568a2": "0aa511994f2b97ad8e1759fc467676f1a7bdb5fcc6cc6a17270407e02152ecca",
    "2d7183dea68d": "9c2231fc3c80cd6e9163f9515d90d3a0529364b1481dfdc5c8b139532b1a2144",
    "71453348e7c1": "298ddf59d8a8c2e75bb8c35c9d85ef88a65794e407c8ea103e86afd8c6b325b6",
    "2cc43d2e968f": "dd3e492523f787b9047f8daa2635b443d859355d6a692c6515bc3e2c698d29a6",
    "bddb7fee13b6": "0d3630910b42c660e462697dca3c9c94cdafc4e7b17d91462d45f2e239de2d89",
}
# Order g, F, d, C in nm. OK-4 uses its own nearest tabulated samples.
LINES = ("435.835", "486.13", "587.56", "656.27")
HOYA = {
    "FCD1": "2.2181132 -0.005799427 0.0083470679 6.5046523e-5 8.5142186e-6 -5.8852269e-7",
    "FCD100": "2.0482157 -0.0043211222 0.0061826755 3.141148e-5 3.5370793e-6 -1.6694497e-7",
}
# Three amplitudes followed by three squared pole wavelengths (um^2).
SELL = {
    "S-FPL51": "1.17010505 0.0475710783 0.763832445 0.00616203924 0.0263372876 141.882642",
    "S-FPL53": "0.983532327 0.0695688140 1.11409238 0.00492234955 0.0193581091 264.275294",
    "S-FPL55": "0.839067682 0.214083503 1.47914677 0.00795286639 -0.00232581717 340.043700",
    "H-FK61": "0.502504076 0.715240076 0.836628986 0.00132743798 0.0108378966 155.933755",
    # Exception: CaF2 lists the three pole wavelengths themselves, in um.
    "CaF2": "0.5675888 0.4710914 3.8484723 0.050263605 0.1003909 34.649040",
}
# OHARA 25-04, CDGM product sheet and the Acuitik sample table.
TABLE = {
    "S-FPL51": "1.50451 1.50123 1.49700 1.49514",
    "S-FPL53": "1.44442 1.44195 1.43875 1.43733",
    "S-FPL55": "1.44444 1.44196 1.43875 1.43733",
    "H-FK61": "1.504506 1.501230 1.497000 1.495140",
    "OK-4": "1.45331 1.45071 1.44734 1.44585",
}
PUBLISHED = {
    "S-FPL51": "1.496999 81.54 0.006095 0.5375",
    "S-FPL53": "1.438750 94.93 0.004622 0.5340",
    "S-FPL55": "1.438750 94.66 0.004635 0.5340",
    "H-FK61": "1.497000 81.61 0.006090 0.5379",
}


def read(key):
    path = SCIENCE / f"F-{key}.csv"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != INPUTS[key]:
        raise ValueError(f"Different archived bytes for {key}: {digest}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def calc_index(material, wavelength_nm):
    # Contract: optical formula uses um. Only the four stated wavelengths are tested.
    x = (D(wavelength_nm) * D("0.001")) ** 2
    if material in HOYA:
        a, b, c, d, e, f = map(D, HOYA[material].split())
        return (a + b*x + (c + (d + (e + f/x)/x)/x)/x).sqrt()
    a, b, c, l, m, n = map(D, SELL[material].split())
    # Malitson Table III has pole wavelengths and, separately, rounded squares.
    if material == "CaF2":
        l, m, n = l*l, m*m, n*n
    return (1 + x*(a/(x-l) + b/(x-m) + c/(x-n))).sqrt()


def derived(numbers):
    g, f, d, c = numbers
    diff = f - c
    if diff <= 0:
        raise ValueError("This pilot assumes normal visible dispersion")
    return (d - 1)/diff, diff, (g - f)/diff


def powers(total, v1, v2):
    if not (v1 > v2 > 0 and total > 0):
        raise ValueError("Positive achromat requires V1 > V2 > 0 in this model")
    # Opposite primary dispersion determines the ratio before the total is fitted.
    ratio = -v2 / v1
    first = total / (1 + ratio)
    return first, ratio * first


def doublet(rows):
    count = 0
    for rec in rows:
        name, a, b, p, u, v, s, t, delta, dz = rec.values()
        v1, v2, total = map(Q, (a, b, p))
        one, two = powers(total, v1, v2)
        assert one + two == total and one/v1 + two/v2 == 0
        expected = [one, two]
        if s:
            residual = one * Q(s)/v1 + two * Q(t)/v2
            expected += [residual/total, -1000*residual/(total*total)]
            # Conditional comparison only. Assume Phi_F = Phi_d for this check.
            reciprocal = 1000 * (1/(total + residual) - 1/total)
            print("if_F_equals_d_mm", name, t, float(reciprocal), float(reciprocal - expected[-1]))
        else:
            assert not any([t, delta, dz])
        for ref, quoted in zip(expected, filter(None, (u, v, delta, dz)), strict=True):
            assert math.isclose(float(ref), float(quoted), rel_tol=1e-12, abs_tol=1e-14)
            count += 1
        print("powers_D,delta_ratio,dz_linear_mm", name, t, *map(float, expected))
    assert count == 10
    assert powers(Q(1), Q(90), Q(30)) == (Q("1.5"), Q("-0.5"))
    assert powers(Q(1), Q(90), Q(60)) == (Q(3), Q(-2))
    try:
        powers(Q(1), Q(60), Q(60))
    except ValueError:
        return count
    raise AssertionError("Degenerate achromat passed")


def optics(materials, spectra, index):
    count = 0
    source_data = {}
    for rec in spectra:
        name, *rest = rec.values()
        source_data[name] = rest[:7]
    for nr, rec in enumerate(materials, start=4):
        name, maker, nd, vd, delta, pgf, *_ = rec.values()
        orig = index[f"B2-P131-L{nr:03}"].split("｜")
        assert orig == [name, maker, nd, vd, delta] + ([pgf] if pgf else [])
        if name in TABLE:
            tab = tuple(map(D, TABLE[name].split()))
            print("from_displayed_four_indices", name, *(f"{x:.12f}" for x in derived(tab)))
        if name == "OK-4":
            values = tuple(map(D, TABLE[name].split()))
        else:
            values = tuple(calc_index(name, x) for x in LINES)
        metrics = derived(values)
        print("indices,Vd,delta,P", name, *(f"{x:.13f}" for x in (*values, *metrics)))
        if name in source_data:
            assert [nd, vd, delta, pgf] == [source_data[name][2], *source_data[name][4:]]
            # Four source material lines preserve n to 8 or 5 decimals, V to 4.
            # A missing trailing zero in a spreadsheet is not an extra digit.
            n_digits = 5 if name == "OK-4" else 8
            for value, quoted, places in zip((*values, *metrics), source_data[name],
                                               [n_digits]*4 + [4, n_digits, 6], strict=True):
                assert value.quantize(D(10)**(-places)) == D(quoted), (name, value, quoted, places)
                count += 1
            rounded = tuple(map(D, source_data[name][:4]))
            print("from_archived_rounded_n", name, *(f"{x:.12f}" for x in derived(rounded)))
        if name in PUBLISHED:
            nref, vref, dref, pref = map(D, PUBLISHED[name].split())
            assert nref.quantize(D("0.00001")) == D(nd)
            assert (vref, dref) == (D(vd), D(delta))
            if name in ("S-FPL53", "S-FPL55"):
                assert pref == D(pgf)
            elif name == "H-FK61":
                assert not pgf
            else:
                assert pgf.startswith("约0.538")
                g, f, _, _ = map(D, TABLE[name].split())
                print("S-FPL51_P_mixed_precision", (g-f)/dref)
            print("nominal_V_from_nd_delta", name, (D(nd)-1)/D(delta))
            print("fit_less_catalog_nd,Vd,delta,P", name,
                  *(f"{a-b:+.12f}" for a, b in zip([values[2], *metrics], [nref, vref, dref, pref])))
    assert count == 28
    # Quantization only. For independent last-digit rounding each n has +/-0.5 ulp.
    g, f, d, c = map(D, TABLE["OK-4"].split())
    q = D("0.000005")
    for t in (-q, q):
        print("OK-4_quantization_endpoint", t, *derived([g+t, f-t, d+t, c+t]))
    return count


def geometry(rows, index):
    count = text_count = 0
    errors = [0.0] * 7
    corners = [1000*math.hypot(a/2, b/2) for a, b in [(.036, .024), (.044, .033)]]
    locations = [f"B2-P100-L{x:03d}" for x in range(10, 19)]
    locations += [f"B2-P101-L{x:03d}" for x in range(2, 9)]
    for row, loc in zip(rows, locations, strict=True):
        name, focal, pixel, *other = row.values()
        f = float(focal) * 1e-3
        p = float(pixel) * 1e-6
        assert p > 0 and f > 0
        # Full angle between the two edge rays using cross and dot products.
        fields = [math.degrees(math.atan2(w*f, f*f-w*w/4)) for w in (.036, .024, .044, .033)]
        result = [*fields, math.degrees(p/f)*3600, *corners]
        for i, (val, quoted) in enumerate(zip(result, other[:7], strict=True)):
            errors[i] = max(errors[i], abs(val - float(quoted)))
            assert round(val, 4) == float(quoted), (name, i, val, quoted)
            count += 1
        model, focal2, *cols = index[loc].split("｜")
        assert model == name and focal == focal2, (model, name, focal, focal2)
        stated = [float(n) for n in re.findall(r"\d+\.\d+", " ".join(cols))]
        for val, quoted in zip(result[:5], stated, strict=True):
            assert round(val, 2) == quoted, (loc, val, quoted)
            text_count += 1
        assert round(206.265 * float(pixel)/float(focal), 4) == float(other[4])
    print("max_abs_errors_deg_deg_deg_deg_arcsec_mm_mm", *errors)
    print("corner_delta_mm,area_gain_pct", corners[1]-corners[0], (44*33/(36*24)-1)*100)
    assert count == 112 and text_count == 80
    return count, text_count


def main():
    if not __debug__:
        raise RuntimeError("Do not disable assertions for this check")
    with localcontext() as ctx:
        ctx.prec = 45
        rows, materials, spectra, photos, s00 = map(read, INPUTS)
        assert [len(items) for items in (rows, materials, spectra, photos, s00)] == [3, 8, 4, 16, 2318]
        index = {r["定位ID"]: r["原文合行"] for r in s00}
        p = doublet(rows)
        s = optics(materials, spectra, index)
        f, t = geometry(photos, index)
        print("PASS model", p, "spectrum", s, "field", f, "S00-field", t, "S00-materials", len(materials))


if __name__ == "__main__":
    main()
