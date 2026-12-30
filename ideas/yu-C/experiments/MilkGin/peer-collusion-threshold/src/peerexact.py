"""Exact rational + logarithmic linear-form arithmetic for peer-prediction collusion threshold experiments.

All probabilities are Fractions. Scores are exact linear combinations of logarithms of primes.
Signs are certified by explicit rational interval bounds for log(p) (atanh series + power-of-two reduction).
"""
from fractions import Fraction
from functools import lru_cache
import sympy as sp

# ---------- Log-linear forms ----------
class LogLin:
    __slots__ = ('terms',)  # dict prime -> Fraction coefficient (log prime)
    def __init__(self, terms=None):
        self.terms = dict(terms or {})
    def add_log_ratio(self, coef, num, den=1):
        coef = Fraction(coef)
        if coef == 0:
            return
        if num <= 0 or den <= 0:
            raise ValueError('nonpositive log argument')
        for p, e in sp.factorint(num).items():
            c = coef * e
            v = self.terms.get(p, Fraction(0)) + c
            if v:
                self.terms[p] = v
            elif p in self.terms:
                del self.terms[p]
        for p, e in sp.factorint(den).items():
            c = -coef * e
            v = self.terms.get(p, Fraction(0)) + c
            if v:
                self.terms[p] = v
            elif p in self.terms:
                del self.terms[p]
    def add_ratio(self, coef, rat):
        rat = Fraction(rat)
        self.add_log_ratio(coef, rat.numerator, rat.denominator)
    def __add__(self, other):
        out = LogLin(self.terms)
        for p, c in other.terms.items():
            v = out.terms.get(p, Fraction(0)) + c
            if v:
                out.terms[p] = v
            elif p in out.terms:
                del out.terms[p]
        return out
    def __sub__(self, other):
        out = LogLin(self.terms)
        for p, c in other.terms.items():
            v = out.terms.get(p, Fraction(0)) - c
            if v:
                out.terms[p] = v
            elif p in out.terms:
                del out.terms[p]
        return out
    def scale(self, coef):
        coef = Fraction(coef)
        if coef == 0:
            return LogLin()
        return LogLin({p: c*coef for p, c in self.terms.items() if c*coef})
    def is_zero(self):
        return not self.terms
    def to_dict(self):
        return {str(p): [c.numerator, c.denominator] for p, c in sorted(self.terms.items())}
    def float(self, digits=30):
        import mpmath as mp
        mp.mp.dps = digits
        return sum(float(c) * mp.log(int(p)) for p, c in self.terms.items())
    def __repr__(self):
        if not self.terms:
            return '0'
        parts = []
        for p, c in sorted(self.terms.items()):
            parts.append(f'({c})*log({p})')
        return ' + '.join(parts)

# ---------- Certified log bounds ----------
def _log_basic_interval(m, M):
    """m Fraction in [1,2]; returns Fraction (lo,hi) enclosing log m using atanh series."""
    y = (m - 1) / (m + 1)
    # sum_{k=0}^{M-1} y^(2k+1)/(2k+1)
    y2 = y * y
    power = y
    s = Fraction(0)
    for k in range(M):
        s += power / (2*k + 1)
        power *= y2
    # next term y^(2M+1); remainder bounded by first omitted term/(1-y^2)
    rem_bound = abs(power) / ((2*M + 1) * (1 - y2))
    lo = 2 * (s - rem_bound)
    hi = 2 * (s + rem_bound)
    return lo, hi

@lru_cache(maxsize=None)
def _log_prime_interval(p, M):
    p = int(p)
    # reduce p = 2^e * m, m in [1,2)
    e = p.bit_length() - 1
    m = Fraction(p, 1 << e)
    # log p = e log 2 + log m ; log2 via basic at x=2 (y=1/3)
    l2lo, l2hi = _log_basic_interval(Fraction(2), M)
    if e:
        if e > 0:
            elo, ehi = e * l2lo, e * l2hi
        else:
            elo, ehi = e * l2hi, e * l2lo
    else:
        elo = ehi = Fraction(0)
    mlo, mhi = _log_basic_interval(m, M)
    return elo + mlo, ehi + mhi

def interval_loglin(expr, M=24):
    """Return exact rational (lo, hi) enclosing the logarithmic linear form using M atanh terms."""
    lo = Fraction(0); hi = Fraction(0)
    for p, c in expr.terms.items():
        plo, phi = _log_prime_interval(int(p), M)
        if c >= 0:
            lo += c * plo; hi += c * phi
        else:
            lo += c * phi; hi += c * plo
    return lo, hi

def sign_loglin(expr, M0=24):
    if expr.is_zero():
        return 0
    for M in (M0, 2*M0, 4*M0, 8*M0, 16*M0):
        lo, hi = interval_loglin(expr, M)
        if lo > 0:
            return 1
        if hi < 0:
            return -1
    # If interval still contains zero, it is (numerically) zero or extremely close.
    # Distinguish exact zero from a tiny nonzero by higher precision then report uncertain.
    val = expr.float(80)
    if abs(val) < mp.mpf('1e-60'):
        return 0
    raise RuntimeError(f'could not certify sign at M={16*M0}, val={val}')

# ---------- Probability model helpers ----------
def marg(Q):
    A = len(Q)
    return [sum(Q[a][b] for b in range(A)) for a in range(A)]

def score_expr(P, Q, sig_s, sig_t):
    """Expected log Q(r_t|r_s)/Q(r_t), actual (X_s,X_t)~P, reports r=sig(X)."""
    A = len(P)
    q = marg(Q)
    out = LogLin()
    for a in range(A):
        for b in range(A):
            pk = P[a][b]
            if pk == 0:
                continue
            ra, rb = sig_s[a], sig_t[b]
            num = Q[ra][rb]
            den = q[ra] * q[rb]
            if num <= 0 or den <= 0:
                raise ValueError(f'zero Q entry/marginal at ra,rb={ra},{rb}')
            out.add_ratio(pk, num / den)
    return out

def report_pair_empirical(P, sig_h, sig_c, k, h):
    """Exact finite-population ordered-pair report distribution Q (excluding self)."""
    A = len(P); denom = (k + h) * (k + h - 1)
    def push(sh, sc):
        M = [[Fraction(0)]*A for _ in range(A)]
        for a in range(A):
            for b in range(A):
                M[sh[a]][sc[b]] += P[a][b]
        return M
    HH = P
    HC = push(sig_h, sig_c)
    CH = push(sig_c, sig_h)
    CC = push(sig_c, sig_c)
    Q = [[Fraction(0)]*A for _ in range(A)]
    for a in range(A):
        for b in range(A):
            Q[a][b] = (h*(h-1)*HH[a][b] + h*k*(HC[a][b] + CH[a][b]) + k*(k-1)*CC[a][b]) / denom
    return Q

def report_pair_iid_weights(P, sig_h, sig_c, alpha):
    """Population mixture weights alpha^2 / (1-alpha)^2 / 2alpha(1-alpha)."""
    A = len(P)
    alpha = Fraction(alpha); beta = 1 - alpha
    def push(sh, sc):
        M = [[Fraction(0)]*A for _ in range(A)]
        for a in range(A):
            for b in range(A):
                M[sh[a]][sc[b]] += P[a][b]
        return M
    HH = P
    HC = push(sig_h, sig_c)
    CH = push(sig_c, sig_h)
    CC = push(sig_c, sig_c)
    Q = [[Fraction(0)]*A for _ in range(A)]
    for a in range(A):
        for b in range(A):
            Q[a][b] = beta*beta*HH[a][b] + alpha*beta*(HC[a][b]+CH[a][b]) + alpha*alpha*CC[a][b]
    return Q

def payoff_diff_expr(P, Q, sig_h, sig_c, k, h):
    """Return exact U_H - U_C (already divided by n-1)."""
    n = k + h
    out = LogLin()
    if h - 1 > 0:
        out = out + score_expr(P, Q, sig_h, sig_h).scale(Fraction(h-1, n-1))
    if k > 0:
        out = out + score_expr(P, Q, sig_h, sig_c).scale(Fraction(k, n-1))
    if h > 0:
        out = out - score_expr(P, Q, sig_c, sig_h).scale(Fraction(h, n-1))
    if k - 1 > 0:
        out = out - score_expr(P, Q, sig_c, sig_c).scale(Fraction(k-1, n-1))
    return out

def diff_case_a(P, sig_h, sig_c, k, h):
    return payoff_diff_expr(P, P, sig_h, sig_c, k, h)

def diff_case_b_iid(P, sig_h, sig_c, k, h):
    n = k + h
    Q = report_pair_iid_weights(P, sig_h, sig_c, Fraction(k, n))
    return payoff_diff_expr(P, Q, sig_h, sig_c, k, h)

def diff_case_b_emp(P, sig_h, sig_c, k, h):
    Q = report_pair_empirical(P, sig_h, sig_c, k, h)
    return payoff_diff_expr(P, Q, sig_h, sig_c, k, h)

# ---------- Priors ----------
def binary_latent_sym(r):
    """p=1/2 symmetric binary exchangeable latent model: X=Z w.p. r else 1-Z, Z uniform."""
    r = Fraction(r); s = 1 - r
    # P00=P11 = 1/2(r^2+s^2), P01=P10 = r*s/2? check: X=Z w prob r else flip
    # P(X=0|Z=0)=r, P(X=1|Z=0)=s; Z=0 half; similarly Z=1
    P00 = (r*r + s*s) / 2
    P01 = r*s  # because 1/2*(r*s+s*r)=r*s
    return [[P00, P01], [P01, P00]]

def binary_pair_sym(q):
    """Symmetric exchangeable binary pair matrix with agreement probability q=P00+P11."""
    q = Fraction(q)
    return [[q/2, (1-q)/2], [(1-q)/2, q/2]]

def binary_latent_asym(pi, r):
    """Z~Bern(pi); X=Z w.p. r else 1-Z. Pair matrix P[a][b] with a,b in {0,1}."""
    pi = Fraction(pi); r = Fraction(r); p1 = pi*r + (1-pi)*(1-r)
    p0 = 1 - p1
    # P11 = pi r^2 + (1-pi)(1-r)^2
    P11 = pi*r*r + (1-pi)*(1-r)*(1-r)
    P00 = pi*(1-r)*(1-r) + (1-pi)*r*r
    P01 = p0 - P00  # row0 sum p0
    # check alternate P01 = pi*r(1-r)+(1-pi)(1-r)r = r(1-r)
    P01 = pi*r*(1-r) + (1-pi)*(1-r)*r
    return [[P00, P01], [P01, P11]]

def ternary_latent_sym(r):
    """Z uniform over 3; X=Z w.p. r else each other label w.p. (1-r)/2."""
    r = Fraction(r); s = (1-r)/2
    diag = (r*r + 2*s*s) / 3
    off = (r*s + s*r + s*s) / 3  # computed explicitly: sum_z 1/3 P(a|z)P(b|z)
    # Actually off for a!=b: z=a gives r*s; z=b gives s*r; third z gives s*s
    off = (2*r*s + s*s) / 3
    P = [[off]*3 for _ in range(3)]
    for i in range(3):
        P[i][i] = diag
    return P

def ternary_latent_asym(pi, r):
    """Z~pi (3 labels); X=Z w.p. r else uniform among other two."""
    pi = list(map(Fraction, pi)); r = Fraction(r); s = (1-r)/2
    P = [[Fraction(0)]*3 for _ in range(3)]
    for z in range(3):
        for a in range(3):
            pa = r if a == z else s
            for b in range(3):
                pb = r if b == z else s
                P[a][b] += pi[z]*pa*pb
    return P