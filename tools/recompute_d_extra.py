"""S-D supplementary review. Independent geometric and dimensional checks.

Each key is the Dplus input ordinal, not the original reviewer's claim ID.
Inputs use the units given in the row notes. No project data are imported.
"""
from math import atan, degrees, exp, hypot, isclose, pi, radians, sin, tan


def rayleigh(outer_mm):
    """Ideal unobstructed circular pupil at 550 nm, in arcsec."""
    return degrees(1.22 * 550e-9 / (outer_mm/1000)) * 3600


def checks():
    angle = radians(0.05)
    dz = 36000 * tan(angle)
    r35 = hypot(18, 12)
    r44 = hypot(22, 16.5)
    x, y = 3032*0.0078, 2016*0.0078
    loss = ((1.5-1)/(1.5+1))**2
    yield 1, (360*.75, 270/61, 400*.7, 280/72)
    yield 5, (180*7, 1260/5, 180/252, rayleigh(180))
    yield 8, (1295/185, rayleigh(185), 17.2-14.9)
    yield 10, (900/120,)
    yield 12, (31/635, 127/635, exp(-(2*pi*31/635)**2))
    yield 13, (17.1-13.25,)
    yield 15, (998/181, 18.7-15)
    yield 17, (.980-.883,)
    yield 19, (1240*.8, 1260*.8, (1260-1240)*.8,
               1008/992, *(degrees(2*atan(18/f)) for f in (992, 1008)))
    yield 20, (r35, r44, r44-r35, (44*33/(36*24)-1)*100)
    yield 21, (120/100, (120/127)**2*100)
    yield 25, ((17-15)*60 + 58-31,)
    yield 26, (loss*100, *((1-r)**k*100 for r in (loss, .005) for k in (4, 6)))
    yield 27, (1240/155,)
    yield 32, (*(50/n for n in (5,9)), *(2.44*.55*n for n in (5,9)))
    yield 33, (dz, dz/5, dz/5/3.76, dz/2, dz/10, 36000*sin(angle))
    yield 34, (*((d/80)**k for d in (180,203) for k in (2,3)),)
    yield 37, (180*7, 180*7*.8, 7*.8)
    yield 45, (180*5.6,)
    yield 46, (450/85, 450*1.01, 44/2)
    yield 48, (5*24/60, 10*18/60, x, y, hypot(x, y)/2)
    yield 49, (1+2, 3*60)
    yield 51, (910/130, 910*.8, 910*.8/130)
    yield 54, (150/80, (150/80)**2, (150/80)**3)


if __name__ == "__main__":
    cases = dict(checks())
    assert len(cases) == 24
    assert cases[5][0] == cases[37][0]
    assert isclose(cases[19][1], cases[45][0], rel_tol=1e-12)
    assert cases[20][1] == 27.5
    assert cases[26][1] > cases[26][2]
    assert cases[32][0] > cases[32][2] and cases[32][1] < cases[32][3]
    assert abs(cases[33][0] - cases[33][-1]) < .00002
    assert round(cases[48][-1], 2) == 14.20
    for number, values in cases.items():
        print(f"DX-{number:02d}", *(format(v, ".9f") for v in values))
