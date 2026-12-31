"""Small counterexamples for review/decisions/gaps.md. No product simulation."""
from math import asin, cos, degrees, isclose, pi, radians, sin, atan


def require(test, detail):
    if not test:
        raise ValueError(detail)


def power(p, q, gap):
    # y in metres, u in radians. Trace one initially parallel ray at unit height.
    # The output slope for a ray of unit height gives minus system power.
    y, u = 1, 0
    u -= y*p
    y += gap*u
    u -= y*q
    return -u


def main():
    base = power(4, -2, .01)
    pert = power(4, -2, .0101)
    require(isclose(base, 2.08) and isclose(pert, 2.0808), "thin lens equivalent power")
    require(isclose(power(4, -2, 0), 2), "contact limit")
    # General linearization includes two partial derivatives and a gap term.
    h, dp, dq, ds = .00001, 1e-5, -1e-5, 2e-6
    rate = (1+.02)*dp+(1-.04)*dq+8*ds
    deriv = (power(4+h*dp, -2+h*dq, .01+h*ds)-power(4-h*dp, -2-h*dq, .01-h*ds))/(2*h)
    require(isclose(rate, deriv, abs_tol=5e-11), "symmetric difference")
    print(f"173 equivalent power {base:.6f} to {pert:.6f} 1/m, derivative {rate:.8f} 1/m/K")

    a = radians(1/60)
    exact = degrees(asin(1.5*sin(a))-a)*3600
    require(abs(exact-30) < 2e-6, "small wedge")
    print(f"001 wedge {exact:.8f} arcsec, paraxial 30")

    # A planar detector may rotate while the centre is held at the same distance.
    tilt = radians(.05)
    diff = 36_000*sin(tilt)
    require(isclose(diff, 31.41592255, abs_tol=1e-7), "rotation, physical width")
    require(isclose(atan(sin(tilt)/cos(tilt)), tilt), "projection")
    print(f"190 physical width, edge-to-edge {diff:.7f} um")

    # Clear aperture constraints alone do not determine the measured PSF.
    # Compare first-dark diameters at the focal plane, not angular resolution.
    for aperture, f_number in [(80, 5), (160, 5), (160, 9)]:
        dia = 2*1.22*.55*f_number
        arc = 1.22*.00055/aperture*180*3600/pi
        print(f"077 D {aperture}, f/{f_number}: {dia:.3f} um diameter, {arc:.5f} arcsec radius")
    require(910*8/10 == 728 and isclose(7*.8, 5.6), "AT130 reduction")
    require(93.78-75.08 > 17 and isclose(93.78-75.08, 18.7), "two V3 shoulders")
    require((17-33, 29-17) == (-16, 12), "effective travel")
    require(isclose(1620/206, 7.8640776699) and 206*8-1620 == 28, "AP 206 EDF")
    print("PASS scoped calculations, independent decisions remain open")


if __name__ == "__main__":
    main()
