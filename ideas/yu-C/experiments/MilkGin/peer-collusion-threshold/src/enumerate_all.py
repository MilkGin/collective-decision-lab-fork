"""Exact enumeration for direction C (peer prediction collusion thresholds).

Outputs:
  tables/binary_enumeration.csv
  tables/ternary_enumeration.csv
  tables/summary.json
No floating point is used for any sign decision; floats are stored only as auxiliary approximations.
"""
from fractions import Fraction
from itertools import product
from collections import defaultdict, Counter
import csv, json, os, sys, time

sys.path.insert(0, os.path.dirname(__file__))
from peerexact import (
    LogLin, sign_loglin, score_expr, marg,
    diff_case_a, diff_case_b_iid, diff_case_b_emp,
    binary_latent_sym, binary_latent_asym, ternary_latent_sym, ternary_latent_asym,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tables')
os.makedirs(OUT, exist_ok=True)


def binary_cat(sig):
    if sig == (0, 1):
        return 'identity'
    if sig == (1, 0):
        return 'flip'
    if sig in [(0, 0), (1, 1)]:
        return 'constant'
    return 'other'

def ternary_cat(sig):
    """Conjugacy/functional-graph category under S3."""
    if sig == (0, 1, 2):
        return 'identity'
    img = set(sig)
    if len(img) == 1:
        return 'constant'
    if len(img) == 3:
        seen = set(); cyc = []
        for i in range(3):
            if i not in seen:
                j = i; l = 0
                while j not in seen:
                    seen.add(j); j = sig[j]; l += 1
                cyc.append(l)
        cyc.sort()
        if cyc == [1, 2]:
            return 'perm_transposition'
        if cyc == [3]:
            return 'perm_3cycle'
        return 'perm_' + '+'.join(map(str, cyc))
    if len(img) == 2:
        # functional graph on 3 nodes with image size 2:
        fixed = [i for i in range(3) if sig[i] == i]
        if len(fixed) == 2:
            return 'rank2_two_fixed_tail'
        if len(fixed) == 1:
            return 'rank2_chain3'
        if len(fixed) == 0:
            # must be 2-cycle + tail
            return 'rank2_2cycle_tail'
        return 'rank2_other'
    return 'other'


def signs_for(P, n, sig, model):
    idm = tuple(range(len(P)))
    fn = {'a': diff_case_a, 'bpop': diff_case_b_iid, 'bemp': diff_case_b_emp}[model]
    signs = []; vals = []
    for k in range(1, n):
        e = fn(P, idm, sig, k, n - k)
        s = sign_loglin(e)
        signs.append(s)
        vals.append(float(e.float(18)))
    return signs, vals


def e_a_extra(P, sig):
    """Exact signs of A=I-J, B=K-J, A+B, B-A=K-I; returns side vs 1/2."""
    idm = tuple(range(len(P)))
    I = score_expr(P, P, idm, idm)
    J = score_expr(P, P, idm, sig)
    K = score_expr(P, P, sig, sig)
    A = I - J
    B = K - J
    sA = sign_loglin(A); sB = sign_loglin(B); sAB = sign_loglin(A + B); sBmA = sign_loglin(B - A)
    if sA == 0:
        return {'A_sign': 0, 'B_sign': sB, 'AB_sign': sAB, 'BminusA_sign': sBmA, 'side': 'degenerate_A0',
                'A': A.to_dict(), 'B': B.to_dict()}
    if sB <= 0:
        side = 'no_reversal_B_le_0'
    elif sBmA > 0:
        side = '<1/2'
    elif sBmA == 0:
        side = '=1/2'
    else:
        side = '>1/2'
    return {'A_sign': sA, 'B_sign': sB, 'AB_sign': sAB, 'BminusA_sign': sBmA, 'side': side,
            'A_float': float(A.float(20)), 'B_float': float(B.float(20))}


def monotone_pattern(signs):
    """Sign pattern after ignoring zero: nonincreasing (+ then 0 then -)."""
    s = ''.join('+' if x > 0 else ('-' if x < 0 else '0') for x in signs)
    # strip zeros and check no - before +
    nz = [c for c in s if c != '0']
    return all(not (nz[i] == '-' and nz[j] == '+') for i in range(len(nz)) for j in range(i+1, len(nz))), s


def run_family(priors, A, filename):
    idm = tuple(range(A))
    all_maps = [s for s in product(range(A), repeat=A) if s != idm]
    cat_fn = binary_cat if A == 2 else ternary_cat
    rows = []
    summary = {'priors': {}, 'patterns': {}}
    for pname, P in priors.items():
        summary['priors'][pname] = [[str(x) for x in row] for row in P]
        margs = [str(sum(row)) for row in P]
        for n in range(2, 9):
            for sig in all_maps:
                cat = cat_fn(sig)
                extra_a = e_a_extra(P, sig)
                for model in ['a', 'bpop', 'bemp']:
                    signs, vals = signs_for(P, n, sig, model)
                    mono, pat = monotone_pattern(signs)
                    first_neg = next((k for k, s in enumerate(signs, 1) if s < 0), None)
                    first_pos_after_neg = None
                    seen_neg = False
                    for k, s in enumerate(signs, 1):
                        if s < 0:
                            seen_neg = True
                        elif seen_neg and s > 0:
                            first_pos_after_neg = k; break
                    rows.append({
                        'prior': pname, 'alphabet': A, 'n': n,
                        'map': ''.join(map(str, sig)), 'category': cat, 'model': model,
                        'sign_pattern': pat, 'n_pos': signs.count(1), 'n_zero': signs.count(0),
                        'n_neg': signs.count(-1), 'first_neg_k': first_neg if first_neg is not None else '',
                        'first_pos_after_neg_k': first_pos_after_neg if first_pos_after_neg is not None else '',
                        'monotone': int(mono),
                        'side_vs_half_a': ('trivial_n2_tie' if (model == 'a' and n == 2) else (extra_a['side'] if model == 'a' else '')),
                        'vals': ';'.join(f'{v:.8f}' for v in vals),
                    })
                    summary['patterns'].setdefault(f'{pname}|n={n}|{cat}|{model}', set()).add(pat)
    # write CSV
    path = os.path.join(OUT, filename)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    # convert sets
    summary['patterns'] = {k: sorted(v) for k, v in summary['patterns'].items()}
    return rows, summary


if __name__ == '__main__':
    t0 = time.time()
    binary_priors = {
        'b_sym_r3/5': binary_latent_sym(Fraction(3, 5)),      # pair agreement 13/25 = .52
        'b_sym_r2/3': binary_latent_sym(Fraction(2, 3)),      # 5/9
        'b_sym_r3/4': binary_latent_sym(Fraction(3, 4)),      # 5/8
        'b_sym_r4/5': binary_latent_sym(Fraction(4, 5)),      # 17/25
        'b_sym_r9/10': binary_latent_sym(Fraction(9, 10)),    # 41/50
        'b_asym_pi1/20_r19/20': binary_latent_asym(Fraction(1, 20), Fraction(19, 20)),
        'b_asym_pi3/4_r4/5': binary_latent_asym(Fraction(3, 4), Fraction(4, 5)),
        'b_asym_pi2/3_r3/4': binary_latent_asym(Fraction(2, 3), Fraction(3, 4)),
        'b_asym_pi1/3_r3/4': binary_latent_asym(Fraction(1, 3), Fraction(3, 4)),
    }
    ternary_priors = {
        't_sym_r2/3': ternary_latent_sym(Fraction(2, 3)),
        't_sym_r3/4': ternary_latent_sym(Fraction(3, 4)),
        't_sym_r4/5': ternary_latent_sym(Fraction(4, 5)),
        't_asym_1/2_1/3_1/6_r3/4': ternary_latent_asym((Fraction(1,2), Fraction(1,3), Fraction(1,6)), Fraction(3,4)),
    }
    brows, bsum = run_family(binary_priors, 2, 'binary_enumeration.csv')
    trows, tsum = run_family(ternary_priors, 3, 'ternary_enumeration.csv')
    # aggregate stats
    def stats(rows):
        out = {}
        for model in ['a', 'bpop', 'bemp']:
            rr = [r for r in rows if r['model'] == model]
            out[model] = {
                'rows': len(rr),
                'monotone_rows': sum(r['monotone'] for r in rr),
                'nonmonotone_rows': len(rr) - sum(r['monotone'] for r in rr),
                'with_neg': sum(1 for r in rr if r['n_neg'] > 0),
                'with_pos_after_neg': sum(1 for r in rr if r['first_pos_after_neg_k'] != ''),
            }
        return out
    summary = {
        'binary': {'rows': len(brows), 'prior_marginals': bsum['priors'], 'pattern_groups': bsum['patterns'], 'stats': stats(brows)},
        'ternary': {'rows': len(trows), 'prior_marginals': tsum['priors'], 'pattern_groups': tsum['patterns'], 'stats': stats(trows)},
        'runtime_sec': round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2, sort_keys=True)
    print('wrote', len(brows), len(trows), 'rows in', time.time() - t0, 'sec')
    print('binary stats', summary['binary']['stats'])
    print('ternary stats', summary['ternary']['stats'])
    # quick theorem checks: binary symmetric flip a/bpop
    print('\nBinary symmetric flip patterns (a,bpop,bemp):')
    for pname in binary_priors:
        if pname.startswith('b_sym'):
            for n in [5, 8]:
                sel = [r for r in brows if r['prior'] == pname and r['n'] == n and r['category'] == 'flip']
                print(pname, n, {r['model']: r['sign_pattern'] for r in sel})
    print('\nTernary symmetric categories for n=8 (r3/4):')
    for cat in ['perm_transposition','perm_3cycle','rank2_chain3','rank2_two_fixed_tail','rank2_2cycle_tail','constant']:
        # collect distinct patterns across all maps of category
        dd = defaultdict(set)
        for r in trows:
            if r['prior'] == 't_sym_r3/4' and r['n'] == 8 and r['category'] == cat:
                dd[r['model']].add(r['sign_pattern'])
        print(cat, {k: sorted(v) for k, v in dd.items()})