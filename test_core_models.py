"""One test per row of docs/CORE.md. A test name is the row's identifier."""
from pathlib import Path
import re
import unittest

from core_models import (NOT_SUPPORTED, PROFILE_0_2, SUPPORTED, UNRESOLVED, Description, History,
                         Policy, aspects, assess, content_equal, contour, continues, crossing,
                         observationally_equal, separates)

STEP = Policy('half the members stay, step by step', 0.5, False, 1, 'all')
ENDS = Policy('half the members stay, ends compared', 0.5, False, 99, 'all', 'direct')
REFUSE = Policy('as 0.2, but a branch is not decided', 0.0, True, 1, 'refuse')


class CoreModels(unittest.TestCase):
    def test_I1_aspects_are_not_classes(self):
        note = Description({'temp': 20}, 'room', 0, ('paper',), ('operator',))
        self.assertEqual(aspects(note), {'formal', 'realized', 'meaningful'})
        self.assertEqual(aspects(Description({'temp': 20}, 'room', 0)), {'formal'})
        self.assertEqual(aspects(Description({'temp': 20}, 'room', 0, ('paper',))), {'formal', 'realized'})

    def test_S1_equal_content_two_referents(self):
        a, b = Description({'shape': 'ring'}, 'p', 0), Description({'shape': 'ring'}, 'q', 0)
        self.assertTrue(content_equal(a, b))
        self.assertNotEqual(a.about, b.about)

    def test_S2_one_referent_unequal_content(self):
        a, b = Description({'temp': 20}, 'p', 0), Description({'temp': 21}, 'p', 1)
        self.assertFalse(content_equal(a, b))
        self.assertEqual(a.about, b.about)

    def test_S3_content_equality_depends_on_the_codec(self):
        a, b = Description([1, 2], 'p', 0), Description([2, 1], 'p', 0)
        self.assertFalse(content_equal(a, b))
        self.assertTrue(content_equal(a, b, codec=lambda c: bytes(sorted(c))))

    def test_S4_observational_equality_depends_on_the_observations(self):
        p, q = {'mass': 1, 'spin': 0}, {'mass': 1, 'spin': 1}
        mass, spin = (lambda x: x['mass']), (lambda x: x['spin'])
        self.assertTrue(observationally_equal(p, q, [mass]))
        self.assertFalse(observationally_equal(p, q, [mass, spin]))

    def test_P1_every_member_replaced(self):
        h = History([{'p': 'abcd'}, {'p': 'cdef'}, {'p': 'efgh'}])
        self.assertEqual(continues(h, STEP, 0, 'p', 2, 'p'), SUPPORTED)
        self.assertEqual(continues(h, ENDS, 0, 'p', 2, 'p'), NOT_SUPPORTED)
        at_once = History([{'p': 'abcd'}, {'p': 'efgh'}])
        self.assertEqual(continues(at_once, PROFILE_0_2, 0, 'p', 1, 'p'), NOT_SUPPORTED)
        at_once.handoffs.add((0, 'p', 1, 'p'))
        self.assertEqual(continues(at_once, PROFILE_0_2, 0, 'p', 1, 'p'), SUPPORTED)
        self.assertEqual(continues(at_once, STEP, 0, 'p', 1, 'p'), NOT_SUPPORTED)

    def test_P2_not_transitive_when_ends_are_compared(self):
        h = History([{'p': 'abcd'}, {'p': 'cdef'}, {'p': 'efgh'}])
        self.assertEqual(continues(h, ENDS, 0, 'p', 1, 'p'), SUPPORTED)
        self.assertEqual(continues(h, ENDS, 1, 'p', 2, 'p'), SUPPORTED)
        self.assertEqual(continues(h, ENDS, 0, 'p', 2, 'p'), NOT_SUPPORTED)

    def test_P3_a_gap_is_unresolved(self):
        h = History([{'p': 'ab'}, None, {'p': 'ab'}])
        self.assertEqual(continues(h, PROFILE_0_2, 0, 'p', 2, 'p'), UNRESOLVED)
        patient = Policy('one missing step allowed', 0.5, False, 2, 'all')
        self.assertEqual(continues(h, patient, 0, 'p', 2, 'p'), SUPPORTED)

    def test_P4_a_split_has_two_successors(self):
        h = History([{'p': 'abcd'}, {'q': 'ab', 'r': 'cd'}])
        for successor in 'qr':
            self.assertEqual(continues(h, PROFILE_0_2, 0, 'p', 1, successor), SUPPORTED)
            self.assertEqual(continues(h, REFUSE, 0, 'p', 1, successor), UNRESOLVED)

    def test_P5_a_merge_has_two_predecessors(self):
        h = History([{'q': 'ab', 'r': 'cd'}, {'p': 'abcd'}])
        for predecessor in 'qr':
            self.assertEqual(continues(h, PROFILE_0_2, 0, predecessor, 1, 'p'), SUPPORTED)
            self.assertEqual(continues(h, REFUSE, 0, predecessor, 1, 'p'), UNRESOLVED)

    def test_P6_a_copy_is_not_a_successor(self):
        h = History([{'p': 'ab'}, {'p': 'ab', 'copy': 'xy'}])
        size = [lambda members: len(members)]
        self.assertTrue(observationally_equal(h.frames[0]['p'], h.frames[1]['copy'], size))
        self.assertEqual(continues(h, PROFILE_0_2, 0, 'p', 1, 'copy'), NOT_SUPPORTED)

    def test_E1_support_is_not_truth(self):
        world = {'door open': False}
        evidence = [('sensor', 'door open', 'for')]
        self.assertEqual(assess('door open', evidence, {'sensor'}), SUPPORTED)
        self.assertFalse(world['door open'])

    def test_E2_two_policies_can_disagree(self):
        evidence = [('sensor', 'door open', 'for')]
        self.assertEqual(assess('door open', evidence, {'sensor'}), SUPPORTED)
        self.assertEqual(assess('door open', evidence, {'sensor', 'witness'}), UNRESOLVED)

    def test_E3_no_evidence_is_unresolved(self):
        self.assertEqual(assess('door open', [], {'sensor'}), UNRESOLVED)

    def test_B1_five_boundaries_come_apart(self):
        # x - b - y: b copies x with noise, y copies b with noise.
        copy = lambda s, t: 0.9 if s == t else 0.1
        joint = {(x, b, y): 0.5 * copy(x, b) * copy(b, y) for x in (0, 1) for b in (0, 1) for y in (0, 1)}
        self.assertTrue(separates(joint, [0], [1], [2]))
        self.assertFalse(separates(joint, [0], [], [2]))
        edges = {('x', 'b'), ('b', 'y')}
        self.assertEqual(crossing(edges, 'x'), {('x', 'b')})          # an edge, where the blanket is a variable
        may_read = {('operator', 'x'), ('operator', 'y')}             # allowed across both
        self.assertNotIn(('operator', 'b'), may_read)
        row = {'x': (0, 0), 'b': (1, 0), 'y': (2, 0)}
        turned = {k: (y, x) for k, (x, y) in row.items()}
        self.assertNotEqual(contour(row, 'xb'), contour(turned, 'xb'))  # only the drawing changed
        inc = [('x', 'part', +1, 1), ('x', 'part', +1, 1)]            # a list: repeats are kept
        self.assertNotEqual(len(inc), len(set(inc)))

    def test_N1_equal_records_cannot_decide_an_unrecorded_predicate(self):
        record = lambda world: (world['nodes'], world['edges'])
        cell = {'nodes': 'ab', 'edges': (('a', 'b', 1.0),), 'alive': True}
        circuit = {**cell, 'alive': False}
        self.assertEqual(record(cell), record(circuit))
        # Any rule that reads only the record gives both worlds one answer.
        for rule in (lambda r: True, lambda r: False, lambda r: len(r[0]) > 1):
            answers = [rule(record(w)) == w['alive'] for w in (cell, circuit)]
            self.assertEqual(sorted(answers), [False, True])

    def test_profile_0_2_is_what_the_engine_does(self):
        from engine import lineage
        cases = [([['a', 'b'], ['c', 'd']], [['a', 'c'], ['b'], ['e']], [('d', 'e')]),
                 ([['a', 'b', 'c', 'd']], [['a'], ['b', 'c', 'd']], []),
                 ([['a'], ['b']], [['a', 'b']], []), ([['a']], [['b']], [])]
        for before, after, handoffs in cases:
            got = {(e['source'], e['target']) for e in lineage(before, after, handoffs)['links']}
            frames = [dict(enumerate(before)), dict(enumerate(after))]
            records = {(0, i, 1, j) for a, b in handoffs for i, l in enumerate(before)
                       for j, r in enumerate(after) if a in l and b in r}
            want = {(i, j) for i in frames[0] for j in frames[1]
                    if continues(History(frames, records), PROFILE_0_2, 0, i, 1, j) == SUPPORTED}
            self.assertEqual(got, want)

    def test_document_and_models_name_the_same_rows(self):
        text = Path(__file__).with_name('docs').joinpath('CORE.md').read_text()
        rows = set(re.findall(r'^\| ([ISPEBN]\d) \|', text, re.M))
        tests = {n.split('_')[1] for n in dir(self) if re.match(r'test_[ISPEBN]\d_', n)}
        self.assertEqual(rows, tests)


if __name__ == '__main__':
    unittest.main()
