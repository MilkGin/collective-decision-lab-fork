"""Symbolic/exact checks for the Round-2 theorem package.

No floating-point sign decision is used: every numerical check uses LogLin equality
or sign_loglin (rational interval bounds for logarithms). SymPy is used only for
symbolic identities in the analytic proofs.
"""
from fractions import Fraction
import os, sys
import sympy as sp

sys.path.insert(0, os.path.dirname(__file__))
from peerexact import (
    LogLin, sign_loglin, score_expr,
    diff_case_a, diff_case_b_iid, diff_case_b_emp,
    binary_latent_sym, binary_latent_asym, binary_pair_sym,
    ternary_latent_sym, ternary_latent_asym,
)

def assert_zero(expr, msg):
    if not expr.is_zero():
        raise AssertionError(f'{msg}: residual {expr}')

def loglin_from_rat_rat(coef, num, den=1):
    e = LogLin()
    e.add_ratio(coef, Fraction(num, den))
    return e

def F_loglin(q):
    """Round-2 F(q) = q log(2q) - (2-q) log(2(4+q)/9) + 2(1-q) log(2(2-q)/3)."""
    q = Fraction(q)
    e = LogLin()
    e.add_ratio(q, 2*q)
    e.add_ratio(-(2-q), 2*(4+q)/9)
    e.add_ratio(2*(1-q), 2*(2-q)/3)
    return e

# ---------- 1. E-a general I,J,K identity ----------
priors = [
    binary_latent_sym(Fraction(4, 5)),
    binary_latent_asym(Fraction(1, 20), Fraction(19, 20)),
    binary_latent_asym(Fraction(3, 4), Fraction(4, 5)),
    ternary_latent_sym(Fraction(3, 4)),
    ternary_latent_asym((Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)), Fraction(3, 4)),
]
maps = {
    2: [(1, 0), (0, 0), (1, 1)],
    3: [(1, 0, 2), (0, 1, 2), (2, 1, 0), (1, 2, 0), (0, 0, 0), (0, 1, 1)],
}
for P in priors:
    A = len(P)
    idm = tuple(range(A))
    I = score_expr(P, P, idm, idm)
    for sig in maps[A]:
        J = score_expr(P, P, idm, sig)
        K = score_expr(P, P, sig, sig)
        Adiff = I - J
        Bdiff = K - J
        for n in range(3, 9):
            for k in range(1, n):
                h = n - k
                direct = diff_case_a(P, idm, sig, k, h)
                formula = (Adiff.scale(h - 1) - Bdiff.scale(k - 1)).scale(Fraction(1, n - 1))
                assert_zero(direct - formula, f'E-a identity A={A} sig={sig} n={n} k={k}')

# ---------- 2. E-a symmetric binary flip closed form ----------
for q in [Fraction(13, 25), Fraction(5, 9), Fraction(5, 8), Fraction(17, 25), Fraction(41, 50)]:
    P = binary_pair_sym(q)
    A = loglin_from_rat_rat(2*q - 1, q, 1-q)
    for n in range(3, 10):
        for k in range(1, n):
            h = n - k
            direct = diff_case_a(P, (0, 1), (1, 0), k, h)
            formula = A.scale(Fraction(h-k, n-1))
            assert_zero(direct - formula, f'E-a symmetric flip q={q} n={n} k={k}')

# ---------- 3. E-b-pop symmetric binary flip: threshold exactly 1/2 ----------
for q in [Fraction(13, 25), Fraction(5, 9), Fraction(5, 8), Fraction(17, 25), Fraction(41, 50)]:
    P = binary_pair_sym(q)
    for n in range(2, 11):
        for k in range(1, n):
            e = diff_case_b_iid(P, (0, 1), (1, 0), k, n-k)
            s = sign_loglin(e)
            expected = 1 if 2*k < n else (-1 if 2*k > n else 0)
            assert s == expected, f'E-b-pop flip q={q} n={n} k={k}: sign {s} != {expected}'

# ---------- 4. Round-2 theorem: E-b-pop symmetric binary const at alpha=1/2 ----------
# Exact identity D_{2m,m} = (2m-2)/(4(2m-1)) F(q).
for q in [Fraction(13, 25), Fraction(5, 9), Fraction(5, 8), Fraction(17, 25), Fraction(41, 50)]:
    P = binary_pair_sym(q)
    Fq = F_loglin(q)
    for n in [4, 6, 8, 10, 12]:
        k = n // 2
        direct = diff_case_b_iid(P, (0, 1), (0, 0), k, k)
        formula = Fq.scale(Fraction(n-2, 4*(n-1)))
        assert_zero(direct - formula, f'E-b-pop const half formula q={q} n={n}')
        assert sign_loglin(direct) == 1, f'E-b-pop const half positivity q={q} n={n}'

# Symbolic convexity proof of F(q) on [1/2,1].
x = sp.symbols('x', positive=True)
Fs = x*sp.log(2*x) - (2-x)*sp.log(2*(4+x)/9) + 2*(1-x)*sp.log(2*(2-x)/3)
assert sp.simplify(Fs.subs(x, sp.Rational(1, 2))) == 0
assert sp.simplify(sp.diff(Fs, x).subs(x, sp.Rational(1, 2))) == 0
F2 = sp.factor(sp.simplify(sp.diff(Fs, x, 2)))
expected_F2 = 8*(-4*x**2 + 13*x + 8)/(x*(x-2)**2*(x+4)**2)
assert sp.simplify(F2 - expected_F2) == 0, (F2, expected_F2)
# For 0 < x < 1: numerator = -4x^2+13x+8 > 0 (minimum on [0,1] at x=0 is 8) and denominator >0.

# ---------- 5. E-b-emp symmetric flip exact log-odds identity ----------
# D = 2c(h-k)/(n-1) * log(Q00 Q11 / Q01^2), c=(2q-1)/4.
for q in [Fraction(13, 25), Fraction(5, 9), Fraction(5, 8), Fraction(17, 25), Fraction(41, 50)]:
    P = binary_pair_sym(q)
    c = (2*q - 1) / 4
    for n in range(3, 11):
        for k in range(1, n):
            h = n - k
            # build empirical Q and its odds ratio as LogLin
            from peerexact import report_pair_empirical
            Q = report_pair_empirical(P, (0, 1), (1, 0), k, h)
            odds = LogLin()
            odds.add_ratio(Fraction(1), Q[0][0] * Q[1][1])
            odds.add_ratio(Fraction(-1), Q[0][1] * Q[1][0])
            direct = diff_case_b_emp(P, (0, 1), (1, 0), k, h)
            formula = odds.scale(Fraction(2*c*(h-k), n-1))
            assert_zero(direct - formula, f'E-b-emp flip odds identity q={q} n={n} k={k}')
            expected = 0
            d = h - k
            val = d * (d*d - n)
            expected = 1 if val > 0 else (-1 if val < 0 else 0)
            assert sign_loglin(direct) == expected, f'E-b-emp flip sign q={q} n={n} k={k}'

# Symbolic proof that sign(log odds) = sign((h-k)((h-k)^2-n)) when q>1/2.
qs, ds, ns = sp.symbols('q d n', positive=True)
# With h=(n+d)/2, k=(n-d)/2, odds = (Nplus/Nminus)^2 where
plus = (2*qs - 1)*(ds**2 - ns) + ns*(ns - 1)
minus = (2*qs - 1)*(ds**2 - ns) - ns*(ns - 1)
# verify against rational-function construction for dummy h,k
hs = (ns+ds)/2; ks = (ns-ds)/2
Pm = sp.Matrix([[qs/2, (1-qs)/2], [(1-qs)/2, qs/2]])
HCm = sp.Matrix([[Pm[0,1], Pm[0,0]], [Pm[1,1], Pm[1,0]]])
CHm = sp.Matrix([[Pm[0,1], Pm[1,1]], [Pm[0,0], Pm[1,0]]])
Qm = sp.simplify((hs*(hs-1)*Pm + ks*(ks-1)*Pm + hs*ks*(HCm+CHm))/(ns*(ns-1)))
odds_sym = sp.factor(sp.simplify(Qm[0,0]*Qm[1,1]/Qm[0,1]**2))
assert sp.simplify(odds_sym - (plus/minus)**2) == 0
# plus-minus difference is 2n(n-1)>0; plus+minus = 2(2q-1)(d^2-n);
# hence sign(odds-1) = sign((2q-1)(d^2-n)) and sign(log odds)=sign((h-k)((h-k)^2-n)) for q>1/2.

print('OK: all Round-2 symbolic/exact theorem checks passed.')