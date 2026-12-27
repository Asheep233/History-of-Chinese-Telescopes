"""S00 pp.4-19,100-109. Read-only arithmetic checks, Python 3 standard library.

python -B tools/verify_visual.py
Angles assume a distortion-free rectilinear objective, centred plane normal to
the axis and infinity focus. Pixel scale is the local differential at field
centre. No prescription, image measurement or optical acceptance is implied.
"""
from pathlib import Path
import csv
import math as m
import re

BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE / "research/science/F-bddb7fee13b6.csv"
ARC = 3600 * 180 / m.pi
PITCH = 3.76  # micrometres, hypothetical unless otherwise specified


def sample(f, p=PITCH):
    return (p / 1000) * ARC / f


def width(f, w):
    return 2 * m.degrees(m.atan2(w, 2 * f))


def rayleigh(d, wave_nm=550):
    return ARC * 1.22 * wave_nm * 1e-6 / d


def show(label, *nums):
    print(label, *(f"{n:.8f}" for n in nums))


def read_neutral():
    with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
        rows = {r["定位ID"][4:7]+r["定位ID"][-3:]: r["原文合行"]
                for r in csv.DictReader(stream)
                if 4 <= int(r["PDF页"]) <= 19 or 100 <= int(r["PDF页"]) <= 109}
    assert len(rows) == 237
    return rows


def visual(rows):
    show("C1 prices", 499 - 429, 1990 - 499, 999 / 499, 899 / 499)
    for n in ("007008", "007009", "007010"):
        d, f, price, ratio, wage, income = map(float, re.findall(r"\d+(?:\.\d+)?", rows[n].replace("EQ2", "").replace("EQ3-D", "")))
        a, b, c = f/d, price*12/37147, price*12/19109
        assert [round(x, 2) for x in (a, b, c)] == [ratio, wage, income]
        show("C1 " + n, a, b, c, b*10)
    show("C1 monthly", 37147/12, 19109/12, 14040/12)
    for d, f in ((60,700),(70,700),(150,1000),(120,1000),(80,600),
                 (100,600),(100,750),(100,900),(120,900),(114,900)):
        show(f"C2 {d}/{f} N, cone-deg, Airy-diam-um, Rayleigh-arcsec",
             f/d, m.degrees(m.atan2(d, 2*f)), 2.44*.55*f/d, rayleigh(d))
    for f in (500, 1000):
        show(f"C3 field {f}, exact-deg, approx-deg", width(f,27),57.3*27/f)
    for d,f,ep in ((80,400,10),(80,600,10),(80,600,9),(80,600,5),
                   (80,600,15),(100,900,18),(100,900,9),(100,900,6),
                   (100,900,3.5),(120,900,9)):
        show(f"C4 {d}/{f} ep{ep} power, pupil-mm", f/ep, d*ep/f)
    show("C4 158x ep, pupil",600/158,80/158)
    show("C5 extended equal 9 mm, apparent area same pupil", (1/1.2)**2, (50/40)**2)
    show("C5 relative areas", (120/60)**2, (120/100)**2, (114/100)**2, (120/127)**2)
    show("C5 comparison at 20x with 4-mm eye, effective D", min(120,20*4),min(100,20*4))
    show("C5 apparent at 150x arcmin, Dawes, Moon 0.5 deg mm",2.3*150/60,116/100,2*900*m.tan(m.radians(.25)))
    digits = list(map(int, rows["018011"][:13]))
    assert sum(a*b for a,b in zip(digits,[1,3]*6+[1])) % 10 == 0


def fields(rows):
    r = m.hypot(22,16.5)
    small = m.hypot(18,12)
    show("C6 full, larger radii, delta, area change, 45 spare", small, r,
         r-small, 44*33/(36*24)-1, 22.5-small)
    for k in [f"100{i:03}" for i in range(10,19)]+[f"101{i:03}" for i in range(2,9)]:
        _,value,*parts=rows[k].split("｜")
        f = float(value)
        observed = list(map(float,re.findall(r"\d+\.\d+", " ".join(parts))))
        calc = [width(f,w) for w in (36,24,44,33)] + [sample(f)]
        assert [round(v,2) for v in calc] == observed, (k,calc,observed)
        # Equispaced pixels on a tangent plane subtend unequal angles and sky areas.
        radial = 1 / (1+(r/f)**2)
        tangent = m.sqrt(radial)
        show("C7 "+k+" centre, radial, tangent arcsec, area factor",calc[-1],
             calc[-1]*radial, calc[-1]*tangent, radial*tangent)
    show("C7 600 fields", width(600,36), width(600,44))
    show("C7 6D semi-diag, ASI1600 size and semi-diag", m.hypot(35.8,23.9)/2,4656*.0038,3520*.0038,m.hypot(4656,3520)*.0019)


def photon_and_optics():
    q = .6
    show("C8 ideal relative SNR, exposure",m.sqrt(q),1/q)
    # Uniform source and background, independent Poisson counts. Background
    # mean assumed known. A fixed additive component can also represent dark.
    def snr(s,b):
        return s / m.sqrt(s+b)
    for label, b in (("attenuated",240),("fixed",400)):
        rel = snr(60,b)/snr(100,400)
        show("C8 "+label+" SNR ratio, exposure",rel,1/rel**2)
    show("C9 Esprit", 1050*.77,810/1050,810/150,22-m.hypot(18,12),18-m.hypot(18,12))
    show("C9 nominal plate travel mm, t=2 n=1.5", 2*(1-1/1.5))
    show("C9 FSQ85, 61, FRA",450/85,450*1.01,455/85,270/61,280/72)
    for f in (910,624,618.6):
        show(f"C10 {f} N, centre arcsec, field, critical pitch for full incoherent passband at 550nm",
             f/130, sample(f), width(f,36), .55*f/(2*130))
    show("C10 report f given 1.254, 180min/180s, 80x180s min",ARC*.00376/1.254,180*60/180,80*180/60)
    for w,h in ((23.5,15.7),(36,24),(44,33)):
        show("C10 sampled radius for w="+str(w),m.hypot(w,h)/2)


def diagnosis():
    z = 36000*m.sin(m.radians(.05))
    show("C11 axial difference sin vs tan, diam, pix, half, half diam, half pix",
         z,36000*m.tan(m.radians(.05)),z/5,z/5/PITCH,z/2,z/10,z/10/PITCH)
    show("C11 focus z=x-1.5y, corners um",*(x-1.5*y for x,y in ((18,12),(-18,-12),(18,-12),(-18,12))))
    show("C11 centred 90-degree rotation shared rectangle fraction",24*24/(36*24))
    show("C11 M45 minutes",31*300/60)
    for f,p,w,h in ((992,3.76,36,24),(1240,4.63,19.2,13),(1240,4.63,4144*.00463,2822*.00463)):
        show(f"C12 f={f}, p={p} N, sampling, width, height, radius",f/155,sample(f,p),width(f,w),width(f,h),m.hypot(w,h)/2)
    show("C12 illumination, angular scale, full horizontal ratio for same chip, mixed pixel solid angle factor",
         (8/6.4)**2,1240/992,width(992,36)/width(1240,36),((3.76/992)/(4.63/1240))**2)


if __name__ == "__main__":
    data = read_neutral()
    visual(data)
    fields(data)
    photon_and_optics()
    diagnosis()
