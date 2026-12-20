"""Logic and timing checks for Task 3: synchronous BCD counter built from JK flip-flops.

Verifies the excitation equations against the 0-9 count, traces all six unused states,
and estimates the critical path with the Task 2 logical-effort model.
"""

from task2_theory import C_NAND, C_U, inv, nand, ps

C_LOAD = 10.0  # fF on each counter output


def bits(state):
    return [(state >> i) & 1 for i in range(4)]  # Q0..Q3


def excitation(state):
    """J and K inputs for each flip-flop, as built from NAND2 and INV gates."""
    q0, q1, q2, q3 = bits(state)
    j2 = q1 & q0
    return [(1, 1), (q0 & (1 - q3), q0), (j2, j2), (q2 & j2, q0)]


def next_state(state):
    out = 0
    for i, (q, (j, k)) in enumerate(zip(bits(state), excitation(state))):
        out |= (j & (1 - q) | (1 - k) & q) << i
    return out


def required(q, q_next):
    """Allowed (J, K) for one JK transition; None marks a don't-care."""
    return {(0, 0): (0, None), (0, 1): (1, None), (1, 0): (None, 1), (1, 1): (None, 0)}[(q, q_next)]


def main():
    print('State  Next  J3K3 J2K2 J1K1 J0K0')
    for s in range(10):
        n = (s + 1) % 10
        ex = excitation(s)
        for i, (q, q_next) in enumerate(zip(bits(s), bits(n))):
            for got, want in zip(ex[i], required(q, q_next)):
                assert want is None or got == want, (s, i)
        assert next_state(s) == n
        print(f'{s:04b}   {n:04b}  ' + ' '.join(f'{j}{k}  ' for j, k in reversed(ex)))

    print('Unused states:')
    for s in range(10, 16):
        path = [s]
        while path[-1] >= 10:
            path.append(next_state(path[-1]))
            assert len(path) <= 4, path
        clocks = len(path) - 1
        print('  ' + ' -> '.join(f'{p:04b}' for p in path) + f'  ({clocks} clock{"s" * (clocks > 1)})')

    # Critical path: Q0 -> NAND2(Q1, Q0) -> INV (J2, K2) -> NAND2(Q2, J2) -> INV (J3).
    pulse = nand(C_U) + inv(2 * C_NAND)
    latch = nand(2 * C_NAND + C_U)
    q0_fanout = 4 * C_NAND  # NAND2 for J1 and J2, and the K1 and K3 gates
    tcq = pulse + nand(C_NAND) + 2 * latch + inv(C_LOAD + q0_fanout)
    logic = nand(C_U) + inv(3 * C_NAND) + nand(C_U) + inv(C_NAND)
    data_to_gate = nand(C_U) + inv(C_NAND)
    setup = data_to_gate - pulse
    period = tcq + logic + setup
    print(f'tcq (Q0 rising, 10 fF + 4 gate inputs) = {ps(tcq):.1f} ps')
    print(f'J3 logic = {ps(logic):.1f} ps, setup = {ps(setup):.1f} ps')
    print(f'Minimum period = {ps(period):.1f} ps, fmax = {1e3 / ps(period):.2f} GHz')


if __name__ == '__main__':
    main()
