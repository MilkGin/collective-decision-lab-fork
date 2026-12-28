"""Exact finite checks of the two-world construction and the screening formula."""
from fractions import Fraction as F
from itertools import product
from math import comb


def experiments(d, gap):
    """Raw votes with joint masses for each possible label in the two worlds."""
    for a, b in product((0, 1), repeat=2):
        if a == b:
            labels = [((1 - d) / 2,) * 2]  # truth equals the common vote
        else:
            labels = [((d + gap) / 4, (d - gap) / 4),  # truth equals vote a
                      ((d - gap) / 4, (d + gap) / 4)]  # truth equals vote b
        yield a != b, labels


def bayes(L, m, d, gap):
    """Enumerate vote streams and observed labels, masking unaudited outcomes."""
    rows = list(experiments(d, gap))

    def visit(left, budget, first, second):
        if not left:
            return min(first, second)  # wrong-world mass with equal priors
        risk = F(0)
        for disagree, labels in rows:
            reveal = disagree and budget > 0
            obs = labels if reveal else [tuple(map(sum, zip(*labels)))]
            for a, b in obs:
                if first * a and second * b:
                    risk += visit(left - 1, budget - reveal, first * a, second * b)
        return risk

    return gap * visit(L, m, F(1, 2), F(1, 2))


def binomial(n, k, p):
    return comb(n, k) * p**k * (1 - p)**(n - k)


def formula(L, m, d, gap):
    if not d:
        return F(0)
    p = (1 + gap / d) / 2

    def error(j):
        return sum(binomial(j, i, p) * (F(1, 2) if 2*i == j else 1)
                   for i in range(j//2 + 1))

    return gap * sum(binomial(L, k, d) * error(min(k, m)) for k in range(L + 1))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    checked, maxima = 0, {}
    # All feasible tenths at floor 1/2, including the floor 3/5 subregion.
    for L in range(5):
        for g in range(6):
            gap = F(g, 10)
            previous = [F(0)] * (L + 1)
            for h in range(g, 11 - g):
                d = F(h, 10)
                for m in range(L + 1):
                    value = bayes(L, m, d, gap)
                    assert value == formula(L, m, d, gap)
                    assert value >= previous[m]  # fixed gap, increasing d
                    previous[m] = value
                    if m == 0:
                        assert value == gap / 2
                    if m in (1, 2):
                        multiplier = sum((1 - d)**i for i in range(L))
                        assert value == gap / 2 * (1 - gap * multiplier)
                    if m and m % 2 == 0:
                        assert value == previous[m-1]
                    if d + gap <= F(4, 5):
                        key = (L, m)
                        maxima[key] = max(value, maxima.get(key, F(0)))
                    checked += 1
    assert maxima[0, 0] == F(1, 5)
    assert maxima[1, 1] == F(3, 25)
    assert maxima[2, 1] == maxima[2, 2] == F(33, 400)
    # V(2,2) at the unique continuous optimum is above the tenths-grid value.
    lo, hi = F(3023769168, 10**10), F(3023769169, 10**10)
    slope = lambda x: 1 - F(12, 5)*x - 3*x*x
    assert slope(lo) > 0 > slope(hi)
    lower = lo / 2 * (1 - F(6, 5)*hi - hi*hi)
    upper = hi / 2 * (1 - F(6, 5)*lo - lo*lo)
    assert F(82505945, 10**9) < lower < upper < F(82505946, 10**9)
    print(f'PASS {checked} cases, L = 0..4, all m, feasible tenths')
    print('At floor 3/5, V(0,0) = 1/5, V(1,1) = 3/25')
    print('V(2,2) = V(2,1) in (0.082505945, 0.082505946), grid maximum = 33/400')


if __name__ == '__main__':
    main()
