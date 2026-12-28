"""Exact rational arithmetic for numerical inequalities in Sections 2 and 3.
This does not check the input theorem or replace the analytic argument.
"""
from fractions import Fraction as F


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    # Conservative rational enclosure for pi.
    low, high = F(314159, 100000), F(314160, 100000)
    c = (F(6, 5) + high**2 / 4) / 12
    assert c < F(306, 1000) and c / (1 - c / 4) < F(1, 3)
    assert 7 * high**2 / (576 * 16) < F(75, 10000)
    assert F(1, 3 * 6**2 * 16) < F(75, 10000)
    for s, threshold in enumerate([F(99, 1000), F(28, 1000), F(129, 10000)], 1):
        total = F(0)
        for j in range(s):
            span = F(s, 2 * (s + j) * (s + j + 1))
            total += (low * span)**2 / 6 - (high * span)**4 / 120
        assert total / s > threshold
        assert threshold - F(1, 3 * 6**2 * s**2) > F(1, 100)
        print(f"s={s}, lower bound on limiting deficit {float(total/s):.9f}")
    # The deliberately loose M >= 24 bound suffices for the four subcells.
    ring2 = (high**2 / 384 * (F(1, 9) + F(2, 16) + F(1, 25))
             + F(3, 6 * 24**2 - 2))
    assert ring2 < F(8, 1000)
    n, r = 24, 20
    deficit = (high**2 * (r**3 + 1) / (48 * r**2 * (r+1)**2)
               + F(r-1, 6 * (4*n)**2 - 2))
    excess = F(r+1, 6*n**2 - 2) + high**2 / (48 * 16 * (r-1))
    assert deficit < F(97, 10000) and excess < F(68, 10000)
    assert 12 * 8 * sum(range(1, r)) + 6 * 8 * r == 19200
    print(f"ring 2 bound {float(ring2):.9f}, ring 20 bounds "
          f"{float(deficit):.9f}, {float(excess):.9f}")


if __name__ == "__main__":
    main()
