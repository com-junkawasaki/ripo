"""Finite models and countermodels for docs/CORE.md (RIPO core, draft 1).

Standard library only. Each public function is one definition of the core.
Nothing here decides what exists: a referent is an element that the author of a
model puts in it, and no function returns "these two referents are the same".
"""
from dataclasses import dataclass, field
from hashlib import sha256
from itertools import product
import json

SUPPORTED, NOT_SUPPORTED, UNRESOLVED = 'supported', 'not_supported', 'unresolved'


# --- information -----------------------------------------------------------
@dataclass(frozen=True)
class Description:
    """A description: content about one referent, valid at one instant."""
    content: object
    about: str
    at: int
    carriers: tuple = ()   # physical things that hold it now
    readers: tuple = ()    # who can use it, for what


def aspects(d):
    """The three ways to look at information. Any subset can hold together."""
    return {name for name, holds in (
        ('formal', d.content is not None),
        ('realized', bool(d.carriers)),
        ('meaningful', bool(d.readers))) if holds}


# --- sameness --------------------------------------------------------------
def canonical_json(content):
    return json.dumps(content, sort_keys=True, separators=(',', ':')).encode()


def content_equal(a, b, codec=canonical_json):
    """Same bytes under one named codec."""
    return sha256(codec(a.content)).digest() == sha256(codec(b.content)).digest()


def observationally_equal(p, q, observations):
    """No observation in this list tells p and q apart."""
    return all(look(p) == look(q) for look in observations)


# --- persistence under a policy --------------------------------------------
@dataclass(frozen=True)
class Policy:
    """When may we say "it goes on"? Every field is a choice, none is a default
    of nature."""
    name: str
    min_overlap: float           # shared members / members of the smaller side
    accept_handoff: bool
    max_gap: int                 # steps between two usable observations
    branching: str               # 'all' | 'refuse'
    compare: str = 'chain'       # 'chain': step by step; 'direct': ends only


@dataclass
class History:
    """frames[t] maps a referent to its observed members; None is a missing
    observation. handoffs holds (t0, referent, t1, referent) records."""
    frames: list
    handoffs: set = field(default_factory=set)

    def observed(self):
        return [t for t, frame in enumerate(self.frames) if frame is not None]


def _linked(h, policy, t0, p, t1, q):
    left, right = set(h.frames[t0][p]), set(h.frames[t1][q])
    shared = len(left & right) / min(len(left), len(right)) if left and right else 0
    return (shared > 0 and shared >= policy.min_overlap
            or policy.accept_handoff and (t0, p, t1, q) in h.handoffs)


def continues(h, policy, t0, p, t1, q):
    """Does p at t0 go on as q at t1 under this policy? Three answers: a gap or
    a refused branch is `unresolved`, never "no" and never a silent "yes"."""
    if t0 >= t1:
        raise ValueError('continues needs t0 < t1')
    if h.frames[t0] is None or h.frames[t1] is None:
        return UNRESOLVED
    steps = [t0, t1] if policy.compare == 'direct' else [t for t in h.observed() if t0 <= t <= t1]
    if any(b - a > policy.max_gap for a, b in zip(steps, steps[1:])):
        return UNRESOLVED
    reached, branched = {p}, False
    for a, b in zip(steps, steps[1:]):
        after = {x: {y for y in h.frames[b] if _linked(h, policy, a, x, b, y)} for x in h.frames[a]}
        nxt = set().union(*(after[x] for x in reached))
        incoming = {y: sum(y in ys for ys in after.values()) for y in nxt}
        branched |= any(len(after[x]) > 1 for x in reached) or any(n > 1 for n in incoming.values())
        reached = nxt
    if q not in reached:
        return NOT_SUPPORTED
    return UNRESOLVED if branched and policy.branching == 'refuse' else SUPPORTED


# The rule that engine.lineage has applied since 0.2, written as a policy.
PROFILE_0_2 = Policy('ripo-0.2', min_overlap=0.0, accept_handoff=True, max_gap=1, branching='all')


# --- claims ----------------------------------------------------------------
def assess(claim, evidence, required):
    """A verdict about support. `evidence` holds (kind, claim, for_or_against).
    It never says that the claim is true."""
    votes = {(kind, side) for kind, about, side in evidence if about == claim}
    if any(side == 'against' for _, side in votes):
        return NOT_SUPPORTED
    return SUPPORTED if required <= {kind for kind, _ in votes} else UNRESOLVED


# --- boundaries ------------------------------------------------------------
def separates(joint, inside, blanket, outside):
    """Statistical separation: inside and outside are independent given blanket.
    `joint` maps tuples of 0/1 to probabilities; the rest are positions."""
    def mass(fixed):
        return sum(p for x, p in joint.items() if all(x[i] == v for i, v in fixed.items()))
    for b, i, o in product(*(product((0, 1), repeat=len(s)) for s in (blanket, inside, outside))):
        fb, fi, fo = dict(zip(blanket, b)), dict(zip(inside, i)), dict(zip(outside, o))
        if abs(mass({**fb, **fi, **fo}) * mass(fb) - mass({**fb, **fi}) * mass({**fb, **fo})) > 1e-12:
            return False
    return True


def crossing(edges, members):
    """Interface: the contacts between members and the rest."""
    return {e for e in edges if len(set(e) & set(members)) == 1}


def contour(layout, members):
    """Display: the box around members in one drawing."""
    xs, ys = zip(*(layout[m] for m in sorted(members)))
    return min(xs), min(ys), max(xs), max(ys)
