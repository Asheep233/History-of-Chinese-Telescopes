"""Issue 3: deterministic free thermal motion and thin-lens focus calculations."""
import argparse
import csv
from decimal import Decimal as D, localcontext
from io import StringIO
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "review/calculations/T-values.csv"
MICRO = D("1e-6")
HEADER = ["id", "location_or_case", "source", "quantity", "delta_T_K",
          "first_order_um", "finite_model_um", "interpretation"]


def check(condition, name):
    if not condition:
        raise ValueError(name)


def free_change(size, alpha, delta):
    """Linear free thermal expansion in m, using an effective mean coefficient in 1/K."""
    check(size > 0 and 1 + alpha*delta > 0, "nonpositive length")
    return size * alpha * delta


def gap_changes(glass, bore, ag, ab, delta):
    """All lengths in m. A negative final free gap flags contact, not a physical overlap."""
    dg = free_change(glass, ag, delta)
    db = free_change(bore, ab, delta)
    radial = (db-dg)/2
    return dg, db, db-dg, radial, (bore-glass)/2 + radial


def focus(f, n, ag, beta, delta):
    """Thin singlet in air: return radius term, index term, linear and finite changes in m."""
    check(f > 0 and n > 1 and n + beta*delta > 1, "only a positive finite lens in air")
    curvature = free_change(f, ag, delta)
    index = -f * beta * delta / (n-1)
    # Starting from the initial curvature factor C=1/[(n-1)f], rescale both radii.
    factor = 1 / ((n-1)*f)
    new_power = (n-1 + beta*delta) * factor / (1 + ag*delta)
    finite = 1/new_power - f
    linear = curvature + index
    check(abs(finite*(1 + beta*delta/(n-1))-linear) < D("1e-32"), "lens identity")
    return curvature, index, linear, finite


def calculate():
    table = [HEADER]

    def add(loc, source, quantity, dt, val, note, finite=None):
        value = "" if finite is None else finite/MICRO
        table.append([f"CAL-T-{len(table):03}", loc, source, quantity, dt, val/MICRO, value, note])

    legacy = D(23)*MICRO
    length = D(".700")
    dz = free_change(length, legacy, -10)
    add("B2-P042-L005|B2-P080-L010", "原文假设", "ΔL", -10, dz, "轴向单段")
    check(dz == D("-161e-6"), "700 mm example")
    for glass in (D(".080"), D(".150")):
        magnitude = free_change(glass, D(10)*MICRO, 20)
        add("B2-P080-L004", "原文假设", f"|ΔcD| at {glass} m", 20, magnitude, "无方向，直径量")
        add("B2-P080-L004", "原文假设", f"|Δcr| at {glass} m", 20, magnitude/2, "无方向，单侧")
    loc = "B2-P079-L007|B2-P081-L001"
    terms = ("ΔDg", "ΔDb", "ΔcD", "Δcr")
    for source, ppm in (("A-O23", "14.5"), ("A-O53", "14.3")):
        parts = gap_changes(D(".150"), D(".150"), D(ppm)*MICRO, legacy, -20)
        for label, value in zip(terms, parts):
            add(loc, source + "|铝环假设", label, -20, value, "同名义直径的自由变化，未指定真实间隙")
        check(parts[3] == D("-12.75e-6" if ppm == "14.5" else "-13.05e-6"), "version")

    # Supplemental warming example, constant effective coefficients.
    loc, key = "T55 20–40°C", "A-O55|T-K6061"
    ag = (D(142)+D(143))/2 * D("1e-7")
    ab = D("23.6")*MICRO
    n, beta = D("1.43875"), D("-6.4")*MICRO
    dt = 20
    g, b = D(".150"), D(".15010")
    parts = gap_changes(g, b, ag, ab, dt)
    for label, value in zip((*terms, "cr_final"), parts):
        add(loc, key, label, dt, value, "同心，两体均匀自由伸缩")
    check(parts[4] > 0, "supplemental example reaches contact")
    dz = free_change(length, ab, dt)
    ca, ci, df, ff = focus(length, n, ag, beta, dt)
    add(loc, key, "ΔL", dt, dz, "传感器相对固定镜片平面")
    add(loc, key, "Δf_radius", dt, ca, "仅半径，一阶")
    add(loc, key, "Δf_index", dt, ci, "仅相对折射率，一阶")
    add(loc, key, "Δf", dt, df, "同一空气环境和 d 线", ff)
    add(loc, key, "Δf−ΔL", dt, df-dz, "正值表示焦点在传感器右侧", ff-dz)
    add(loc, key, "Δf−ΔL (αtube=0)", dt, df, "仅改轴向热膨胀系数为零的对照", ff)
    # Exact decimal identities for free changes. Numerical checks only on reciprocal operations.
    check(gap_changes(g, b, ag, ab, 0)[4] == D("50e-6"), "zero temperature change")
    check(gap_changes(g, g, ab, ab, -20)[3] == 0, "common expansion")
    check(gap_changes(g, b, ab, ab, -20)[3] == (b-g)*ab*(-20)/2, "finite initial gap")
    check(gap_changes(g, g, ag, ab, -20)[4] < 0, "contact flag")
    check(abs(focus(length, n, ag, beta, 0)[3]) < D("1e-32"), "zero focus shift")
    check(abs(focus(length, n, ab, D(0), dt)[3]-dz) < D("1e-32"), "common motion")
    check(focus(length, n, ag, ag*(n-1), dt)[2] == 0, "thermal cancellation")
    check(focus(length, n, ag, beta, -dt)[2] == -df, "linear sign")
    check(abs(ff-df) < D("0.2e-6"), "linearization discrepancy for this input")
    check(len(table) == 25, "unexpected record count")
    return table


def run(write=False):
    with localcontext() as context:
        context.prec = 42
        data = calculate()
        stream = StringIO(newline="")
        csv.writer(stream, lineterminator="\n").writerows(data)
        if write:
            OUTPUT.write_bytes(stream.getvalue().encode("utf8"))
        check(OUTPUT.read_text(encoding="utf8") == stream.getvalue(), "T-values.csv differs")
        print(f"PASS S01-T: {len(data)-1} rows, linear residual {D(data[-2][5]):.6f} um, "
              f"finite residual {D(data[-2][6]):.6f} um")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args().write)
