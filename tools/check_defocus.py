"""Check paraxial defocus and recompute the Airy diameter without using archived numbers."""
from decimal import Decimal, localcontext
from fractions import Fraction

from check_supplement import ROOT, read, require


def zero():
    # J1 via its power series and bisection in the first-zero bracket in S-B, section 3.
    def j1(z):
        term = total = z / 2
        for k in range(1, 100):
            term *= -z * z / (4 * k * (k + 1))
            total += term
            if abs(term) < Decimal("1e-43"):
                return total
        raise ValueError("no convergence")

    lo, hi = Decimal("3.83"), Decimal("3.84")
    require(j1(lo) > 0 > j1(hi), "J1 bracket")
    for _ in range(105):
        half = (lo + hi) / 2
        if j1(half) > 0:
            lo = half
        else:
            hi = half
    require(hi - lo < Decimal("1e-32") and abs(j1(half)) < Decimal("1e-31"), "J1 root")
    return half


def check():
    theory = "F-69273c4c004d"
    inventory = read(ROOT / "inventory/originals.csv")
    record, = [r for r in inventory if r["file_id"] == theory]
    require(record["archive_path"].endswith("005/理论基准.md"), theory)
    src = (ROOT / record["repo_path"]).read_text(encoding="utf-8-sig")
    require("1.21967" in src and "3.831706" in src, "S-B reference")
    evidence = (ROOT / "research/science/F-ad793676b02d.csv").read_text(encoding="utf8")
    line, = [r for r in evidence.splitlines() if r.startswith("EVDS04-0034,")]
    require("6.71和12.07微米" in line and "理论基准" in line, "reported pair")
    note = (ROOT / "review/calculations/defocus.md").read_text(encoding="utf8")
    with localcontext() as ctx:
        ctx.prec = 50
        wavelength = Decimal("0.55")
        root = zero()
        pi = Decimal("3.1415926535897932384626433832795028841971693993751")
        require(str(round(root, 10)) == "3.8317059702", "J1")
        for coefficient, digits, pair in (
                (Decimal("2.44"), 3, ("6.71", "12.08")),
                (2 * Decimal("1.21967"), 6, ("6.71", "12.07")),
                (2 * root / pi, 7, ("6.71", "12.07"))):
            d = [coefficient * wavelength * n for n in (5, 9)]
            require(tuple(f"{v:.2f}" for v in d) == pair and
                    [round(v, 1) for v in d] == [Decimal("6.7"), Decimal("12.1")], pair)
            cells = "|".join(f"{v:.{digits}f}" for v in d)
            require(cells + "|" + "、".join(pair) + "|6.7、12.1|" in note, cells)
    waves = []
    for f, movement in ((5, 50), (9, 50), (9, 162)):
        n = Fraction(movement, 8 * f**2) / Fraction(55, 100)
        waves.append(n)
        row = f"|F{f}|{movement} μm|{float(n):.5f}|{movement / f:.2f} μm|"
        require(row in note, row)
    require(waves[0] == waves[2] > waves[1] and waves[0] / waves[1] == Fraction(81, 25), "scaling")


if __name__ == "__main__":
    check()
    print("PASS J1 zero, three coefficient conventions and matched defocus in waves.")
