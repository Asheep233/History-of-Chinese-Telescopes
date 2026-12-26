"""Recompute second-draft S-B addenda. Uses the S00 text, not the initial review.

No network, third-party packages, randomness, or file writes. Conditions and the
boundaries of the arithmetic comparisons are in review/independent/B-extra-lock.md.
"""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
S00 = BASE / "research" / "science" / "F-bddb7fee13b6.csv"
ARCSEC = 648_000 / math.pi


def field(width_mm: float, f_mm: float) -> float:
    """Rectilinear mapping of an on-axis, centered sensor. Full angle in degrees."""
    return math.degrees(2 * math.atan2(width_mm / 2, f_mm))


def sample(p_um: float, f_mm: float) -> float:
    return 3600 * field(p_um / 1000, f_mm)


def printed_field_checks(rows: dict[str, str]) -> dict[str, dict]:
    """Read 16 focal lengths and 80 printed cells. Demand nearest 0.01."""
    result = {}
    for line in [*(f"100{n:03d}" for n in range(10, 19)), *(f"101{n:03d}" for n in range(2, 9))]:
        name, f, ff, medium, px = rows[line].split("｜")
        f_mm = float(f)
        reported = [*map(float, ff.split("×")), *map(float, medium.split("×")), float(px)]
        calc = [field(w, f_mm) for w in (36, 24, 44, 33)] + [sample(3.76, f_mm)]
        if any(abs(a - b) > 0.005 + 1e-12 for a, b in zip(calc, reported, strict=True)):
            raise ValueError((line, calc, reported))
        result[line] = dict(model=name, f_mm=f_mm, calculated=calc, printed=reported)
    return result


def report_checks(rows: dict[str, str]) -> dict[str, dict]:
    """Compare each printed tuple with a fresh reading of the indicated PDF page."""
    values = {}
    for ref, page, line, wav, rms, pv, strehl in [
        ("A16", 6, "084011", 635, 41, 155, .886),
        ("A16", 7, "084012", 635, 31, 127, .910),
        ("A16", 7, "084013", 635, 17, 116, .971),
        ("A16", 10, "084014", 543, 23, 99, .933),
        ("A16", 10, "084015", 543, 16, 98, .965),
        ("A16", 13, "084016", 473, 39, 152, .801),
        ("A16", 13, "085002", 473, 25, 138, .897),
        ("A14", 4, "132012", 635, None, None, .872),
        ("A14", 8, "132013", 543, None, None, .901),
        ("A14", 11, "132014", 473, None, None, .876),
        ("A14", 5, "132015", 635, None, None, .934),
        ("A14", 8, "132016", 543, None, None, .944),
        ("A14", 11, "132017", 473, None, None, .918),
        ("A12", 4, "132018", 635, None, None, .763),
        ("A12", 7, "132019", 543, None, None, .873),
        ("A12", 11, "132020", 473, None, None, .761),
        ("A12", 15, "132021", 635, None, None, .667),
        ("A12", 17, "132023", 473, None, None, .870),
        ("A15", 6, "134003", 635, None, None, .947),
        ("A15", 9, "134004", 543, None, None, .972),
    ]:
        record = dict(source=ref, page=page, nm=wav, rms_nm=rms, pv_nm=pv, S=strehl)
        values[line] = record
        if rms is not None:
            model = math.exp(-(math.tau * rms / wav) ** 2)
            record.update(model=model, model_minus_S=model - strehl)
    for n, key in enumerate(["084012", "084013", "084014", "084015", "084016", "085002"], 6):
        values[f"132{n:03d}"] = values[key]
    for line, entry in values.items():
        parts = rows[line].split("｜")
        nm = int(parts[1 if line.startswith("08") else 2])
        if (nm, float(parts[-1])) != (entry["nm"], entry["S"]):
            raise ValueError((line, entry))
        if entry["rms_nm"] is not None:
            if (int(parts[-3]), int(parts[-2])) != (entry["rms_nm"], entry["pv_nm"]):
                raise ValueError((line, entry))
    return values


def examples() -> dict:
    results = {}
    for v in (81.54, 94.93):
        plus, minus = v / (v - 60), -60 / (v - 60)
        if abs(plus + minus - 1) > 1e-12 or abs(plus / v + minus / 60) > 1e-12:
            raise ValueError(v)
        results[f"073-{v}"] = [plus, minus]
    results["rayleigh_arcsec"] = {
        d: ARCSEC * math.asin(1.22 * 550e-6 / d) for d in (80, 100, 150, 155, 180, 185, 203)
    }
    results["cone_deg"] = {n: math.degrees(math.atan(0.5 / n)) for n in (7.5, 9, 7, 1800 / 203)}
    results["blur_airy_um"] = {n: [50 / n, 2.44 * .55 * n] for n in (5, 9)}
    results["cooling_um"] = {alpha: -150 * 20 * alpha / 1000 for alpha in (14.5, 14.3, 23)}
    results["spans_um"] = {
        k: max(a) - min(a) for k, a in {
            "A10": (0, -490, 420), "A14": (0, -160, -110),
            "A12": (0, 0, -10), "A16": (0, -20, 10),
        }.items()
    }
    full = math.hypot(36, 24) / 2
    medium = math.hypot(44, 33) / 2
    results["formats_mm"] = [full, medium, medium - full, 22.5 - full, 44 * 33 / (36 * 24) - 1]
    results["fov_deg"] = {f: [field(36, f), field(44, f)] for f in (600, 624, 910, 1260, 1008)}
    results["cameras"] = {
        f"{f}mm/{p}um": sample(p, f)
        for f, p in [(350, 36_000 / 5496), (350, 6.55), (350, 7.8), (910, 3.76),
                     (624, 3.76), (618.6, 3.76), (1240, 4.63), (992, 3.76)]
    }
    results["QHY8L_mm"] = [a * .0078 for a in [3032, 2016, math.hypot(3032, 2016) / 2]]
    dz = 36000 * math.tan(math.radians(.05))
    results["tilt_um_px"] = [dz, dz / 5, dz / 5 / 3.76, dz / 2, dz / 10]
    results["C155_model"] = math.exp(-(math.tau * 35.437 / 632.8) ** 2)
    return results


def run() -> dict:
    with S00.open(encoding="utf-8-sig", newline="") as stream:
        rows = {}
        for row in csv.DictReader(stream):
            m = re.fullmatch(r"B2-P(\d{3})-L(\d{3})", row["定位ID"])
            if m:
                rows["".join(m.groups())] = row["原文合行"]
    return dict(fields=printed_field_checks(rows), reports=report_checks(rows), examples=examples())


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
