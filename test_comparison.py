"""Tests for compare_methods.py (docs/COMPARISON.md)."""
from itertools import product
import json
import math
from pathlib import Path
import re
import unittest

import numpy as np

import compare_methods as c
import protocol_models as pm
from engine import groups, kernel, optimize, partitions

HERE = Path(__file__).parent


def graph(seed, n=8):
    a = np.triu(np.random.default_rng(seed).poisson(3, (n, n)), 1)
    return (a + a.T).astype(float)


class Comparison(unittest.TestCase):
    def test_block_model_is_a_probability(self):
        """For every partition the probabilities of all data with 4 events add up to 1."""
        data = np.array([e for e in product(range(5), repeat=6) if sum(e) == 4]).T
        data_part = c.description_length(data) - c._block_pairs(4)[-1][:, None]
        np.testing.assert_allclose(np.exp(-data_part).sum(1), 1)
        self.assertAlmostEqual(np.exp(-c._block_pairs(4)[-1]).sum(), 1)      # and so do those of the partitions

    def test_block_model_ignores_order_and_refuses_weights(self):
        a, order = graph(1), np.random.default_rng(0).permutation(8)
        first, second = c.sbm(a), c.sbm(a[np.ix_(order, order)])
        self.assertAlmostEqual(first['gap'], second['gap'])
        self.assertEqual({frozenset(g) for g in groups(range(8), first['labels'])},
                         {frozenset(int(order[i]) for i in g) for g in groups(range(8), second['labels'])})
        with self.assertRaises(ValueError):
            c.sbm(a * 0.5)
        with self.assertRaises(ValueError):
            c.sbm(-a)
        self.assertEqual(c.sbm(a * 0)['status'], 'no_relational_evidence')

    def test_enumeration_against_a_second_program(self):
        """The best partition found by plain loops, for graphs with five nodes."""
        for seed in range(5):
            a = graph(seed, 5) + 0.1 * (1 - np.eye(5))
            b = kernel(a, 1.0)[0]
            scores = [sum(b[i, j] for i in range(5) for j in range(5) if p[i] == p[j]) for p in map(tuple, partitions(5))]
            r = optimize(a, 1.0)
            self.assertEqual(len(scores), 52)
            self.assertAlmostEqual(r['score'], max(scores))
            self.assertAlmostEqual(r['gap'], max(scores) - sorted(scores)[-2])

    def test_redrawn_makes_the_same_choice(self):
        for matrices in ([graph(i) for i in range(6)], [graph(0), np.pad(graph(0, 7), (0, 1))]):
            for method in c.METHODS[:3]:
                with self.subTest(method):
                    self.assertEqual(c.redrawn(method, matrices), [list(c.run_method(method, a)['labels']) for a in matrices])

    def test_minimum_over_time_is_the_value_at_tau_here(self):
        """Undirected graphs in continuous time: the trace only falls."""
        for seed in range(5):
            low, last = c.minimum_over_time(graph(seed) + 0.1 * (1 - np.eye(8)), 3.0)
            np.testing.assert_allclose(low, last, atol=1e-12)

    def test_complete_graph(self):
        a = 1 - np.eye(8)
        low, last = c.minimum_over_time(a, 1.0)
        self.assertAlmostEqual(last[0], 0)                                    # one group: always 0
        r = optimize(a, 1.0)
        self.assertEqual((sorted(r['labels']), r['ties']), (list(range(8)), 1))   # eight single nodes win
        self.assertAlmostEqual(r['score'], math.exp(-8 / 7) * (1 - 1 / 8))
        self.assertEqual(c.sbm(a * 5)['labels'], [0] * 8)

    def test_ties_are_counted(self):
        self.assertEqual(c.pick(np.array([2.0, 1.0, 1.0, 5.0])), (1, 2, 1.0))
        self.assertEqual(c.pick(np.array([1.0, 1.0])), (0, 2, None))

    def test_a_copy_gets_no_link_but_the_lookalike_control_gives_one(self):
        row = c.one_run(('copy', 0, 0.0, 0.0, 1, (1.0,)))[1]['modularity']
        self.assertEqual((row['link_false'], row['link_missed']), (0, 0))
        self.assertGreater(row['lookalike_false'], 0.3)

    def test_a_replacement_needs_its_handoff(self):
        row = c.one_run(('replacement', 0, 0.0, 0.0, 1, (1.0,)))[1]['modularity']
        self.assertEqual(row['link_missed'], 0)
        self.assertAlmostEqual(row['link_without_handoffs_missed'], 1 / 14)   # 16 of 224 node pairs, in one of 7 steps

    def test_gaps_are_reported(self):
        self.assertEqual(c.one_run(('stable', 0, 0.0, 0.0, 1, (1.0,)))[1]['sbm']['refused_if_gaps'], 0)
        self.assertGreater(c.one_run(('stable', 0, 0.3, 0.0, 1, (1.0,)))[1]['sbm']['refused_if_gaps'], 0.9)

    def test_stored_results(self):
        for part, runs in (('development', 20), ('holdout', 100)):
            data = pm.check_result(json.loads((HERE / 'results' / 'comparison' / f'{part}.json').read_text()))
            self.assertEqual((data['part'], {r['runs'] for r in data['rows']}), (part, {runs}))
            self.assertEqual({r['scenario'] for r in data['rows']}, set(pm.PROTOCOL['synthetic']['scenarios']))
            self.assertEqual(set(data['not_implemented']), {'coherent_sets', 'markov_blanket'})

    def test_document_matches_the_stored_results(self):
        from report_comparison import tables
        text = (HERE / 'docs' / 'COMPARISON.md').read_text()
        for name, table in tables().items():
            with self.subTest(name):
                self.assertIn(table, text)


if __name__ == '__main__':
    unittest.main()
