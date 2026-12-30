"""Independent verification of certificates/certificates.json.

- Reconstructs each log-linear form from the stored prime-coefficient dictionary and checks the
  rational interval sign at M=24 terms.
- Also re-derives each form from the stated prior/map/model/n/k and checks exact equality.
"""
from fractions import Fraction
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from peerexact import LogLin, interval_loglin, diff_case_a, diff_case_b_iid, diff_case_b_emp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CERT = os.path.join(ROOT, 'certificates', 'certificates.json')
FN = {'a': diff_case_a, 'bpop': diff_case_b_iid, 'bemp': diff_case_b_emp}

def frac_from_str(s):
    return Fraction(s)

with open(CERT, encoding='utf-8') as f:
    data = json.load(f)

assert data['entries'], 'empty certificate list'
for ent in data['entries']:
    name = ent['name']
    terms = {int(p): Fraction(c[0], c[1]) for p, c in ent['exact_log_linear_terms'].items()}
    expr = LogLin(terms)
    lo, hi = interval_loglin(expr, 24)
    assert str(lo) == ent['rational_interval_M24'][0], f'{name}: lower bound mismatch'
    assert str(hi) == ent['rational_interval_M24'][1], f'{name}: upper bound mismatch'
    s = 0 if not expr.terms else (1 if lo > 0 else (-1 if hi < 0 else None))
    assert s is not None, f'{name}: interval does not certify sign'
    assert s == ent['sign'], f'{name}: sign mismatch'
    # re-derive from model
    P = [[frac_from_str(x) for x in row] for row in ent['prior']]
    A = len(P)
    sig = tuple(int(c) for c in ent['map'])
    expr2 = FN[ent['model']](P, tuple(range(A)), sig, ent['k'], ent['h'])
    assert expr2.to_dict() == ent['exact_log_linear_terms'], f'{name}: exact log-linear form mismatch'
print(f'OK: verified {len(data["entries"])} certificates (exact log-linear forms + rational interval signs).')