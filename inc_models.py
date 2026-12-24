"""Finite Inc structures and an encoding of RIPO snapshots, for docs/INC.md.

Standard library only. The definitions follow the Lean source of Inc at
1bb368dc35827133cf42f7e4191f41cbfc754b1f by reading; Lean was not run. A result
here is a result about the finite structure it was computed for.
"""
from collections import Counter
from dataclasses import dataclass, field
from itertools import product

INC_REVISION = '1bb368dc35827133cf42f7e4191f41cbfc754b1f'
SIGNS = ('neg', 'zero', 'pos')
UNIT = ('unit',)


# --- Inc, finite -----------------------------------------------------------
@dataclass(frozen=True)
class Endpoint:
    i: object          # the element it points to
    role: object
    sign: str = 'pos'
    mult: int = 1

    def __post_init__(self):
        if self.sign not in SIGNS:
            raise ValueError('sign must be neg, zero or pos')
        if type(self.mult) is not int or self.mult < 1:
            raise ValueError('multiplicity must be a whole number of at least 1')

    @property
    def label(self):
        return self.role, self.sign, self.mult


@dataclass
class Inc:
    types: dict                                    # element -> type; the keys are the carrier
    boundary: dict                                 # element -> list of Endpoint, in order
    unit: object = UNIT
    glue: dict = field(default_factory=dict)       # (i, j) -> k, the selector
    resonance: set = field(default_factory=set)    # {(i, j, k)}
    allow: set = field(default_factory=set)        # {(i, j)}, the guard


def with_unit(inc):
    """Add what the unit laws ask for: glue unit i = i = glue i unit."""
    for i in inc.types:
        inc.glue[inc.unit, i] = inc.glue[i, inc.unit] = i
    inc.resonance |= {(i, j, k) for (i, j), k in inc.glue.items()}
    return inc


def broken_laws(inc):
    """The laws of `structure Incidence` that this structure breaks."""
    ends = [(i, e) for i in inc.types for e in inc.boundary[i]]
    checks = {
        'closed': all(e.i in inc.types for _, e in ends),
        'type_consistent': all(inc.types.get(e.i) == inc.types[i] for i, e in ends),
        'well_founded': all(e.i != i for i, e in ends),
        'unit_left': all(inc.glue.get((inc.unit, i)) == i for i in inc.types),
        'unit_right': all(inc.glue.get((i, inc.unit)) == i for i in inc.types),
        'selected_resonates': all((*ij, k) in inc.resonance for ij, k in inc.glue.items()),
        'type_preserve': all(inc.types[k] == inc.types[ij[0]]
                             for ij, k in inc.glue.items() if ij in inc.allow)}
    return {name for name, holds in checks.items() if not holds}


# --- three ways to compare boundaries --------------------------------------
def boundary_matched(inc, rel, i, j):
    """Lean `boundaryMatched`: each endpoint has a partner, in both directions.
    One partner may serve several endpoints, so repeats are not counted."""
    def fits(e, f):
        return e.label == f.label and (e.i, f.i) in rel
    left, right = inc.boundary[i], inc.boundary[j]
    return (all(any(fits(e, f) for f in right) for e in left)
            and all(any(fits(e, f) for e in left) for f in right))


def multiset_equal(inc, i, j):
    """Same endpoints, same number of times, any order."""
    return Counter(inc.boundary[i]) == Counter(inc.boundary[j])


def list_equal(inc, i, j):
    """Lean `approxEq` without the type: the same list, order included."""
    return inc.boundary[i] == inc.boundary[j]


def is_bisimulation(inc, rel):
    return all(inc.types[i] == inc.types[j] and boundary_matched(inc, rel, i, j) for i, j in rel)


def classes(inc, counted=False):
    """The largest bisimulation, as a class number per element. With `counted`
    the number of equal partners must agree as well, which Inc does not ask."""
    colour = {i: 0 for i in inc.types}
    while True:
        seen, new = {}, {}
        for i in inc.types:
            ends = Counter((*e.label, colour[e.i]) for e in inc.boundary[i])
            key = colour[i], inc.types[i], frozenset(ends.items() if counted else ends)
            new[i] = seen.setdefault(key, len(seen))
        if len(seen) == len(set(colour.values())):
            return new
        colour = new


def bisimilar(inc, i, j):
    colour = classes(inc)
    return colour[i] == colour[j]


# --- resonance and the quotient --------------------------------------------
def congruence_failures(inc):
    """Position (1, 2 or 3) -> a resonant triple and a triple that differs only
    there, by a bisimilar element, and is not resonant. Empty means Lean
    `QuotientResonanceCongruent`: bisimilarity is an equivalence, so changing
    three positions at once is the same as changing them one after another."""
    colour, out = classes(inc), {}
    for triple in sorted(inc.resonance, key=repr):
        for place in range(3):
            for other in inc.types:
                swapped = (*triple[:place], other, *triple[place + 1:])
                if colour[other] == colour[triple[place]] and swapped not in inc.resonance:
                    out.setdefault(place + 1, (triple, swapped))
    return out


def respects(inc):
    """Lean `ResonanceRespects` for bisimilarity: a mode of related inputs has a
    related mode. Weaker than congruence."""
    colour, modes = classes(inc), {}
    for i, j in product(inc.types, repeat=2):
        found = {colour[k] for a, b, k in inc.resonance if (a, b) == (i, j)}
        if modes.setdefault((colour[i], colour[j]), found) != found:
            return False
    return True


def saturate(inc):
    """The smallest resonance that contains this one and is congruent."""
    colour = classes(inc)
    held = {tuple(colour[x] for x in triple) for triple in inc.resonance}
    wide = {t for t in product(inc.types, repeat=3) if tuple(colour[x] for x in t) in held}
    return Inc(inc.types, inc.boundary, inc.unit, inc.glue, wide, inc.allow)


# --- RIPO snapshots to Inc and back ----------------------------------------
FRAME_KEYS = {'step', 'ids', 'adjacency', 'handoffs'}


def _whole(weight, scale):
    mult = round(weight * scale)   # Endpoint refuses a negative one
    if mult / scale != weight:
        raise ValueError(f'weight {weight} is not a nonnegative whole number of 1/{scale}')
    return mult


def encode(snapshots, groups, scale=1000, attributes=None):
    """`snapshots` is a ripo.snapshots.v1 value, `groups[t]` the lists of members
    to describe in frame t. Weights become multiplicities in units of 1/scale.
    `attributes` maps an observation id to a word that is to stay observable."""
    if (snapshots['schema'], snapshots['directed'], snapshots['signed'], snapshots['arity']) != (
            'ripo.snapshots.v1', False, False, 2):
        raise ValueError('only undirected, unsigned pairs are encoded')
    if len(groups) != len(snapshots['frames']):
        raise ValueError('one list of groups per frame')
    kind = snapshots['relation_kind'], scale
    history = ('history',)
    boundary = {UNIT: [], history: []}
    for t, (frame, found) in enumerate(zip(snapshots['frames'], groups)):
        ids, a = frame['ids'], frame['adjacency']
        if set(frame) != FRAME_KEYS or len(set(ids)) != len(ids) or len(ids) > 8:
            raise ValueError('unknown field, repeated id or more than eight observations')
        if len(a) != len(ids) or any(len(row) != len(ids) for row in a):
            raise ValueError('adjacency must be square')
        if any(a[x][y] != a[y][x] for x in range(len(ids)) for y in range(x)) or any(
                a[x][x] for x in range(len(ids))):
            raise ValueError('adjacency must be symmetric with a zero diagonal')
        here = ('frame', t)
        boundary[history].append(Endpoint(here, ('step', frame['step'])))
        boundary[here] = [Endpoint(('obs', t, x), 'observes') for x in ids]
        for x, row in zip(ids, a):
            boundary['obs', t, x] = [Endpoint(('obs', t, y), 'contact', 'pos', m)
                                     for y, w in zip(ids, row) if (m := _whole(w, scale))]
            if attributes and x in attributes:
                boundary['obs', t, x].append(Endpoint(UNIT, ('attribute', attributes[x])))
        for n, members in enumerate(found):
            if not members or not set(members) <= set(ids) or len(set(members)) != len(members):
                raise ValueError('a group needs known, distinct members')
            boundary['group', t, n] = [Endpoint(('obs', t, x), 'member') for x in members]
            boundary[here].append(Endpoint(('group', t, n), 'describes'))
        for n, (old, new) in enumerate(frame['handoffs']):
            if not t or old not in snapshots['frames'][t - 1]['ids'] or new not in ids:
                raise ValueError('handoff endpoint absent from adjacent observations')
            boundary['handoff', t, n] = [Endpoint(('obs', t - 1, old), 'before'),
                                         Endpoint(('obs', t, new), 'after')]
            boundary[here].append(Endpoint(('handoff', t, n), 'records'))
    inc = Inc({i: kind for i in boundary}, boundary)
    _add_correspondence(inc, snapshots, groups)
    return with_unit(inc)


def _add_correspondence(inc, snapshots, groups):
    """resonance g h k: k is linked to both g and h by a shared member or a
    recorded handoff (the rule of engine.lineage). A gap closes the guard."""
    frames = snapshots['frames']
    for t in range(len(frames) - 1):
        if frames[t + 1]['step'] - frames[t]['step'] != 1:
            continue
        handed = {tuple(h) for h in frames[t + 1]['handoffs']}
        after = {}
        for m, g in enumerate(groups[t]):
            after[m] = {n for n, k in enumerate(groups[t + 1])
                        if set(g) & set(k) or any(x in g and y in k for x, y in handed)}
        for m, n in product(after, repeat=2):
            pair = ('group', t, m), ('group', t, n)
            modes = [('group', t + 1, k) for k in sorted(after[m] & after[n])]
            inc.allow.add(pair)
            inc.resonance |= {(*pair, k) for k in modes}
            if len(modes) == 1:
                inc.glue[pair] = modes[0]


def decode(inc):
    """The snapshots, groups and attributes that `encode` was given."""
    (kind, scale), = set(inc.types.values())
    frames, groups, attributes = [], [], {}
    for step in inc.boundary['history',]:
        ends = {role: [e.i for e in inc.boundary[step.i] if e.role == role]
                for role in ('observes', 'describes', 'records')}
        rows = []
        for x in ends['observes']:
            row = {e.i: e.mult / scale for e in inc.boundary[x] if e.role == 'contact'}
            rows.append([row.get(y, 0.0) for y in ends['observes']])
            attributes |= {x[-1]: e.role[1] for e in inc.boundary[x] if e.role[0] == 'attribute'}
        frames.append(dict(step=step.role[1], ids=[x[-1] for x in ends['observes']], adjacency=rows,
                           handoffs=[[e.i[-1] for e in inc.boundary[h]] for h in ends['records']]))
        groups.append([[e.i[-1] for e in inc.boundary[g]] for g in ends['describes']])
    return dict(schema='ripo.snapshots.v1', directed=False, signed=False, arity=2,
                relation_kind=kind, frames=frames), groups, attributes
