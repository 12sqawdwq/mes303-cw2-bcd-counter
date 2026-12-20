"""Hand calculations for Task 1: symmetric inverter sizing, delay, power and buffer taper.

Device data come from Spectre on the school GPDK045 v6.0 kit (tt, 1.1 V, 25 C, L = 45 nm),
recorded in gpdk045.md. The models are first order; compare with simulation, not as a spec.
"""

import math

VDD = 1.1  # V
F_CLK = 100e6  # Hz, one rising and one falling output edge per period
C_LOAD = 10.0  # fF, test load from conventions.md
WN = 0.240  # um
WP = 0.450  # um, chosen size
LN2 = math.log(2)

# Average of Vds/Id at |Vds| = VDD and VDD/2, |Vgs| = VDD, for Wn = 240 nm and Wp = 450 nm.
R_N = 6.44  # kOhm
R_P = 6.39  # kOhm
# Total drain capacitance with the device off at |Vds| = VDD/2, including junctions.
CDD_N = 0.430  # fF/um
CDD_P = 0.553  # fF/um
# Measured input capacitance of the Wn/Wp = 240/450 nm inverter, Miller charge included.
C_IN_SCHEMATIC = 0.587  # fF


def symmetric_wp(wn):
    """PMOS width giving equal pull-up and pull-down resistance."""
    return wn * (R_P * WP) / (R_N * WN)


def output_parasitic(wn, wp):
    return CDD_N * wn + CDD_P * wp


def step_delays(wn, wp, c_load):
    """50% delays for a step input, returned as (tPHL, tPLH) in ps."""
    c = c_load + output_parasitic(wn, wp)
    r_n = R_N * WN / wn
    r_p = R_P * WP / wp
    return LN2 * r_n * c, LN2 * r_p * c


def switching_power(c_total):
    """Supply power in uW for charging c_total once per period."""
    return c_total * VDD**2 * F_CLK * 1e-9


def main():
    wp_sym = symmetric_wp(WN)
    print(f'Equal-resistance PMOS width: {wp_sym * 1000:.1f} nm (Wp/Wn = {wp_sym / WN:.3f})')

    c_par = output_parasitic(WN, WP)
    t_phl, t_plh = step_delays(WN, WP, C_LOAD)
    print(f'INV output parasitic: {c_par:.3f} fF')
    print(f'INV tPHL = {t_phl:.1f} ps, tPLH = {t_plh:.1f} ps, tpd = {(t_phl + t_plh) / 2:.1f} ps')
    print(f'INV switching power: {switching_power(C_LOAD + c_par):.3f} uW')

    # Logical effort, with the measured inverter as the unit stage.
    tau = LN2 * (R_N + R_P) / 2 * C_IN_SCHEMATIC
    p_inv = c_par / C_IN_SCHEMATIC
    path_effort = C_LOAD / C_IN_SCHEMATIC
    best_stage_effort = math.sqrt(path_effort)
    print(f'tau = {tau:.2f} ps, p_inv = {p_inv:.2f}, path effort F = {path_effort:.2f}')
    print(f'Optimal stage count {math.log(path_effort, 4):.2f}; a non-inverting buffer needs 2')
    print(f'Two-stage optimum stage effort {best_stage_effort:.2f}')
    print(f'Single INV: {(path_effort + p_inv) * tau:.1f} ps')
    for k in (2, 3, best_stage_effort, 4, 5):
        delay = (k + p_inv + path_effort / k + p_inv) * tau
        c_switched = (c_par + k * C_IN_SCHEMATIC) + (C_LOAD + k * c_par)
        print(f'BUF 1x-{k:.2f}x: {delay:.1f} ps, {switching_power(c_switched):.3f} uW')


if __name__ == '__main__':
    main()
