"""CALC-02: nominal sensor geometry, no external dependencies."""
from math import atan, asin, degrees, radians, sin, tan, isclose
import csv
from pathlib import Path
import re

def field(width_mm, focal_mm):
    return degrees(2 * atan(width_mm / (2 * focal_mm)))

def scale(pitch_um, focal_mm):
    return degrees(pitch_um / 1000 / focal_mm) * 3600

def blur(angle_deg, span_um, number):
    return span_um * sin(radians(angle_deg)) / number

def main():
    for f, aperture, pitch, w, h in [(910,130,3.76,36,24), (624,130,3.76,36,24),
                                      (992,155,3.76,36,24), (1240,155,4.63,19.2,13)]:
        print(f, f/aperture, scale(pitch,f), field(w,f), field(h,f), degrees(w/f))
        assert isclose(2*f*tan(radians(field(w,f))/2), w)
    assert field(36,624) < 3.305 < degrees(36/624)
    print("width at 3.305 deg", 1248*tan(radians(3.305/2)))
    lo, hi = (scale(3.76,1)/s for s in (1.2545,1.2535))
    print("f interval", lo, hi, scale(3.76,618.6))
    assert lo < 618.55 < 618.65 < hi < 624
    for span in (36000,18000):
        limit = degrees(asin(5*3.76/span))
        print("tilt", span, limit, blur(.05,span,5), blur(.05,span,5)/3.76)
        assert isclose(blur(limit,span,5),3.76)
        assert blur(limit-.00001,span,5) < 3.76 < blur(limit+.00001,span,5)
    assert blur(.05,18000,5) < 3.76 < blur(.05,36000,5)
    for a,b in [(36,19.2),(24,13)]:
        fixed = field(a,992)/field(a,1240)
        swap = field(a,1240)/field(b,1240)
        print("field ratios", fixed, swap, fixed*swap)
        assert isclose(fixed*swap,field(a,992)/field(b,1240))
    print("sampling ratio", 1.25*3.76/4.63)
    assert isclose(1.25*3.76/4.63,scale(3.76,992)/scale(4.63,1240))
    root = Path(__file__).resolve().parents[1]
    doc = (root/"review/calculations/calc02-bounds.md").read_text(encoding="utf-8-sig")
    with (root/"review/independent/visual-input.csv").open(encoding="utf-8-sig",newline="") as src:
        entries = {row[0]:row[1].split("|") for row in csv.reader(src) if row}
    assert doc.count("| B2-") == 10
    for line in doc.splitlines():
        if line.startswith("| B2-"):
            ids = re.findall(r"B2-P\d{3}-L\d{3}",line)
            refs = re.findall(r"VIS-\d{3}",line)
            assert ids and refs and all(any(i in entries[r] for r in refs) for i in ids), line
    print("PASS")

if __name__ == "__main__":
    main()
