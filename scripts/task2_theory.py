"""Hand calculations for Task 2: NAND2 sizing, pulse detector width and JK flip-flop timing.

Logical effort, with the Task 1 inverter (Wn = 240 nm, Wp = 450 nm) as the unit gate.
Delays assume step inputs, so expect simulation to be slower (Task 1 measured about 12%).
"""

from task1_theory import C_IN_SCHEMATIC as C_U, C_LOAD, CDD_N, CDD_P, LN2, R_N, R_P, WN, WP

TAU = LN2 * (R_N + R_P) / 2 * C_U  # ps
P_INV = (CDD_N * WN + CDD_P * WP) / C_U
G_NAND = 4 / 3
# Two series NMOS at 2 Wn match the inverter pull-down; two parallel PMOS keep Wp.
WN_NAND, WP_NAND = 2 * WN, WP
P_NAND = (CDD_N * WN_NAND + 2 * CDD_P * WP_NAND) / C_U
C_NAND = G_NAND * C_U  # input capacitance per NAND2 input


def inv(load):
    """Delay in tau of a unit inverter driving load fF."""
    return load / C_U + P_INV


def nand(load):
    return G_NAND * load / C_NAND + P_NAND


def ps(delay):
    return delay * TAU


def main():
    print(f'tau = {TAU:.2f} ps, p_inv = {P_INV:.2f}, NAND2 Wn = {WN_NAND * 1000:.0f} nm,'
          f' Wp = {WP_NAND * 1000:.0f} nm, g = {G_NAND:.2f}, p = {P_NAND:.2f}')
    print(f'NAND2 driving {C_LOAD:.0f} fF: {ps(nand(C_LOAD)):.1f} ps')

    # Latch node X or XB drives the other latch NAND2, one gating NAND2 and one output inverter.
    latch = nand(2 * C_NAND + C_U)
    sb = nand(C_NAND)  # final gating NAND2 into the latch
    data = nand(C_U) + inv(C_NAND)  # NAND2(J, XB) then INV, into the final gating NAND2
    pulse_b = nand(C_U)  # PTD NAND2 driving its output inverter
    pulse = inv(2 * C_NAND)  # P drives both gating NAND2 gates
    out = inv(C_LOAD)  # output inverter with the test load

    for n in (3, 5, 7):
        chain = (n - 1) * inv(C_U) + inv(C_NAND)
        print(f'PTD with {n} inverters: ideal pulse width {ps(chain):.1f} ps')

    min_width = 2 * latch  # X crosses 50%, then XB holds it
    max_width = sb + latch + data  # new X returns to the gating gate
    print(f'Pulse width window: {ps(min_width):.1f} to {ps(max_width):.1f} ps')

    p_rise = pulse_b + pulse
    print(f'CLK to P: {ps(p_rise):.1f} ps')
    print(f'tcq, Q rising (SB, X up, XB down, Q up): {ps(p_rise + sb + 2 * latch + out):.1f} ps')
    print(f'tcq, Q falling (RB, XB up, Q down): {ps(p_rise + sb + latch + out):.1f} ps')
    print(f'Setup: {ps(data - p_rise):.1f} ps; hold: {ps(p_rise - data):.1f} ps plus the pulse width')


if __name__ == '__main__':
    main()
