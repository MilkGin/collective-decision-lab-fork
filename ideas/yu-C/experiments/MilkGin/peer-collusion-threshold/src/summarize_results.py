"""Re-check headline claims against the generated CSV tables and print a compact summary."""
import csv, os, sys
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(name):
    with open(os.path.join(ROOT, 'tables', name), encoding='utf-8') as f:
        return list(csv.DictReader(f))

def sgn(x):
    return 1 if x > 0 else (-1 if x < 0 else 0)

b = load('binary_enumeration.csv')
t = load('ternary_enumeration.csv')

# 1. symmetric binary flip: E-a and E-b-pop threshold exactly 1/2
for r in b:
    if r['prior'].startswith('b_sym') and r['category'] == 'flip' and r['model'] in ('a', 'bpop'):
        n = int(r['n'])
        for k, ch in enumerate(r['sign_pattern'], 1):
            exp = '+' if k < n / 2 else ('-' if k > n / 2 else '0')
            assert ch == exp, (r, k, ch, exp)

# 2. binary flip under E-b-pop: threshold exactly 1/2 for all 9 priors (including asymmetric)
for r in b:
    if r['category'] == 'flip' and r['model'] == 'bpop':
        n = int(r['n'])
        for k, ch in enumerate(r['sign_pattern'], 1):
            exp = '+' if k < n / 2 else ('-' if k > n / 2 else '0')
            assert ch == exp, (r, k, ch, exp)

# 3. binary flip under E-b-emp for symmetric priors: sign = sign[(h-k)((h-k)^2-n)]
for r in b:
    if r['prior'].startswith('b_sym') and r['category'] == 'flip' and r['model'] == 'bemp':
        n = int(r['n'])
        for k, ch in enumerate(r['sign_pattern'], 1):
            h = n - k
            exp = sgn((h - k) * ((h - k) ** 2 - n))
            expch = '+' if exp > 0 else ('-' if exp < 0 else '0')
            assert ch == expch, (r, k, ch, expch)

# 4. ternary symmetric permutation bijections: E-a and E-b-pop threshold exactly 1/2
for r in t:
    if r['prior'].startswith('t_sym') and r['category'].startswith('perm') and r['model'] in ('a', 'bpop'):
        n = int(r['n'])
        for k, ch in enumerate(r['sign_pattern'], 1):
            exp = '+' if k < n / 2 else ('-' if k > n / 2 else '0')
            assert ch == exp, (r, k, ch, exp)

# 5. locate counterexample rows
def row(prior, n, mapstr, model):
    for r in b + t:
        if r['prior'] == prior and int(r['n']) == n and r['map'] == mapstr and r['model'] == model:
            return r
    raise KeyError((prior, n, mapstr, model))

checks = [
    ('b_sym_r4/5', 8, '00', 'bpop', '+++++--'),
    ('b_sym_r4/5', 8, '10', 'a', '+++0---'),
    ('b_sym_r4/5', 8, '10', 'bpop', '+++0---'),
    ('b_sym_r4/5', 8, '10', 'bemp', '++-0+--'),
    ('b_asym_pi1/20_r19/20', 8, '00', 'a', '++++---'),
]
for prior, n, mp, model, pat in checks:
    r = row(prior, n, mp, model)
    assert r['sign_pattern'] == pat, (prior, n, mp, model, r['sign_pattern'], pat)

print('All headline claim checks passed.')
print('binary rows:', len(b), 'ternary rows:', len(t))
from collections import Counter
for name, rows in [('binary', b), ('ternary', t)]:
    for model in ('a', 'bpop', 'bemp'):
        rr = [r for r in rows if r['model'] == model]
        mono = sum(int(r['monotone']) for r in rr)
        print(f'  {name} {model}: rows={len(rr)}, monotone={mono}, nonmonotone={len(rr)-mono}')
print('Key n=8 sign strings (k=1..7):')
for prior, n, mp, model, pat in checks:
    print(f'  {prior} n={n} map={mp} {model}: {pat}')