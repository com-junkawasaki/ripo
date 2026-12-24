"""Tests for docs/CAUSAL.md: the simulator against known answers, and the rules."""
import json
from math import sqrt
from pathlib import Path
import unittest

import numpy as np

from causal_models import (A, B, CONTROL, ENV, P, PROTOCOL, TRUTH, cell, difference, judge, observational,
                           recovery_curve, simulate, step, study, toy_removals, verdict)
from engine import intervention_experiment

RESULTS = Path(__file__).parent / 'results/causal'
QUIET = dict(noise=0)


def settled(system, hold, target):
    return simulate(system, 1, np.random.default_rng(0), hold, steps=1200, **QUIET)[-1, target, 0]


def exact_effect(system, source, target):
    """Without noise, held until everything has settled."""
    span = 200, 1200
    return (settled(system, ((source,), 0.0, *span), target)
            - settled(system, ((source,), P['delta'], *span), target)) / P['delta']


class Simulator(unittest.TestCase):
    def test_every_held_system_rests_at_one(self):
        for system in TRUTH:
            if system not in ('resident', 'starved_mutual'):
                self.assertAlmostEqual(settled(system, None, A), 1, places=9, msg=system)
                self.assertAlmostEqual(settled(system, None, B), 1, places=9, msg=system)
        self.assertLess(settled('starved_mutual', None, A), 1e-9)
        self.assertAlmostEqual(settled('resident', None, A), 0.9995 ** 1200, places=9)

    def test_effects_agree_with_the_solution_on_paper(self):
        made = 0.125 * 4 * .7 ** 2 / (1 + 4 * .7 ** 2)     # production at 0.7
        paper = {('mutual', A, B): (1 - made / .1) / .3, ('mutual', B, A): (1 - made / .1) / .3,
                 ('one_way', A, B): (1 - made / .1) / .3, ('one_way', B, A): 0,
                 ('supplied', A, B): 0, ('supplied', ENV, A): 1, ('common_cause', A, B): 0,
                 ('resident', A, B): 0, ('open_mutual', A, B): (1 - (made + .1) / .2) / .3,
                 ('open_mutual', B, A): (1 - (made + .1) / .2) / .3}
        for (system, source, target), value in paper.items():
            self.assertAlmostEqual(exact_effect(system, source, target), value, places=6, msg=system)
        for system in TRUTH:
            self.assertEqual(exact_effect(system, CONTROL, A), 0)
            self.assertEqual(exact_effect(system, CONTROL, B), 0)

    def test_a_second_program_gives_the_same_path(self):
        """Plain numbers instead of arrays, with noise, a hold and a latent cause."""
        rng = np.random.default_rng(5)
        got = simulate('confounded_mutual', 3, rng, ((A,), 0.3, 60, 90), 0.01, 120)[:, :, 1]
        rng = np.random.default_rng(5)
        drive, shocks = rng.normal(size=(125, 3))[:, 1] * 0.05, rng.normal(size=(120, 4, 3))[:, :, 1] * 0.01
        z = [0.0]
        for t in range(1, 125):
            z.append(0.9 * z[-1] + drive[t])
        a = b = e = c = 1.0
        path = []
        for t in range(120):
            def made(x):
                return 0.5 * e * x ** 2 / (1 + 4 * x ** 2)
            a, b, e, c = (a + made(b) - 0.1 * a + 0.05 * z[t + 5] + shocks[t][0],
                          b + made(a) - 0.1 * b + 0.05 * z[t] + shocks[t][1],
                          e + 0.5 * (1 - e) + shocks[t][2], c + 0.5 * (1 - c) + shocks[t][3])
            if 60 <= t < 90:
                a = sum(p[0] for p in path[10:60]) / 50 - 0.3
            path.append((a, b, e, c))
        self.assertLess(np.abs(got - np.array(path)).max(), 1e-12)

    def test_noise_has_the_expected_size(self):
        runs = simulate('supplied', 400, np.random.default_rng(3), noise=0.01)
        spread = runs[300:, CONTROL].std()
        self.assertAlmostEqual(spread, 0.01 / sqrt(1 - 0.25), delta=0.0003)

    def test_the_two_arms_differ_only_in_level(self):
        same, lower = (simulate('mutual', 4, np.random.default_rng(1), ((A,), d, 200, 400)) for d in (0, .3))
        self.assertTrue((same[:200] == lower[:200]).all())
        self.assertTrue(np.allclose(same[200:400, A] - lower[200:400, A], 0.3))
        self.assertEqual(np.ptp(same[200:400, A], axis=0).max(), 0)

    def test_unknown_system_is_refused(self):
        self.assertRaises(ValueError, step, 'other', np.ones((4, 1)), 0, 0)

    def test_a_large_loss_is_final_and_a_small_one_is_not(self):
        curve = dict(recovery_curve())
        self.assertEqual({q: round(v) for q, v in curve.items() if q <= .7}, {q: 1 for q in curve if q <= .7})
        self.assertTrue(all(v < 1e-6 for q, v in curve.items() if q >= .8))
        self.assertAlmostEqual(curve[.75], .25, places=6)       # exactly on the threshold
        self.assertTrue(all(abs(v - 1) < 1e-6 for _, v in recovery_curve('supplied')))


class Rules(unittest.TestCase):
    def test_margin(self):
        self.assertEqual([judge(*x) for x in ((.11, .3), (-.09, .09), (.05, .2), (-.3, -.2), (.1, .2), (-.1, .05))],
                         ['supported', 'absent', 'unresolved', 'unresolved', 'unresolved', 'unresolved'])

    def test_interval(self):
        d, low, high = difference(np.array([1., 2, 3]), np.array([0., 1, 2]))
        self.assertEqual(d, 1)
        self.assertAlmostEqual(high - low, 2 * 1.96 * sqrt(2 / 3))

    def test_verdicts(self):
        def v(ab, ba, held=1.0, back=0.0, ca='absent', cb='absent'):
            return verdict({'a->b': ab, 'b->a': ba, 'control->a': ca, 'control->b': cb}, held, back)
        s, n, u = 'supported', 'absent', 'unresolved'
        self.assertEqual(v(s, s), 'mutual')
        self.assertEqual(v(s, s, back=1), 'mutual_and_supplied')
        self.assertEqual((v(s, n), v(n, s, back=1)), ('one_way',) * 2)
        self.assertEqual((v(n, n), v(n, n, back=1)), ('resident', 'supplied_from_outside'))
        self.assertEqual((v(s, s, held=0), v(s, s, held=.1), v(s, s, held=.5)), ('not_held', 'not_held', u))
        self.assertEqual((v(s, s, back=.5), v(s, u), v(u, n), v(s, s, ca=u), v(s, s, cb=u)), (u,) * 5)
        self.assertEqual((v(s, s, ca=s), v(s, s, held=0, cb=s)), ('invalid_control',) * 2)

    def test_watching_alone_is_fooled_by_a_common_cause(self):
        runs = simulate('common_cause', 10, np.random.default_rng(7))
        self.assertEqual({k: observational(runs)[k] for k in ('dense', 'a_predicts_b')},
                         {'dense': True, 'a_predicts_b': True})
        self.assertEqual(exact_effect('common_cause', A, B), 0)
        self.assertEqual(observational(simulate('one_way', 10, np.random.default_rng(7))),
                         {'dense': False, 'a_predicts_b': True, 'b_predicts_a': False})

    def test_studies_find_the_known_answer_when_there_is_little_noise(self):
        for system in TRUTH:
            if system not in ('common_cause', 'confounded_mutual'):
                self.assertEqual(study(system, 40, np.random.default_rng([9, 9]))['verdict'], TRUTH[system], system)


class Toy(unittest.TestCase):
    def test_unequal_cuts_are_those_of_the_engine(self):
        ends = {r['name']: r['analytic_equilibrium'] for r in intervention_experiment()['results']}
        rest = [r['rest'] for r in toy_removals()]
        self.assertAlmostEqual(rest[0], ends['cut_internal'])
        self.assertAlmostEqual(rest[1], ends['cut_external'])

    def test_equal_cuts_do_not_rank_the_two(self):
        rest = [r['rest'] for r in toy_removals()]
        self.assertEqual(rest[1], rest[2])              # the same amount from either: the same end
        self.assertEqual(rest[4], rest[5])
        self.assertAlmostEqual(rest[3], 0.5)            # the same amount, another meaning of "cut"


class Results(unittest.TestCase):
    def test_stored_results_belong_to_this_protocol(self):
        for name, plan in PROTOCOL['runs'].items():
            got = json.loads((RESULTS / f'{name}.json').read_text())
            self.assertEqual((got['protocol'], got['plan']), (PROTOCOL['version'], plan))
            self.assertEqual(len(got['cells']), len(TRUTH) * len(plan['replicates']) * len(plan['noise']))
            self.assertTrue(all(sum(c['verdicts'].values()) == plan['studies'] for c in got['cells'].values()))

    def test_one_cell_is_reproduced(self):
        plan = PROTOCOL['runs']['development']
        stored = json.loads((RESULTS / 'development.json').read_text())['cells']
        key, got = cell((plan, 'one_way', 10, 0.01))
        self.assertEqual(json.loads(json.dumps(got)), stored[key])


if __name__ == '__main__':
    unittest.main()
