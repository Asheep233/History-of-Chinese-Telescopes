"""Independent S-B pilot. Run python tools/recompute_b.py. No network or file writes."""

from math import atan, degrees, exp, hypot, isclose, pi, radians, sin, tan

MM, UM, NM = 1e-3, 1e-6, 1e-9  # SI lengths per unit
ARC = 648000 / pi  # arcsec/radian


def check(x, y):
    """Scale-free comparisons, for floating-point identities only."""
    if not isclose(x, y, rel_tol=1e-12, abs_tol=1e-14):
        raise ArithmeticError((x, y))


def show(case, label, *values):
    print(f"CAL-B-{case:04d}", label, *values)


def j1_over_x(x):
    """2 J1(x)/x via the convergent Taylor series, used only for 0 <= x <= 4."""
    term = total = 1.0
    for k in range(1, 30):
        term *= -(x * x / 4) / (k * (k + 1))
        total += term
    return total


def airy_root():
    lo, hi = 3.8, 4.0
    check(j1_over_x(0), 1)
    if not (j1_over_x(lo) > 0 > j1_over_x(hi)):
        raise ArithmeticError("Airy root bracket")
    for _ in range(52):
        mid = (lo + hi) / 2
        if j1_over_x(mid) > 0:
            lo = mid
        else:
            hi = mid
    check(j1_over_x(mid), 0)
    return mid / pi


def marechal(sigma, wave):
    """Extended Marechal approximation. Arguments in m, single-pass OPD and wavelength."""
    if sigma < 0 or wave <= 0:
        raise ValueError("Invalid optical path RMS or wavelength")
    return exp(-((2 * pi * sigma / wave) ** 2))


def fov(width, focal):
    return 2 * atan(width / (2 * focal))


def main():
    k = airy_root()
    wave = 550 * NM
    for f in (0.4, 0.8):
        d = 0.08
        # Illustrative constant secondary spectrum, not measured data.
        defocus = 0.0005 * f
        spot = abs(defocus) * d / f
        airy = 2 * k * wave * f / d
        show(1, "f[m],d_geo[um],d_Airy[um],ratio", f, spot / UM, airy / UM, spot / airy)
    for d, f, eye in [(80,400,10), (80,600,10), (80,600,9), (100,900,9),
                      (80,600,15), (100,900,18), (100,900,3.5), (100,900,6)]:
        diameter, objective, eyepiece = d * MM, f * MM, eye * MM
        mag = objective / eyepiece
        pupil = diameter / mag
        check(pupil / MM, eyepiece / (objective / diameter) / MM)
        show(2, "D,f,e[mm],mag,pupil[mm]", d, f, eye, mag, pupil / MM)
    ray = wave / (100 * MM)
    show(3, "coefficient,Rayleigh[arcsec] exact and 1.22,Dawes[arcsec]",
         k, k * ray * ARC, 1.22 * ray * ARC, 116 / 100)
    for d in (0.1, 0.12):
        show(4, "D[m],N,cone half-angle[deg]", d, 0.9 / d, degrees(atan(d / 1.8)))
    show(5, "image scale ratio and focal difference[mm]",
         0.8 * tan(0.001) / (0.4 * tan(0.001)), (110 * MM * 7 - 655 * MM) / MM)
    for reflectance in (((1.5 - 1) / (1.5 + 1)) ** 2, 0.005):
        for n in (4, 6):
            direct = (1 - reflectance) ** n
            check(direct, (1 - reflectance) ** (n // 2) * (1 - reflectance) ** (n // 2))
            show(6, "R,n,direct[%]", reflectance, n, 100 * direct)
    check(marechal(0, wave), 1)
    show(7, "S for 1/14 wave: exp and linearized",
         marechal(wave / 14, wave), 1 - (2 * pi / 14) ** 2)
    # Unit conversion only. Each original report supersedes the RMS-only estimate.
    samples = [
        ("2014-20003", 543, 28, .901), ("2014-20003", 543, 21, .944),
        ("2014-20003", 473, 27, .876), ("2014-20003", 473, 22, .918),
        ("2016-40002", 635, 41, .886), ("2016-40002", 635, 31, .910),
        ("2016-40002", 635, 17, .971), ("2016-40002", 543, 23, .933),
        ("2016-40002", 543, 16, .965), ("2016-40002", 473, 39, .801),
        ("2016-40002", 473, 25, .897), ("2012-03001+corrector", 543, 39, .817),
        ("2015-47001", 635, 24, .947), ("2015-47001", 543, 15, .972),
        ("2015-47001", 473, 13, .972), ("D155-01-transcribed", 532, 12.236, .980),
        ("D155-01-transcribed", 632.8, 35.437, .883)]
    for ref, lam, sigma, quoted in samples:
        est = marechal(sigma * NM, lam * NM)
        show(8, "id,lambda,RMS[nm],S_recorded,S_est,est-recorded", ref, lam,
             sigma, quoted, est, est - quoted)
    for ref, pos in [("2010-44001", (0,-490,420)), ("2014-20003", (0,-160,-110)),
                     ("2012-03001", (0,0,-10)), ("2016-40002", (0,-20,10))]:
        z = [x * UM for x in pos]
        show(9, "id,R,G,B,range[um]", ref, *pos, (max(z) - min(z)) / UM)
    show(10, "150mm area[m^2],180mm area ratio/D80,203mm area ratio/D80",
         pi * (0.15 / 2) ** 2, (0.18 / 0.08) ** 2, (0.203 / 0.08) ** 2)
    diag = hypot(0.044, 0.033)
    check(diag / MM, 55)
    show(11, "sensor diagonal[mm],semi-diagonal[mm]", diag / MM, diag / (2 * MM))
    show(12, "180 EDT/EDF focal lengths[mm],206 EDF N,206mm F8 focal length[mm]",
         .18 * 9 / MM, .18 * 7 / MM, 1.62 / .206, .206 * 8 / MM)
    px = 3.76 * UM
    for focal in (0.25, 1.008, 1.26):
        approx = ARC * px / focal
        exact = ARC * fov(px, focal)
        check(approx, 3600 * degrees(px / focal))
        for w, h in [(0.036,0.024), (0.044,0.033)]:
            show(13, "f,w,h[m],fields[deg],corner[mm],central[arcsec/px],approx-exact",
                 focal, w, h, degrees(fov(w, focal)), degrees(fov(h, focal)),
                 hypot(w, h) / (2 * MM), approx, approx - exact)
    for n in (1, 1.5):
        t = 2 * MM
        show(14, "example t=2mm,n,axial shift[mm]", n, t * (1 - 1 / n) / MM)
    angle, span = radians(.05), .036
    dz = span * tan(angle)
    show(15, "z delta[um],end-focus blur[um],pixels,center-focus blur[um],tan-sin[um]",
         dz / UM, dz / 5 / UM, dz / 5 / px, dz / 10 / UM, (dz - span * sin(angle)) / UM)
    f = .18 * 7
    show(16, "f1,f2[mm],N2,width ratio for 44mm", f / MM, .8 * f / MM,
         .8 * f / .18, fov(.044, .8 * f) / fov(.044, f))
    for diameter in (.15,.145,.14):
        n = 1.2 / diameter
        show(17, "nominal/real/test D[m],N,543nm diameter[um],cutoff[lp/mm]",
             diameter, n, 2.44 * n * 543 * NM / UM, MM / (n * 543 * NM))
    # Equal-area pupil zones at opposite phases give cos^2(a), not exp(-a^2).
    phase = 2 * pi * 41 / 635
    show(18, "equal-area two-level S and exponential S for same RMS",
         1 - sin(phase) ** 2, exp(-phase ** 2))
    # For a phase map with this RMS and uniform illumination, cos(x) >= 1-x^2/2.
    # This gives a lower bound on the peak. It does not identify the measured map.
    show(18, "lower bound for a uniform pupil at the quoted rms", max(0, 1 - phase**2 / 2)**2)


if __name__ == "__main__":
    main()
