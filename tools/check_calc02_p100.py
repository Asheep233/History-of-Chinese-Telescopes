"""Invert the five displayed columns of draft table T100-1."""
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "review/calculations/calc02-p100.md"


def joint(values):
    def inverse(i, y):
        if i == 4:
            return 206.265 * 3.76 / y
        return (36, 24, 44, 33)[i] / (2 * math.tan(math.radians(y) / 2))

    lower = max((inverse(i, y + .005), i + 1) for i, y in enumerate(values))
    upper = min((inverse(i, y - .005), i + 1) for i, y in enumerate(values))
    return lower, upper


def table():
    with (ROOT / "research/science/F-bddb7fee13b6.csv").open(encoding="utf-8-sig") as src:
        rows = {r["定位ID"]: r["原文合行"] for r in csv.DictReader(src)}
    for n in range(10, 19):
        key = f"B2-P100-L{n:03}"
        name, f, a, b, c = rows[key].split("｜")
        values = [float(x) for x in [*a.split("×"), *b.split("×"), c]]
        (lo, i), (hi, j) = joint(values)
        if len(values) != 5 or not lo < int(f) <= hi:
            raise ValueError(key)
        candidates = list(range(math.floor(lo) + 1, math.floor(hi) + 1))
        brute = []
        for k in range(1, 2001):
            angles = [math.degrees(2 * math.atan(d / (2 * k))) for d in (36, 24, 44, 33)]
            if [round(x, 2) for x in angles + [206.265 * 3.76 / k]] == values:
                brute.append(k)
        if candidates != brute:
            raise ValueError(key + " forward mismatch")
        yield (f"| {key} / VIS-{94+n} | {name} | {f} | {a} / {b} / {c} | "
               f"({lo:.5f}, {hi:.5f}] | {i} / {j} | {', '.join(map(str, candidates))} |")


if __name__ == "__main__":
    result = list(table())
    if "--show" in sys.argv:
        print("\n".join(result))
    elif REPORT.read_text(encoding="utf-8-sig").splitlines()[-9:] != result:
        raise ValueError("report rows differ")
    else:
        print("PASS 9 intervals and 18000 forward trials")
