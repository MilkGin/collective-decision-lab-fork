"""Offline audit-budget replay. Only task-level and pair-pool summaries are written."""
import argparse
import csv
import hashlib
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import binom, hypergeom


BUDGETS = (1, 3, 5, 10, 20, 40, 80, 100)
HERE = Path(__file__).resolve().parent


def read_inputs(folder):
    """Trust the repository manifest, even when the source is a separate checkout."""
    manifest = HERE.parents[4] / 'docs' / 'inputs.sha256'
    checksums = {}
    for line in manifest.read_text(encoding='utf8').splitlines():
        checksum, name = line.split(maxsplit=1)
        checksums[name] = checksum

    def read(name):
        path = folder / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != checksums['study/extra06/' + name]:
            raise ValueError(f'Input checksum mismatch for {name}')
        with path.open(encoding='utf8', newline='') as stream:
            return list(csv.DictReader(stream))

    rows = read('WG.csv')
    keys = [key for key in rows[0] if key.startswith('M')]

    def correct(data):
        return np.array([[int(r[key] == r['gold']) for key in keys] for r in data])

    if any(r[k] not in ('A', 'B') for r in rows for k in keys + ['gold']):
        raise ValueError('Expected a binary target task')
    ids = {r['id']: r['cluster_hash'] for r in read('items.csv') if r['task'] == 'WG'}
    groups, group = np.unique([ids[r['id']] for r in rows], return_inverse=True)
    wg = correct(rows)
    if (wg.shape, len(groups)) != ((1267, 20), 821):
        raise ValueError('Unexpected target dimensions')
    arc = correct(read('ARC_norm.csv')).mean(axis=0)
    hs = correct(read('HS_norm.csv')).mean(axis=0)
    return wg, group, {'equal_task': (arc + hs) / 2, 'ARC': arc, 'HS': hs}


def audit_probabilities(n, d, w, budgets):
    """Yield probabilities of selecting the challenger, for arrays of audit pools.

    n = items, d = disagreements, w = challenger wins among these disagreements.
    Conditional on k audited conflicts, both designs have Hypergeom(d,w,k) wins.
    """
    if np.any(d < max(budgets)):
        raise ValueError('Not enough distinct disagreements to spend the full budget')
    counts = np.arange(max(budgets) + 1)[:, None]
    strict = hypergeom.sf(counts // 2, d, w, counts)
    tied = hypergeom.pmf(counts // 2, d, w, counts) * (counts % 2 == 0)
    for budget in budgets:
        # Uniform audits first draw k disagreements among b distinct items.
        mass = hypergeom.pmf(counts[:budget+1], n, d, budget)
        np.testing.assert_allclose(mass.sum(0), 1, rtol=0, atol=1e-10)
        uniform = (mass * strict[:budget+1]).sum(0)
        uniform_tie = (mass * tied[:budget+1]).sum(0)
        # An illustrative fixed binomial cutoff, without a field error guarantee.
        cutoff = int(binom.ppf(.95, budget, .5)) + 1
        yield budget, cutoff, {
            'random_coin': uniform + 0.5 * uniform_tie,
            'conflict_coin': strict[budget] + 0.5 * tied[budget],
            'random_keep_tie': uniform,
            'conflict_keep_tie': strict[budget],
            'conflict_conservative': hypergeom.sf(cutoff - 1, d, w, budget),
        }


def evaluate(wg, group, history, budgets):
    """Collapse folds with identical counts, retaining all item weights."""
    n, m = wg.shape
    if len(np.unique(history)) != m:
        raise ValueError('Historical ranking needs a tie policy for this input')
    sizes = np.bincount(group)
    pairs = list(combinations(range(m), 2))
    first, second = np.array([sorted(p, key=history.__getitem__, reverse=True)
                              for p in pairs]).T
    acc = wg.mean(0)
    incumbent = acc[first]
    reference = (acc[first] + acc[second]) / 2
    rows = []
    for i, (a, b) in enumerate(zip(first, second)):
        delta = wg[:, b] - wg[:, a]
        wins = np.bincount(group, weights=(delta == 1)).astype(int)
        losses = np.bincount(group, weights=(delta == -1)).astype(int)
        w_total, d_total = wins.sum(), wins.sum() + losses.sum()
        held, reps = np.unique(np.column_stack([sizes, wins, losses]),
                               axis=0, return_counts=True)
        for (s, w, l), r in zip(held, reps):
            rows.append((i, n - s, d_total - w - l, w_total - w, r * (w - l), r * s))
    pair, pool, conflicts, successes, difference, weight = np.array(rows).T
    if not np.all(np.bincount(pair, weights=weight) == n):
        raise ArithmeticError('Held-out items must be counted exactly once per pair')

    def expected(prob):
        # Per-pair held-out accuracy and selection probability, weighted by items.
        score = incumbent + np.bincount(pair, weights=prob * difference) / n
        switch = np.bincount(pair, weights=prob * weight) / n
        return score, switch

    np.testing.assert_allclose(expected(np.full_like(pool, .5, dtype=float))[0],
                               reference, rtol=0, atol=1e-12)
    baselines = dict(
        models=m, items=n, groups=len(sizes), pairs=len(pairs),
        history_wins=int(sum(incumbent > acc[second])),
        history_ties=int(sum(incumbent == acc[second])),
        history_losses=int(sum(incumbent < acc[second])),
        min_conflicts=int(conflicts.min()),
        coin_pct=100 * reference.mean(), keep_pct=100 * incumbent.mean(),
        hindsight_pct=100 * np.maximum(incumbent, acc[second]).mean(),
        headroom_pp=100 * np.maximum(0, acc[second] - incumbent).mean(),
        conflicts_pct=100 * (wg[:, first] != wg[:, second]).mean(),
        shared_errors_pct=100 * (wg[:, first] + wg[:, second] == 0).mean())
    results = []
    # Drop all 19 pairs that contain a given model and re-average the rest.
    include = np.array([(first != j) & (second != j) for j in range(m)])
    for budget, cutoff, policies in audit_probabilities(pool, conflicts, successes, budgets):
        for name, prob in policies.items():
            score, switch = expected(prob)
            gap = 100 * (score - incumbent)
            drop_one = include @ gap / include.sum(axis=1)
            results.append(dict(
                labels=budget, policy=name, mean_accuracy_pct=100 * score.mean(),
                choose_historical_challenger_pct=100 * switch.mean(),
                vs_keep_pp=gap.mean(), pairs_improved_vs_keep=int(sum(gap > 1e-9)),
                pairs_harmed_vs_keep=int(sum(gap < -1e-9)),
                conservative_wins_required=cutoff if name.endswith('conservative') else '',
                drop_one_min_vs_keep_pp=drop_one.min(), drop_one_max_vs_keep_pp=drop_one.max()))
    return baselines, results


def write(path, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(v, 8) if isinstance(v, float) else v
                             for key, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, default=HERE.parents[4] / 'study' / 'extra06')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    wg, group, histories = read_inputs(args.inputs)
    summaries, policies = [], []
    for name, history in histories.items():
        baseline, results = evaluate(wg, group, history, BUDGETS)
        print(name, baseline, flush=True)
        summaries.append({'history': name, **baseline})
        policies.extend({'history': name, **d} for d in results)
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out / 'baselines.csv', summaries)
    write(args.out / 'audit_budget.csv', policies)


if __name__ == '__main__':
    main()
