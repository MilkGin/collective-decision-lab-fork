"""Generate exact logarithmic linear-form certificates for key claims and counterexamples."""
from fractions import Fraction
from itertools import product
import json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
from peerexact import (
    LogLin, interval_loglin, sign_loglin,
    diff_case_a, diff_case_b_iid, diff_case_b_emp,
    binary_latent_sym, binary_latent_asym, binary_pair_sym, ternary_latent_sym,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'certificates')
os.makedirs(OUT, exist_ok=True)

P_SYM45 = binary_latent_sym(Fraction(4, 5))
P_SKEW = binary_latent_asym(Fraction(1, 20), Fraction(19, 20))
P_TERN34 = ternary_latent_sym(Fraction(3, 4))

CASES = [
    # name, prior, n, k, map, model, expected sign, note
    ('binary_flip_a_n8_k3_honest', P_SYM45, 8, 3, (1,0), 'a', 1,
     'E-a symmetric binary flip, k=3<n/2: honest strictly wins'),
    ('binary_flip_a_n8_k4_tie', P_SYM45, 8, 4, (1,0), 'a', 0,
     'E-a symmetric binary flip, k=n/2: exact tie (empty log-linear form)'),
    ('binary_flip_a_n8_k5_coalition', P_SYM45, 8, 5, (1,0), 'a', -1,
     'E-a symmetric binary flip, k>n/2: coalition strictly wins'),
    ('binary_flip_bpop_n8_k3_honest', P_SYM45, 8, 3, (1,0), 'bpop', 1,
     'E-b-pop symmetric binary flip, k=3<n/2: honest strictly wins'),
    ('binary_flip_bpop_n8_k4_tie', P_SYM45, 8, 4, (1,0), 'bpop', 0,
     'E-b-pop symmetric binary flip, k=n/2: exact tie'),
    ('binary_flip_bpop_n8_k5_coalition', P_SYM45, 8, 5, (1,0), 'bpop', -1,
     'E-b-pop symmetric binary flip, k>n/2: coalition strictly wins'),
    ('binary_flip_bemp_n8_k3_coalition', P_SYM45, 8, 3, (1,0), 'bemp', -1,
     'E-b-emp symmetric binary flip, alpha=3/8<1/2: coalition wins (finite-population nonmonotonicity)'),
    ('binary_flip_bemp_n8_k4_tie', P_SYM45, 8, 4, (1,0), 'bemp', 0,
     'E-b-emp symmetric binary flip, k=n/2: tie'),
    ('binary_flip_bemp_n8_k5_honest', P_SYM45, 8, 5, (1,0), 'bemp', 1,
     'E-b-emp symmetric binary flip, alpha=5/8>1/2: honest wins again'),
    ('binary_flip_bemp_n8_k6_coalition', P_SYM45, 8, 6, (1,0), 'bemp', -1,
     'E-b-emp symmetric binary flip, alpha=3/4: coalition wins again'),
    ('binary_const_a_n8_k2_honest', P_SYM45, 8, 2, (0,0), 'a', 1,
     'E-a symmetric binary const0, k=2: honest wins'),
    ('binary_const_a_n8_k3_coalition', P_SYM45, 8, 3, (0,0), 'a', -1,
     'E-a symmetric binary const0, alpha=3/8: coalition wins (threshold < 1/2)'),
    ('binary_const_bpop_n8_k4_honest', P_SYM45, 8, 4, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0 at alpha=1/2: honest strictly wins; falsifies universal alpha*=1/2'),
    ('binary_const_bpop_n8_k5_honest', P_SYM45, 8, 5, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0 at alpha=5/8: honest still wins'),
    ('binary_const_bpop_n8_k6_coalition', P_SYM45, 8, 6, (0,0), 'bpop', -1,
     'E-b-pop symmetric binary const0 at alpha=3/4: coalition wins; threshold in (5/8,3/4)'),
    ('binary_const_skew_a_n8_k4_honest', P_SKEW, 8, 4, (0,0), 'a', 1,
     'E-a skew prior pi=1/20,r=19/20 const0 at alpha=1/2: honest strictly wins'),
    ('binary_const_skew_a_n8_k5_coalition', P_SKEW, 8, 5, (0,0), 'a', -1,
     'E-a skew prior const0 at alpha=5/8: coalition wins; proves E-a threshold can exceed 1/2'),
    ('ternary_const_a_n8_k2_honest', P_TERN34, 8, 2, (0,0,0), 'a', 1,
     'E-a ternary symmetric const0, k=2: honest wins'),
    ('ternary_const_a_n8_k3_coalition', P_TERN34, 8, 3, (0,0,0), 'a', -1,
     'E-a ternary symmetric const0, alpha=3/8: coalition wins'),
    ('ternary_const_bpop_n8_k6_honest', P_TERN34, 8, 6, (0,0,0), 'bpop', 1,
     'E-b-pop ternary symmetric const0 at alpha=3/4: honest wins'),
    ('ternary_const_bpop_n8_k7_coalition', P_TERN34, 8, 7, (0,0,0), 'bpop', -1,
     'E-b-pop ternary symmetric const0 at alpha=7/8: coalition wins'),
    ('ternary_perm3cycle_bpop_n8_k4_tie', P_TERN34, 8, 4, (1,2,0), 'bpop', 0,
     'E-b-pop ternary 3-cycle bijection, k=n/2: exact tie'),
    ('ternary_perm3cycle_a_n8_k4_tie', P_TERN34, 8, 4, (1,2,0), 'a', 0,
     'E-a ternary 3-cycle bijection on a label-symmetric prior, k=n/2: exact tie'),
    # Round-2 family theorem: for every symmetric binary pair agreement q>1/2 and even n>=4,
    # the constant map at alpha=1/2 is strictly honest-winning under E-b-pop.
    ('binary_const_bpop_n8_k4_q13/25_honest', binary_pair_sym(Fraction(13,25)), 8, 4, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, weak agreement q=13/25, n=8, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n8_k4_q5/9_honest', binary_pair_sym(Fraction(5,9)), 8, 4, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=5/9, n=8, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n8_k4_q5/8_honest', binary_pair_sym(Fraction(5,8)), 8, 4, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=5/8, n=8, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n8_k4_q41/50_honest', binary_pair_sym(Fraction(41,50)), 8, 4, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=41/50, n=8, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n4_k2_q13/25_honest', binary_pair_sym(Fraction(13,25)), 4, 2, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=13/25, n=4, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n4_k2_q41/50_honest', binary_pair_sym(Fraction(41,50)), 4, 2, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=41/50, n=4, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n12_k6_q13/25_honest', binary_pair_sym(Fraction(13,25)), 12, 6, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=13/25, n=12, alpha=1/2: honest strictly wins'),
    ('binary_const_bpop_n12_k6_q41/50_honest', binary_pair_sym(Fraction(41,50)), 12, 6, (0,0), 'bpop', 1,
     'E-b-pop symmetric binary const0, q=41/50, n=12, alpha=1/2: honest strictly wins'),
]

FN = {'a': diff_case_a, 'bpop': diff_case_b_iid, 'bemp': diff_case_b_emp}

def frac_json(x):
    x = Fraction(x)
    return [x.numerator, x.denominator]

entries = []
for name, P, n, k, mp, model, expected, note in CASES:
    h = n - k
    e = FN[model](P, tuple(range(len(P))), mp, k, h)
    s = sign_loglin(e)
    if s != expected:
        raise AssertionError(f'{name}: got sign {s}, expected {expected}')
    lo, hi = interval_loglin(e, 24)
    entry = {
        'name': name,
        'note': note,
        'model': model,
        'n': n, 'k': k, 'h': h,
        'map': ''.join(map(str, mp)),
        'prior': [[str(x) for x in row] for row in P],
        'sign': s,
        'exact_log_linear_terms': e.to_dict(),
        'rational_interval_M24': [str(lo), str(hi)],
        'interval_width_float': float(hi - lo),
        'value_float_18digits': float(e.float(18)) if not e.is_zero() else 0.0,
    }
    entries.append(entry)

cert = {
    'description': 'Exact rational/log-linear certificates. Sign is certified by rational interval arithmetic for log primes; no floating point is used to decide any sign.',
    'entries': entries,
}
path = os.path.join(OUT, 'certificates.json')
with open(path, 'w', encoding='utf-8') as f:
    json.dump(cert, f, ensure_ascii=False, indent=2)
print('wrote', len(entries), 'certificates to', path)
for ent in entries:
    print(ent['name'], 'sign', ent['sign'], 'width', ent['interval_width_float'], 'terms', len(ent['exact_log_linear_terms']))