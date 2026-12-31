"""S-D blind pilot v1.0. Run with Python 3.10+ from the project root.

Inputs transcribed from the draft-two passages listed in D-blind.csv and
from OHARA's 25-04 data sheet. Neither a fit to measurements nor a validator
of the claims in a previous review. No external packages or network calls.
"""

from math import atan, cos, degrees, exp, pi, radians, tan


def check(x, expected):
    # Small, well-conditioned formulae. Tolerance is for roundoff only.
    if abs(x - expected) > 1e-12 + 1e-12 * max(abs(x), abs(expected)):
        raise ArithmeticError((x, expected))


def expansion(length_m, alpha_per_K, dT_K):
    return length_m * alpha_per_K * dT_K


def torque(mass_kg, arm_m, elevation_deg=0):
    return mass_kg * 9.81 * arm_m * cos(radians(elevation_deg))


def run():
    def report(number, quantity, *values):
        print(f"CAL-D-{number:04d}", quantity, *(repr(x) for x in values))

    # SI base units. Positive +z toward sensor. Clearances are diametral
    # unless explicitly halved. For concentric contacts only.
    mm, um, nm = 1e-3, 1e-6, 1e-9
    dT = -20
    tube = expansion(700 * mm, 23e-6, -10)
    check(tube / um, -161)
    report(1, "tube_um, F7_quarter_wave_half_zone_at_550nm_um",
           tube / um, 2 * 550 * nm * 7**2 / um)
    ring = expansion(150 * mm, 23e-6, dT)
    for i, alpha in enumerate((14.3e-6, 14.5e-6), 2):
        lens = expansion(150 * mm, alpha, dT)
        gap = ring - lens
        check(gap, expansion(150 * mm, 23e-6 - alpha, dT))
        report(i, "glass_um, ring_um, delta_gap_um, delta_radial_um",
               lens / um, ring / um, gap / um, gap / (2 * um))
    # Same nominal lens, a distinct 20 to 0 deg C scenario only.
    local = 150 * mm * (-10 * 142e-7 - 10 * 140e-7)
    report(4, "20_to_0C_glass_um, delta_gap_um", local / um, (ring - local) / um)
    report(5, "delta_diameter_magnitude_80_150_um",
           *(abs(expansion(d * mm, 10e-6, dT)) / um for d in (80, 150)))
    check(expansion(0.100, 1e-5, -20) / mm, -0.020)
    check(expansion(0.150, 0, -20), 0)
    check(expansion(0.150, 1e-5, 0), 0)
    report(6, "mean_abs_motion_um_per_K",
           *(abs(-delta * mm / dT) / um for delta in (0.8, 1.2)))
    report(7, "torque_100_200_500_mm_Nm",
           *(torque(2, arm * mm) for arm in (100, 200, 500)))
    check(torque(2, 0.5), 9.81)
    check(torque(2, 0.5, 90), 0)
    check(torque(2, 0.2), 2 * torque(2, 0.1))
    report(8, "slip_converted_um_per_mm", *(p / 100 * mm / um for p in (.04, .27, .78)))
    report(9, "slip_reverse_percent, interval_mm",
           *(x * um / mm * 100 for x in (4, 27, 78)), (14.95 - 14.57))
    k = (150 * mm) / (80 * mm)
    report(10, "linear_area_volume_ratios", k, k**2, k**3)
    report(11, "independent_all_pass", .9**3, .7**3)
    # The small-aberration approximation is a scale check only.
    report(12, "Marechal_635nm_at_41_31_17nm_RMS",
           *(exp(-(2 * pi * s * nm / (635 * nm))**2) for s in (41, 31, 17)))
    report(13, "100ED_3.5_6mm_powers", 900 / 3.5, 900 / 6)
    ratio = (1200 * mm) / (1050 * mm)
    report(14, "7mm_powers, reference_image_ratio, irradiance_ratio",
           1200 / 7, 1050 / 7, ratio, ratio**2)
    report(15, "Rayleigh_at_550nm_100_155_185_203_arcsec",
           *(degrees(1.22 * 550 * nm / (d * mm)) * 3600 for d in (100, 155, 185, 203)))
    inch = 25.4 * mm
    report(16, "7_8in_mm, nominal_delta_f_mm, exact_8in_to_185_delta_f_mm",
           7 * inch / mm, 8 * inch / mm, (203 - 185) * 7, (8 * inch / mm - 185) * 7)
    report(17, "delta_OTA_kg, delta_kit_kg, area_gain_pct, kit_gain_pct",
           18.5 - 14.9, 23.5 - 17.2, ((203 / 185)**2 - 1) * 100, (23.5 / 17.2 - 1) * 100)
    report(18, "203_f_ratios, 206_f_ratio", 1800 / 203, 1421 / 203, 1620 / 206)
    report(19, "36mm_sensor_250mm_FOV_deg, 36x24_diagonal_mm",
           degrees(2 * atan(36 * mm / (2 * 250 * mm))), (36**2 + 24**2)**0.5)
    report(20, "3_3.4_in_mm, 4.1in_mm, 24tpi_pitch_mm",
           3 * inch / mm, 3.4 * inch / mm, 4.1 * inch / mm, inch / mm / 24)
    dz = 36 * mm * tan(radians(.05))
    report(21, "36mm_0.05deg_delta_z_um, F5_edge_and_midfocus_diameters_um",
           dz / um, dz / 5 / um, dz / 10 / um)
    report(22, "V3_shoulders_delta_mm, travel_deltas_mm, Pleiades_mass_delta_kg",
           93.78 - 75.08, 17 - 33, 29 - 17, 18.7 - 15)
    report(23, "90_to_45_reflector_delta_deg", (45 - 90) / 2)
    report(24, "Borg_1050_critical_zone_um_at_550nm, fraction",
           4.88 * 550 * nm * (1050 / 125)**2 / um, 65 / 67)
    report(25, "illustrative_point_load_100_to_200mm_inertia_kg_m2",
           2 * .100**2, 2 * .200**2)
    report(26, "Pleiades_and_ES127_ratios", 998 / 181, 952 / 127)


if __name__ == "__main__":
    run()
