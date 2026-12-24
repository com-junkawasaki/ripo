"""Tests for docs/INC.md. A test name starts with the row it belongs to."""
from itertools import combinations, permutations, product
import json
from pathlib import Path
import random
import unittest

from inc_models import (UNIT, Endpoint, Inc, bisimilar, boundary_matched, broken_laws, classes,
                        congruence_failures, decode, encode, is_bisimulation, list_equal,
                        multiset_equal, respects, saturate, with_unit)

EXAMPLE = json.loads((Path(__file__).parent / 'examples/replacement.json').read_text())
TWO = [[f['ids'][:4], f['ids'][4:]] for f in EXAMPLE['frames']]


def snapshots(*frames, kind='exchange'):
    return dict(schema='ripo.snapshots.v1', directed=False, signed=False, arity=2, relation_kind=kind,
                frames=[dict(step=s, ids=list(ids), adjacency=a, handoffs=h) for s, ids, a, h in frames])


def complete(n, w=1.0):
    return [[0.0 if x == y else w for y in range(n)] for x in range(n)]


def twins(*triples):
    """x and x2 are bisimilar, y and z are not; the unit laws are saturated."""
    inc = Inc({i: 'T' for i in (UNIT, 'x', 'x2', 'y', 'z')},
              {UNIT: [], 'x': [Endpoint(UNIT, 'c')], 'x2': [Endpoint(UNIT, 'c')],
               'y': [Endpoint(UNIT, 'a')], 'z': [Endpoint(UNIT, 'b')]})
    inc = saturate(with_unit(inc))
    inc.resonance |= set(triples)
    return inc


def random_inc(rng, size=3):
    names = [UNIT, *'pqrs'[:size - 1]]
    boundary = {i: [Endpoint(rng.choice([j for j in names if j != i]), rng.choice('ab'), 'pos', rng.choice((1, 2)))
                    for _ in range(rng.randrange(3))] for i in names}
    inc = with_unit(Inc({i: rng.choice('TTU') for i in names}, boundary))
    inc.resonance |= {t for t in product(names, repeat=3) if rng.random() < .2}
    return inc


class IncModels(unittest.TestCase):
    def test_E1_round_trip(self):
        inc = encode(EXAMPLE, TWO, attributes={'a0': 'steel'})
        self.assertEqual(broken_laws(inc), set())
        self.assertEqual(decode(inc), (EXAMPLE, TWO, {'a0': 'steel'}))
        self.assertEqual(encode(*decode(inc)[:2], attributes=decode(inc)[2]), inc)

    def test_E1_order_of_ids_members_and_handoffs_is_kept(self):
        a = [[0.0, 0.5, 0.0], [0.5, 0.0, 0.25], [0.0, 0.25, 0.0]]
        s = snapshots((3, 'cab', a, []), (4, 'bca', a, [['b', 'a'], ['a', 'b']]))
        g = [[list('bc'), list('a')], [list('acb')]]
        self.assertEqual(decode(encode(s, g)), (s, g, {}))

    def test_E2_refused_instead_of_changed(self):
        ok = snapshots((0, 'ab', complete(2), []))
        self.assertEqual(broken_laws(encode(ok, [[]])), set())
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2, 1 / 3), [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2, 0.0001), [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2, -1.0), [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', [[0.0, 1.0], [2.0, 0.0]], [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'aa', complete(2), [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2), [['a', 'b']])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2), []), (1, 'ab', complete(2), [['a', 'c']])),
                          [[], []])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', [[1.0, 0.0], [0.0, 0.0]], [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', complete(2)[:1], [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'ab', [[0.0, 1.0, 1.0], [1.0, 0.0, 1.0]], [])), [[]])
        self.assertRaises(ValueError, encode, snapshots((0, 'abcdefghi', complete(9), [])), [[]])
        self.assertRaises(ValueError, encode, ok, [[['a', 'a']]])
        self.assertRaises(ValueError, encode, ok, [[[]]])
        self.assertRaises(ValueError, encode, ok, [[['c']]])
        self.assertRaises(ValueError, encode, ok, [])
        self.assertRaises(ValueError, encode, ok | {'signed': True}, [[]])
        extra = snapshots((0, 'ab', complete(2), []))
        extra['frames'][0]['note'] = 'x'
        self.assertRaises(ValueError, encode, extra, [[]])
        self.assertRaises(ValueError, Endpoint, 'a', 'r', 'pos', 0)
        self.assertRaises(ValueError, Endpoint, 'a', 'r', 'plus', 1)

    def test_E3_a_type_cannot_tell_kinds_apart(self):
        inc = encode(EXAMPLE, TWO)
        for i in inc.types:
            if i[0] == 'group':
                inc.types[i] = 'group'
        self.assertEqual(broken_laws(inc), {'type_consistent'})

    def test_laws_are_checked(self):
        def changed(**kw):
            inc = with_unit(Inc({UNIT: 'T', 'p': 'T', 'q': 'U'}, {UNIT: [], 'p': [], 'q': []}))
            for name, value in kw.items():
                getattr(inc, name).update(value)
            return broken_laws(inc)
        self.assertEqual(changed(), set())
        self.assertEqual(changed(boundary={'p': [Endpoint('p', 'r')]}), {'well_founded'})
        self.assertEqual(changed(boundary={'p': [Endpoint('q', 'r')]}), {'type_consistent'})
        self.assertEqual(changed(boundary={'p': [Endpoint('?', 'r')]}), {'closed', 'type_consistent'})
        self.assertEqual(changed(glue={('p', 'p'): 'p'}), {'selected_resonates'})
        self.assertEqual(changed(allow={(UNIT, 'q')}), {'type_preserve'})
        self.assertEqual(changed(glue={(UNIT, 'p'): UNIT}), {'unit_left', 'selected_resonates'})
        self.assertEqual(changed(glue={('p', UNIT): UNIT}), {'unit_right', 'selected_resonates'})

    def test_B1_matched_multiset_and_list_differ(self):
        e, f = Endpoint(UNIT, 'r'), Endpoint(UNIT, 's')
        inc = Inc({i: 'T' for i in (UNIT, 'once', 'twice', 'ef', 'fe', 'big', 'neg')},
                  {UNIT: [], 'once': [e], 'twice': [e, e], 'ef': [e, f], 'fe': [f, e],
                   'big': [Endpoint(UNIT, 'r', 'pos', 2)], 'neg': [Endpoint(UNIT, 'r', 'neg')]})
        same = {(i, i) for i in inc.types}
        def compare(i, j):
            return boundary_matched(inc, same, i, j), multiset_equal(inc, i, j), list_equal(inc, i, j)
        self.assertEqual(compare('once', 'twice'), (True, False, False))
        self.assertEqual(compare('ef', 'fe'), (True, True, False))
        self.assertEqual(compare('ef', 'ef'), (True, True, True))
        self.assertEqual(compare('twice', 'big'), (False, False, False))
        self.assertEqual(compare('once', 'neg'), (False, False, False))

    def test_B2_both_directions_are_needed(self):
        inc = Inc({i: 'T' for i in (UNIT, 'e', 'ef')},
                  {UNIT: [], 'e': [Endpoint(UNIT, 'r')], 'ef': [Endpoint(UNIT, 'r'), Endpoint(UNIT, 's')]})
        same = {(i, i) for i in inc.types}
        self.assertFalse(boundary_matched(inc, same, 'e', 'ef'))
        self.assertFalse(boundary_matched(inc, same, 'ef', 'e'))

    def test_B3_size_of_a_uniform_group_is_not_seen(self):
        s = snapshots((0, 'abcdefg', [[float(x != y and (x < 3) == (y < 3)) for y in range(7)]
                                      for x in range(7)], []))
        inc = encode(s, [[list('abc'), list('defg')]])
        three, four = ('group', 0, 0), ('group', 0, 1)
        self.assertTrue(bisimilar(inc, three, four))
        counted = classes(inc, counted=True)
        self.assertNotEqual(counted[three], counted[four])

    def test_classes_are_the_largest_bisimulation(self):
        rng = random.Random(343)
        for _ in range(40):
            inc = random_inc(rng)
            pairs = list(product(inc.types, repeat=2))
            union = set()
            for n in range(len(pairs) + 1):
                for rel in combinations(pairs, n):
                    if is_bisimulation(inc, set(rel)):
                        union |= set(rel)
            colour = classes(inc)
            self.assertEqual(union, {(i, j) for i, j in pairs if colour[i] == colour[j]})

    def test_O1_bisimilar_is_not_the_same(self):
        inc = encode(EXAMPLE, TWO)
        self.assertTrue(bisimilar(inc, ('group', 0, 0), ('group', 0, 1)))   # two groups at one time
        self.assertTrue(bisimilar(inc, ('group', 0, 0), ('group', 5, 0)))   # a and its replacement
        self.assertTrue(bisimilar(inc, ('obs', 0, 'a0'), ('obs', 0, 'b3')))
        self.assertFalse(bisimilar(inc, ('group', 0, 0), ('obs', 0, 'a0')))
        self.assertEqual(sum(i[0] == 'group' for i in inc.types), 12)
        self.assertEqual(len({c for i, c in classes(inc).items() if i[0] == 'group'}), 1)

    def test_O2_an_observation_without_contacts_looks_like_the_unit(self):
        inc = encode(snapshots((0, 'ab', complete(2, 0.0), [])), [[]])
        self.assertTrue(bisimilar(inc, ('obs', 0, 'a'), UNIT))

    def test_O3_material_counts_only_where_it_is_observed(self):
        s = snapshots((0, 'abcd', [[0.0, 1.0, 0, 0], [1.0, 0.0, 0, 0], [0, 0, 0.0, 1.0], [0, 0, 1.0, 0.0]], []))
        g, ab, cd = [[list('ab'), list('cd')]], ('group', 0, 0), ('group', 0, 1)
        material = dict(a='steel', b='steel', c='wood', d='wood')
        self.assertTrue(bisimilar(encode(s, g), ab, cd))
        self.assertFalse(bisimilar(encode(s, g, attributes=material), ab, cd))
        # As elements of the carrier, steel and wood are two things without a boundary.
        inc = encode(s, g)
        for word in ('steel', 'wood'):
            inc.types[word], inc.boundary[word] = inc.types[ab], []
        for x, word in material.items():
            inc.boundary['obs', 0, x].append(Endpoint(word, 'made of'))
        with_unit(inc)
        self.assertEqual(broken_laws(inc), set())
        self.assertTrue(bisimilar(inc, ab, cd))
        # As types they are seen, but then steel cannot touch wood.
        inc = Inc({UNIT: 'T', 'p': 'steel', 'q': 'wood'}, {UNIT: [], 'p': [], 'q': []})
        self.assertFalse(bisimilar(inc, 'p', 'q'))
        inc.boundary['p'] = [Endpoint('q', 'contact')]
        self.assertEqual(broken_laws(with_unit(inc)), {'type_consistent'})

    def test_C1_each_of_the_three_positions_is_needed(self):
        self.assertEqual(broken_laws(twins()), set())
        self.assertTrue(bisimilar(twins(), 'x', 'x2'))
        self.assertEqual(congruence_failures(twins()), {})
        for place, triple in enumerate((('x', 'y', 'z'), ('y', 'x', 'z'), ('y', 'z', 'x')), 1):
            self.assertEqual(set(congruence_failures(twins(triple))), {place})
            self.assertEqual(congruence_failures(saturate(twins(triple))), {})
        self.assertEqual(congruence_failures(twins(('x', 'y', 'z'), ('x2', 'y', 'z'))), {})

    def test_C1_one_position_at_a_time_is_enough(self):
        rng = random.Random(344)
        seen = set()
        for _ in range(300):
            inc = random_inc(rng, 4)
            if rng.random() < .5:
                inc = saturate(inc)
            colour = classes(inc)
            triples = list(product(inc.types, repeat=3))
            full = all((s in inc.resonance) == (t in inc.resonance) for s in triples for t in triples
                       if all(colour[a] == colour[b] for a, b in zip(s, t)))
            self.assertEqual(full, not congruence_failures(inc))
            seen.add((full, len(set(colour.values())) < 4))
        self.assertEqual(seen, set(product((True, False), (True, False))) - {(False, False)})

    def test_C2_a_related_mode_is_weaker_than_congruence(self):
        inc = twins(('y', 'z', 'x'))
        self.assertTrue(respects(inc))
        self.assertEqual(set(congruence_failures(inc)), {3})
        self.assertFalse(respects(twins(('x', 'y', 'z'))))
        # The two bisimilar modes x and x2 are one answer, whichever twin gives it.
        self.assertTrue(respects(twins(('x', 'y', 'x'), ('x2', 'y', 'x2'))))

    def test_C2_congruent_is_respects_and_a_saturated_mode(self):
        rng = random.Random(345)
        seen = set()
        for _ in range(200):
            inc = random_inc(rng, 4)
            if rng.random() < .5:
                inc = saturate(inc)
            failed = congruence_failures(inc)
            self.assertEqual(not failed, respects(inc) and 3 not in failed)
            seen.add(not failed)
        self.assertEqual(seen, {True, False})

    def test_C3_the_default_resonance_is_congruent_only_without_twins(self):
        seen = set()
        ends = [[], ['a'], ['b'], ['a', 'b']]
        for labels in product(ends, repeat=3):
            names = 'pqr'
            inc = with_unit(Inc({i: 'T' for i in (UNIT, *names)},
                                {UNIT: [], **{i: [Endpoint(UNIT, r) for r in l] for i, l in zip(names, labels)}}))
            twinless = len(set(classes(inc).values())) == 4
            self.assertEqual(not congruence_failures(inc), twinless)
            seen.add(twinless)
        self.assertEqual(seen, {True, False})

    def test_C4_lineage_does_not_descend(self):
        inc = encode(EXAMPLE, TWO)
        self.assertEqual(set(congruence_failures(inc)), {1, 2, 3})
        a0, b0, a1, b1 = (('group', t, n) for t in (0, 1) for n in (0, 1))
        self.assertIn((a0, a0, a1), inc.resonance)
        self.assertNotIn((b0, b0, a1), inc.resonance)
        wide = saturate(inc)
        self.assertEqual(broken_laws(wide), set())
        self.assertEqual(congruence_failures(wide), {})
        self.assertIn((b0, b0, a1), wide.resonance)   # now every group succeeds every group

    def test_R1_modes_of_the_example(self):
        inc = encode(EXAMPLE, TWO)
        modes = {t for t in inc.resonance if UNIT not in t}
        self.assertEqual(modes, {(('group', t, n), ('group', t, n), ('group', t + 1, n))
                                 for t in range(5) for n in (0, 1)})
        copy = json.loads(json.dumps(EXAMPLE))
        copy['frames'][3]['handoffs'] = []
        self.assertNotIn((('group', 2, 0),) * 2 + (('group', 3, 0),), encode(copy, TWO).resonance)

    def test_R2_split_has_modes_but_no_selection(self):
        s = snapshots((0, 'abcd', complete(4), []), (1, 'abcd', complete(4), []), (2, 'abcd', complete(4), []))
        inc = encode(s, [[list('abcd')], [list('ab'), list('cd')], [list('abcd')]])
        whole, left, right, again = ('group', 0, 0), ('group', 1, 0), ('group', 1, 1), ('group', 2, 0)
        self.assertEqual({k for i, j, k in inc.resonance if (i, j) == (whole, whole)}, {left, right})
        self.assertNotIn((whole, whole), inc.glue)
        self.assertEqual(inc.glue[left, right], again)

    def test_R3_a_gap_is_not_a_no(self):
        def one(step):
            s = snapshots((0, 'ab', complete(2), []), (step, 'ab', complete(2), []))
            return encode(s, [[list('ab')]] * 2)
        g, h = ('group', 0, 0), ('group', 1, 0)
        self.assertIn((g, g, h), one(1).resonance)
        self.assertNotIn((g, g, h), one(2).resonance)
        self.assertNotIn((g, g), one(2).allow)   # not asked, as opposed to asked and refused
        self.assertIn((g, g), one(1).allow)

    def test_R4_resonance_says_neither_when_nor_why(self):
        def history(start, after, handoffs):
            s = snapshots((start, 'ab', complete(2), []), (start + 1, after, complete(2), handoffs))
            return encode(s, [[list('ab')], [list(after)]])
        early, late = history(0, 'ab', []), history(70, 'ab', [])
        handed = history(0, 'cd', [['a', 'c'], ['b', 'd']])
        def groups_only(inc):
            return {t for t in inc.resonance if all(i[0] == 'group' for i in t)}
        self.assertEqual(early.resonance, late.resonance)
        self.assertEqual(groups_only(early), groups_only(handed))


if __name__ == '__main__':
    unittest.main()
