"""Small exhaustive checks. No archived answers or external services needed."""
import unittest
from itertools import combinations, product

import numpy as np

from audit_budget import audit_probabilities, evaluate


class TestReplay(unittest.TestCase):
    def test_all_small_pools(self):
        # The labels represent wins for the challenger (+1), losses (-1), or
        # an agreement (0). Enumerate each distinct item subset by position.
        for n in range(1, 8):
            for d in range(1, n + 1):
                ws = np.arange(d + 1)
                pools = np.array([[1]*w + [-1]*(d-w) + [0]*(n-d) for w in ws])
                for b, cutoff, policies in audit_probabilities(n, d, ws, range(1, d+1)):
                    for name, p in policies.items():
                        size = n if name.startswith('random') else d
                        indices = list(combinations(range(size), b))
                        margins = pools[:, np.array(indices)].sum(axis=-1)
                        if name.endswith('conservative'):
                            picked = (margins + b) >= 2 * cutoff
                        else:
                            tie = 0.5 if name.endswith('coin') else 0.0
                            picked = (margins > 0) + (margins == 0) * tie
                        np.testing.assert_allclose(p, picked.mean(1), rtol=0, atol=1e-12)

    def test_unequal_folds(self):
        # Hold out one entire cluster, enumerate audit subsets, then score each
        # held-out example directly. Exercise both agreement outcomes and ties.
        wg = np.array(list(product([0, 1], repeat=3)))
        groups = np.array([0, 1, 1, 2, 2, 3, 3, 4])
        history = np.array([.8, .6, .7])
        _, results = evaluate(wg, groups, history, [1, 2])
        for row in results:
            name, b = row['policy'], row['labels']
            scores, choices = [], []
            for pair in combinations(range(3), 2):
                a, c = sorted(pair, key=history.__getitem__, reverse=True)
                for g in np.unique(groups):
                    held = groups == g
                    pool = [i for i in range(len(wg)) if not held[i] and
                            (name.startswith('random') or wg[i, a] != wg[i, c])]
                    votes = []
                    for subset in combinations(pool, b):
                        challenger = wg[list(subset), c].sum()
                        incumbent = wg[list(subset), a].sum()
                        if name.endswith('conservative'):
                            vote = challenger >= row['conservative_wins_required']
                        elif challenger == incumbent:
                            vote = .5 if name.endswith('coin') else 0
                        else:
                            vote = challenger > incumbent
                        votes.append(vote)
                    prob = np.mean(votes)
                    scores.extend((1 - prob) * wg[held, a] + prob * wg[held, c])
                    choices.extend([prob] * held.sum())
            self.assertAlmostEqual(100 * np.mean(scores), row['mean_accuracy_pct'])
            self.assertAlmostEqual(100 * np.mean(choices),
                                   row['choose_historical_challenger_pct'])

    def test_insufficient_pool(self):
        with self.assertRaises(ValueError):
            list(audit_probabilities(5, 1, np.array([1]), [2]))


if __name__ == '__main__':
    unittest.main()
