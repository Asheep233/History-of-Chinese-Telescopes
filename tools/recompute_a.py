"""Recompute the 142 archived S-A quantities, then reconcile draft-two tables.

Standard library only. Run with --write to regenerate only the two new ledgers.
"""
import argparse
import csv
from hashlib import sha256
from collections import Counter
from decimal import Decimal as D, localcontext
from pathlib import Path
from io import StringIO
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research/science"
OUT = ROOT / "review/calculations"
INPUTS = {
    "04c_双片推导.csv": "F-3420181568a2",
    "05a_玻璃材料.csv": "F-2d7183dea68d",
    "05c_补充光谱线复算.csv": "F-71453348e7c1",
    "视场与采样_替换第56页.csv": "F-2cc43d2e968f",
}
PI = D("3.1415926535897932384626433832795028841971693993751")
HOYA = {
    "FCD1": "2.2181132 -.005799427 .0083470679 6.5046523e-5 8.5142186e-6 -5.8852269e-7",
    "FCD100": "2.0482157 -.0043211222 .0061826755 3.141148e-5 3.5370793e-6 -1.6694497e-7",
}
MALITSON = ((".5675888", ".050263605"), (".4710914", ".1003909"), ("3.8484723", "34.649040"))
WAVES = "0.435835 0.48613 0.58756 0.65627".split()  # g, F, d, C in micrometres
INDEX_KEYS = ("ng 435.835nm", "nF 486.13nm", "nd 587.56nm", "nC 656.27nm")
FIELD_KEYS = ("全幅水平°", "全幅垂直°", "44×33水平°", "44×33垂直°", "角秒每像素", "全幅角像高mm", "中画幅角像高mm")


def require(ok, context):
    if not ok:
        raise ValueError(context)


def read(key):
    with (BASE / (key + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def emit(name, table, write):
    stream = StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(table)
    path = OUT / name
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(stream.getvalue().encode("utf8"))
    require(path.read_text(encoding="utf8") == stream.getvalue(), f"Output differs: {name}")


def half_unit(value):
    return D(5).scaleb(D(value).as_tuple().exponent - 1)


def atan_small(x):
    """For |x| <= .1 the 22-term alternating sum has absolute error <= 1e-45/45."""
    require(abs(x) <= D(".1"), "outside verified atan interval")
    return sum((-1)**i * x**(2*i + 1) / (2*i + 1) for i in range(22))


def field_values(f, pixel):
    require(f > 0 and pixel > 0, "positive focal length and pixel pitch required")
    f_m, pitch_m = f / 1000, pixel / 10**6
    widths = [D(w)/1000 for w in (36, 24, 44, 33)]
    angles = [360 * atan_small(w/(2*f_m)) / PI for w in widths]
    scale = D(648000) / PI * pitch_m / f_m
    corners = [1000*(w*w+h*h).sqrt()/2 for w, h in zip(widths[::2], widths[1::2])]
    return angles + [scale] + corners


def doublet(v1, v2, power, p1=None, p2=None):
    require(v1 > 0 and v2 > 0 and v1 != v2 and power != 0, "degenerate doublet")
    # Solve from the colour cancellation condition before using the total power.
    pos = power / (1 - v2/v1)
    neg = -pos*v2/v1
    require(abs((pos+neg)/power - 1) < D("1e-30"), "total power residual")
    require(abs((pos/v1 + neg/v2)/power) < D("1e-30"), "F-C residual")
    result = {"Φ1 D": pos, "Φ2 D": neg}
    if p1 is not None and p2 is not None:
        relative = (pos*p1/v1 + neg*p2/v2)/power
        result.update({"ΔΦ/Φ": relative, "Δf mm": -1000*relative/power})
    return result


def dispersion(g, f, d, c):
    require(g > f > d > c > 1, "unexpected order in these four normal-dispersion samples")
    return {"Vd计算": (d-1)/(f-c), "nF−nC": f-c, "PgF": (g-f)/(f-c)}


def indices(name):
    def index(x):
        if name in HOYA:
            coeff = map(D, HOYA[name].split())
            square = sum(a*x**p for a, p in zip(coeff, (0, 2, -2, -4, -6, -8)))
        elif name == "CaF2":
            square = 1 + sum(D(a)*x*x/(x*x - D(b)**2) for a, b in MALITSON)
        else:
            raise ValueError(name)
        return square.sqrt()
    values = [index(D(w)) for w in WAVES]
    return dict(zip(INDEX_KEYS, values), **dispersion(*values))


def printed_row(loc, text, r, expected, digits):
    model, f, *rest = text.split("｜")
    require(model.replace(" ", "") == r["型号"].replace(" ", "") and D(f) == D(r["焦距mm"]), loc)
    cells = [D(v) for v in re.findall(r"[0-9.]+", "｜".join(rest))]
    require(len(cells) == 5, loc)
    require(all(abs(x-y) <= D(".5").scaleb(-digits) for x, y in zip(cells, expected)), loc)
    return cells


def run(write=False):
    manifest = (BASE / "F-3402d780a6a9.txt").read_text(encoding="utf8").splitlines()
    for input_id in INPUTS.values():
        # Public CSV exports omit the original BOM and normalize CRLF to LF.
        normalized = (BASE / (input_id + ".csv")).read_text(encoding="utf-8-sig")
        original = normalized.replace("\n", "\r\n").encode("utf-8-sig")
        digest = sha256(original).hexdigest()
        require(digest[:12] == input_id[2:] and
                any(line.split()[0] == digest for line in manifest), input_id)
    src = {name: read(k) for name, k in INPUTS.items()}
    old = read("F-436284255707")
    lines = {r["定位ID"]: r["原文合行"] for r in read("F-bddb7fee13b6")}
    expected, by_name = {}, {}
    field_refs, ratios = {}, []
    spectra = [["material", "source", "field", "printed", "from_coefficients",
                "difference", "half_last_unit", "within_printed_precision"]]
    for name, table in src.items():
        for n, r in enumerate(table, start=2):
            material = next(iter(r.values()))
            if name.startswith("04c"):
                partial = [D(r[k]) if r[k] else None for k in ("P1", "假设P2")]
                values = doublet(D(r["V1"]), D(r["V2"]), D(r["总Φ D"]), *partial)
                if "Δf mm" in values:
                    ratios.append(values["Δf mm"])
                loc = "B2-P073-L004" if n == 2 else "B2-P073-L004|B2-P073-L011"
            elif name.startswith("05a"):
                loc = f"B2-P131-L{n+2:03}"
                values = {"nF−nC": (D(r["nd"])-1) / D(r["Vd"])}
                by_name[material] = (loc, r)
                cells = lines[loc].split("｜")
                require(cells == [r[k] for k in ("牌号", "厂商", "nd", "Vd", "nF−nC", "PgF") if r[k]], loc)
            elif name.startswith("05c"):
                loc, glass = by_name[material]
                require(all(D(glass[a]) == D(r[b]) for a, b in
                            [("nd", INDEX_KEYS[2]), ("Vd", "Vd计算"),
                             ("nF−nC", "nF−nC"), ("PgF", "PgF")]), loc)
                values = dispersion(*(D(r[k]) for k in INDEX_KEYS))
                if material in HOYA or material == "CaF2":
                    formula = indices(material)
                    key = "A-HOYA17" if material in HOYA else "A-M63"
                    for field, value in formula.items():
                        tolerance = half_unit(r[field])
                        error = value - D(r[field])
                        require(abs(error) <= tolerance, (material, field, value, tolerance))
                        spectra.append([material, key, field, r[field], f"{value:.16g}",
                                        f"{error:.9g}", tolerance, "yes"])
            else:
                idx = n-2
                loc = f"B2-P100-L{idx+10:03}" if idx < 9 else f"B2-P101-L{idx-7:03}"
                appendix = f"B2-P141-L{idx+8:03}"
                vals = field_values(D(r["焦距mm"]), D(r["像元μm"]))
                body = printed_row(loc, lines[loc], r, vals, 2)
                extra = printed_row(appendix, lines[appendix], r, vals, 4)
                field_refs[n] = dict(zip(FIELD_KEYS, zip(body, extra)))
                values = dict(zip(FIELD_KEYS, vals))
                loc += "|" + appendix
            for field, value in values.items():
                ref = "B2-P101-L010" if "角像高" in field else loc
                expected[name, n, field] = (material, r[field], value, ref)
    require(len(ratios) == 2 and abs(ratios[0]/ratios[1]-16) < D("1e-30"), "g-F ratio")
    require(len(expected) == len(old) == 142 and len(spectra) == 22, "incomplete inputs")
    result = [["id", "input_id", "input_row", "object", "field", "unit", "original",
               "recomputed", "minus_original", "archived_recheck", "minus_archived_recheck",
               "draft_locs", "body_2dp", "appendix_4dp", "interpretation"]]
    counts = Counter()
    for row_no, row in enumerate(old, 2):
        name, n, field = row["文件"], int(row["行"]), row["字段"]
        material, value, calc, loc = expected.pop((name, n, field))
        obj = row["对象"]
        require(obj == material and D(value) == D(row["原值"]), (row_no, obj, material))
        diff = calc - D(value)
        old_diff = calc - D(row["复算"])
        require(abs(old_diff) <= abs(calc)*D("6e-12") + D("3e-16"), (row_no, calc, old_diff))
        body, extra = "", ""
        if name.startswith("04c"):
            label = "薄片近似"
            require(abs(diff) <= D("1e-14"), (row_no, diff))
        elif name.startswith("05a"):
            label = "目录自洽"
            require(abs(diff) <= half_unit(value), (row_no, diff))
        elif name.startswith("05c"):
            label = "先舍入再作差超末位半单位" if abs(diff) > half_unit(value) else "表列精度内"
        else:
            label = "几何模型"
            require(abs(diff) <= D(".00005"), (row_no, diff))
            body, extra = field_refs[n].get(field, ("", ""))
            if not body:
                h = D("21.63") if field.startswith("全幅") else D("27.50")
                require(str(h) in lines[loc] and abs(h-calc) <= D(".005"), (row_no, loc))
                body = h
        counts[label] += 1
        result.append([f"CAL-A-{row_no-1:03}", INPUTS[name], n, material, field, row["单位"],
                       value, calc, f"{diff:.9g}", row["复算"], f"{old_diff:.9g}",
                       loc, body, extra, label])
    require(not expected, "incomplete archive crosswalk")
    require(doublet(D(90), D(60), D(1), D(".5"), D(".5"))["Δf mm"] == 0, "identical P")
    emit("A-cells.csv", result, write)
    emit("A-spectrum.csv", spectra, write)
    print("PASS S-A: 142 cells, 21 coefficient checks, 16 pairs of field rows", dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    with localcontext() as context:
        context.prec = 42
        run(parser.parse_args().write)
