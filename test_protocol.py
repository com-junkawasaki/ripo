"""Tests for docs/PROTOCOL.md. Each one also shows the case that must fail."""
from copy import deepcopy
import json
import math
from pathlib import Path
import statistics
import unittest

import protocol_models as m
from ripo import validate_dataset

# Changing a fixed value needs a new version and a new digest here.
VERSION_1_0_0 = '22a3aeaaa9547f6420a3c5cabf077ca19942af32a082bf60702693ea09457899'


def seen(i, a='x', b='y', value=1.0, start=0.0, kind='exchange', unit='message', roles=('peer', 'peer'), **more):
    return dict(id=f'o{i}', source=dict(instrument='log', record=f'line-{i}'), relation_type=kind,
                participants=[dict(ref=a, role=roles[0]), dict(ref=b, role=roles[1])], directed=False, value=value,
                unit=unit, valid_from=start, valid_to=start + 0.5, recorded_at=start + 1.0, data_version='1', **more)


def manifest(**more):
    return {**dict(schema='ripo.study-input.v1', protocol_sha256=m.protocol_digest(), dataset='stable/0', data_version='1',
                   sha256='0' * 64, origin='synthetic', license='generated here', permitted_use='any',
                   consent='not_applicable', instrument='protocol_models.synthetic', missing='none',
                   ground_truth=dict(kind='generator', limits='true only for the generator'), split='development'), **more}


class Protocol(unittest.TestCase):
    def test_version_is_fixed(self):
        self.assertEqual((m.PROTOCOL['version'], m.protocol_digest()), ('1.0.0', VERSION_1_0_0))
        changed = deepcopy(m.PROTOCOL)
        changed['decisions']['sampling_agreement_min'] = 0.7
        self.assertNotEqual(m.protocol_digest(changed), VERSION_1_0_0)

    def test_document_names_every_fixed_choice(self):
        text = (Path(__file__).parent / 'docs' / 'PROTOCOL.md').read_text()
        for name in [*m.PROTOCOL['relation_types'], *m.PROTOCOL['synthetic']['scenarios'], *m.PROTOCOL['observation_fields']]:
            self.assertIn(f'`{name}`', text)
        self.assertIn(m.protocol_digest(), text)

    def test_relation_types_stay_apart(self):
        m.check_observation(seen(1))
        with self.assertRaisesRegex(ValueError, 'fields'):
            m.check_observation(seen(1, kind='causation'))            # no intervention named
        cause = m.check_observation(seen(1, kind='causation', intervention='switched off x'))
        grant = m.check_observation(seen(2, kind='authority', unit='none', granted_by='owner'))
        for o in (cause, grant):
            with self.assertRaisesRegex(ValueError, 'not an input'):
                m.snapshots([o], 1, [0], 'xy')
        with self.assertRaisesRegex(ValueError, 'one relation type'):
            m.snapshots([seen(1), seen(2, kind='similarity', unit='1')], 1, [0], 'xy')

    def test_bad_observations_are_refused(self):
        for change in (dict(unit=''), dict(value=math.nan), dict(valid_to=0.0), dict(recorded_at=0.1), dict(source={}),
                       dict(data_version=''), dict(directed=None), dict(relation_type='likes')):
            with self.subTest(change), self.assertRaises(ValueError):
                m.check_observation({**seen(1), **change})
        with self.assertRaises(ValueError):
            m.check_observation(seen(1, 'x', 'x'))

    def test_windows_make_a_valid_snapshot(self):
        data = m.snapshots([seen(1), seen(2, value=2.0), seen(3, start=3.0)], 1, [0, 1, 3], 'xyz')
        validate_dataset(data)
        self.assertEqual([f['step'] for f in data['frames']], [0, 1, 3])          # 2 was not observed, 1 was silent
        self.assertEqual(data['frames'][0]['adjacency'][0], [0, 3.0, 0])
        self.assertEqual(data['frames'][1]['adjacency'][0], [0, 0, 0])
        for bad, text in ((lambda: m.snapshots([seen(1)], 3, [0], 'xy'), 'not fixed'),
                          (lambda: m.snapshots([seen(1, start=0.8)], 1, [0], 'xy'), 'crosses'),
                          (lambda: m.snapshots([seen(1, start=2.0)], 1, [0], 'xy'), 'not marked'),
                          (lambda: m.snapshots([seen(1), seen(1)], 1, [0], 'xy'), 'twice'),
                          (lambda: m.snapshots([], 1, [0], 'xy'), 'abstain'),
                          (lambda: m.snapshots([seen(i, kind='correlation', unit='1') for i in (1, 2)], 1, [0], 'xy'), 'no fixed rule')):
            with self.subTest(text), self.assertRaisesRegex(ValueError, text):
                bad()

    def test_projection_would_lose_and_is_refused(self):
        three = seen(1)
        three['participants'] = [dict(ref=r, role='peer') for r in 'xyz']
        pairs = [seen(i, a, b) for i, (a, b) in enumerate(('xy', 'yz', 'xz'))]
        self.assertEqual(m.clique_pairs([three]), m.clique_pairs(pairs))            # one meeting of three = three talks
        self.assertNotEqual([e['roles'] for e in m.hyperedges([three])], [e['roles'] for e in m.hyperedges(pairs)])
        self.assertEqual(m.projection_loss(pairs), {})
        cases = dict(arity=three, direction={**seen(1), 'directed': True}, sign=seen(1, value=-1.0),
                     roles=seen(1, roles=('buyer', 'seller')))
        for name, o in cases.items():
            with self.subTest(name):
                self.assertEqual(m.projection_loss([o]), {name: ['o1']})
                with self.assertRaisesRegex(ValueError, name):
                    m.snapshots([o], 1, [0], 'xyz')

    def test_manifest(self):
        m.check_manifest(manifest())
        m.check_manifest(manifest(origin='measured', consent='obtained'))
        for change in (dict(origin='measured'), dict(license=''), dict(protocol_sha256='0' * 64), dict(sha256='x'),
                       dict(ground_truth=dict(kind='expert label', limits='')), dict(split='both'), dict(missing='')):
            with self.subTest(change), self.assertRaises(ValueError):
                m.check_manifest(manifest(**change))

    def test_seeds_do_not_overlap(self):
        dev, held = set(m.seeds('development')), set(m.seeds('holdout'))
        self.assertEqual((len(dev), len(held), dev & held), (20, 100, set()))

    def test_generator(self):
        s = m.synthetic('stable', 0)
        self.assertEqual(s, m.synthetic('stable', 0))
        self.assertNotEqual(s, m.synthetic('stable', 1))
        inside = [v for step in s['steps'] for (a, b), v in step['counts'].items() if a[0] == b[0]]
        across = [v for step in s['steps'] for (a, b), v in step['counts'].items() if a[0] != b[0]]
        self.assertAlmostEqual(statistics.mean(inside), 6.0, delta=1.0)
        self.assertAlmostEqual(statistics.mean(across), 0.5, delta=0.3)
        gaps = [v is None for step in m.synthetic('stable', 0, 0.3)['steps'] for v in step['counts'].values()]
        self.assertAlmostEqual(statistics.mean(gaps), 0.3, delta=0.1)
        for bad in (('unknown', 0), ('stable', 0, 0.2), ('stable', 0, 0.0, 2.0)):
            with self.subTest(bad), self.assertRaises(ValueError):
                m.synthetic(*bad)

    def test_generated_links(self):
        self.assertEqual(m.synthetic('replacement', 0)['links'][3], {(0, 0), (1, 1)})   # by handoff
        self.assertEqual(m.synthetic('copy', 0)['links'][3], {(0, 0)})                  # a copy has no link
        self.assertEqual(m.synthetic('split_merge', 0)['links'][2], {(0, 0), (0, 1), (1, 2), (1, 3)})

    def test_scores(self):
        truth = [['a', 'b'], ['c', 'd']]
        self.assertEqual(m.co_membership(truth, truth), dict(precision=1, recall=1, adjusted_rand=1, boundary_merged=0))
        merged = m.co_membership([list('abcd')], truth)
        self.assertEqual((merged['recall'], merged['adjusted_rand'], merged['boundary_merged']), (1, 0, 1))
        self.assertIsNone(m.co_membership([['a'], ['b'], ['c'], ['d']], truth)['precision'])
        with self.assertRaises(ValueError):
            m.co_membership([['a', 'b']], truth)
        found = {(0, 0): 'supported', (0, 1): 'supported', (1, 1): 'unresolved'}
        self.assertEqual(m.lineage_errors(found, {(0, 0), (1, 1), (2, 2)}), dict(false_links=1, missed_links=1, unresolved=1))

    def test_prediction_uses_later_steps(self):
        cut = m.PROTOCOL['split']['train_steps']
        def gain(name):
            s = m.synthetic(name, 0)
            counts = [x['counts'] for x in s['steps']]
            two = [[f'{g}{i}' for i in range(4)] for g in 'ab']
            return m.log_score(two, counts[:cut], counts[cut:]) - m.log_score([sum(two, [])], counts[:cut], counts[cut:])
        self.assertGreater(gain('stable'), 0.5)
        self.assertLess(abs(gain('no_structure')), 0.1)

    def test_three_uncertainties_differ(self):
        counts = {('x', 'y'): 3, ('x', 'z'): 2, ('y', 'z'): 0}
        def closest(c):                                      # x joins the one it met more often
            return [['x', 'y'], ['z']] if c[('x', 'y')] >= c[('x', 'z')] else [['x', 'z'], ['y']]
        base = closest(counts)
        robust = m.agreement(base, map(closest, m.weight_draws(counts, 0)))
        sampled = m.agreement(base, map(closest, m.sampling_draws(counts, 0)))
        self.assertEqual(robust, 1.0)                        # weights hardly matter
        self.assertLess(sampled, 0.8)                        # five events are too few
        self.assertIsNone(m.calibration([]))                 # and neither is a probability of being right
        self.assertGreater(m.calibration([(1.0, False), (1.0, True)]), m.calibration([(0.5, False), (0.5, True)]))

    def test_decisions(self):
        ok = dict(ties=1, sampling_agreement=0.9, observed=True, false_group_rate=0.0, score=-1.0, common_rate_score=-2.0)
        self.assertEqual(m.decide(**ok), 'candidate')
        for change in (dict(ties=2), dict(sampling_agreement=0.79), dict(sampling_agreement=None), dict(observed=False)):
            self.assertEqual(m.decide(**{**ok, **change}), 'unresolved')
        for change in (dict(false_group_rate=0.06), dict(score=-3.0)):
            self.assertEqual(m.decide(**{**ok, **change}), 'rejected')

    def test_no_single_score(self):
        good = dict(protocol_sha256=m.protocol_digest(), co_membership=dict(precision=1.0))
        m.check_result(good)
        for bad in ({**good, 'overall_score': 1}, {**good, 'methods': [dict(existence=0.9)]}, dict(co_membership={})):
            with self.assertRaises(ValueError):
                m.check_result(bad)


if __name__ == '__main__':
    unittest.main()
