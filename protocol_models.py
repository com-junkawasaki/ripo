"""Study protocol for RIPO (docs/PROTOCOL.md). Standard library only.

The fixed values live in research/protocol/protocol.v1.json. This module reads
them, checks observations and manifests against them, builds windows, records
what a projection loses, generates synthetic counts and scores a partition.
It runs no extraction method and ranks none.
"""
from collections import Counter
import hashlib
import json
from itertools import combinations
import math
from pathlib import Path
import random

PATH = Path(__file__).parent / 'research' / 'protocol' / 'protocol.v1.json'
PROTOCOL = json.loads(PATH.read_text())


def protocol_digest(protocol=PROTOCOL):
    return hashlib.sha256(json.dumps(protocol, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


# --- observations ----------------------------------------------------------
def _finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def check_observation(o):
    """One record of an n-ary relation. Roles and direction are kept."""
    fields = set(PROTOCOL['observation_fields'])
    kind = PROTOCOL['relation_types'].get(o.get('relation_type'))
    if kind is None:
        raise ValueError('unknown relation type')
    if set(o) != fields | set(kind['needs']):
        raise ValueError('observation fields do not match its relation type')
    source = o['source']
    if not isinstance(source, dict) or not all(source.get(k) for k in ('instrument', 'record')):
        raise ValueError('source needs an instrument and the record that it came from')
    if any(not o[k] for k in ('id', 'data_version', *kind['needs'])):
        raise ValueError('empty identifier, data version or required basis')
    people = o['participants']
    if len(people) < 2 or any(set(p) != {'ref', 'role'} or not p['ref'] or not p['role'] for p in people):
        raise ValueError('at least two participants, each with ref and role')
    if len({p['ref'] for p in people}) != len(people):
        raise ValueError('a participant is listed twice')
    if type(o['directed']) is not bool:
        raise ValueError('directed must be stated')
    if not all(_finite(o[k]) for k in ('value', 'valid_from', 'valid_to', 'recorded_at')):
        raise ValueError('finite numbers required')
    if o['valid_to'] <= o['valid_from'] or o['recorded_at'] < o['valid_to']:
        raise ValueError('valid time must be a nonempty interval that ends before recording')
    unit = o['unit']
    if not unit or (kind['unit'] != 'required' and unit != kind['unit']):
        raise ValueError('unit does not fit the relation type')
    return o


def hyperedges(observations):
    """Lossless view: type, direction, sign, value and every role stay."""
    return [dict(id=o['id'], type=o['relation_type'], directed=o['directed'], value=o['value'], unit=o['unit'],
                 roles=tuple(sorted((p['role'], p['ref']) for p in o['participants']))) for o in map(check_observation, observations)]


def projection_loss(observations):
    """What ripo.snapshots.v1 cannot carry. Empty means nothing is lost."""
    loss = {}
    for o in map(check_observation, observations):
        roles = [p['role'] for p in o['participants']]
        for name, lost in (('arity', len(roles) > 2), ('direction', o['directed']), ('sign', o['value'] < 0),
                           ('roles', len(set(roles)) > 1)):
            if lost:
                loss.setdefault(name, []).append(o['id'])
    return loss


def clique_pairs(observations):
    """The lossy projection, only here to show that different inputs collide."""
    return Counter(frozenset(pair) for o in observations
                   for pair in combinations(sorted(p['ref'] for p in o['participants']), 2))


def snapshots(observations, w, observed_steps, refs):
    """Windows of ripo.snapshots.v1. Refuses instead of projecting.

    `observed_steps` lists the windows in which someone looked. A window that is
    not listed is left out, so that "not observed" never becomes a zero.
    `refs` lists the watched referents, so a silent one stays visible."""
    if w not in PROTOCOL['time']['windows_w']:
        raise ValueError('window was not fixed in the protocol')
    if not observations:
        raise ValueError('no observations: abstain')
    loss = projection_loss(observations)
    if loss:
        raise ValueError(f'unsupported relation, not projected: {sorted(loss)}')
    kinds = {(o['relation_type'], o['unit'], o['data_version']) for o in observations}
    if len(kinds) != 1:
        raise ValueError('one relation type, unit and data version per study')
    kind = next(iter(kinds))[0]
    rule = PROTOCOL['relation_types'][kind]
    if rule['extraction'] != 'allowed':
        raise ValueError(f'{kind} is not an input for extraction')
    if len({o['id'] for o in observations}) != len(observations):
        raise ValueError('observation listed twice')
    refs, cells = sorted(set(refs)), {}
    for o in observations:
        step = math.floor(o['valid_from'] / w)
        if o['valid_to'] > (step + 1) * w:
            raise ValueError('observation crosses a window edge')
        if step not in observed_steps:
            raise ValueError('observation in a window that is not marked as observed')
        pair = frozenset(p['ref'] for p in o['participants'])
        if not pair <= set(refs):
            raise ValueError('participant is not on the watch list')
        cells.setdefault((step, pair), []).append(o['value'])
    if rule['within_window'] == 'single_value' and any(len(v) > 1 for v in cells.values()):
        raise ValueError('several values in one window have no fixed rule')
    frames = [dict(step=s, ids=refs, handoffs=[], adjacency=[
        [0 if a == b else math.fsum(cells.get((s, frozenset((a, b))), ())) for b in refs] for a in refs])
        for s in sorted(set(observed_steps))]
    return dict(schema='ripo.snapshots.v1', directed=False, signed=False, arity=2, relation_kind=kind, frames=frames)


# --- data manifest ---------------------------------------------------------
MANIFEST = {'schema', 'protocol_sha256', 'dataset', 'data_version', 'sha256', 'origin', 'license', 'permitted_use',
            'consent', 'instrument', 'ground_truth', 'missing', 'split'}


def check_manifest(m):
    if set(m) != MANIFEST or m['schema'] != 'ripo.study-input.v1':
        raise ValueError('manifest fields do not match ripo.study-input.v1')
    if m['protocol_sha256'] != protocol_digest():
        raise ValueError('manifest was written for another protocol')
    if len(m['sha256']) != 64 or not set(m['sha256']) <= set('0123456789abcdef'):
        raise ValueError('content digest required')
    if m['origin'] not in ('synthetic', 'measured') or m['split'] not in ('development', 'holdout'):
        raise ValueError('origin or split unknown')
    if not all(m[k] for k in ('dataset', 'data_version', 'license', 'permitted_use', 'instrument', 'missing')):
        raise ValueError('licence, permitted use, instrument and missing data must be stated')
    if m['origin'] == 'measured' and m['consent'] not in ('obtained', 'not_about_people'):
        raise ValueError('measured data need consent, or a statement that they are not about people')
    if set(m['ground_truth']) != {'kind', 'limits'} or not all(m['ground_truth'].values()):
        raise ValueError('ground truth needs a kind and its limits; "none" is a kind')
    return m


# --- synthetic counts ------------------------------------------------------
def seeds(part):
    first, last = PROTOCOL['split'][f'{part}_seeds']
    return range(first, last + 1)


def _poisson(rng, mean):
    limit, k, p = math.exp(-mean), 0, rng.random()
    while p > limit:
        k, p = k + 1, p * rng.random()
    return k


def synthetic(scenario, seed, missing=0.0, background=0.0):
    """Counts plus the groups and links that generated them.

    `rates` is known only to the evaluator; a method receives `steps` alone."""
    s = PROTOCOL['synthetic']
    if scenario not in s['scenarios'] or missing not in s['missing_rate'] or background not in s['background_count']:
        raise ValueError('scenario or level was not fixed in the protocol')
    rng = random.Random(f'{PROTOCOL["version"]}/{scenario}/{seed}/{missing}/{background}')
    inside, between = s['expected_count_inside'], s['expected_count_between']
    first, second = [f'a{i}' for i in range(4)], [f'b{i}' for i in range(4)]
    steps, truth, links = [], [], []
    for t in range(s['steps']):
        late = t >= 4
        groups, handoffs = [first, second], []
        if scenario == 'replacement' and late:
            groups = [[f'r{i}' for i in range(4)], second]
            handoffs = [[f'a{i}', f'r{i}'] for i in range(4)] if t == 4 else []
        if scenario == 'copy' and late:
            groups = [first, [f'c{i}' for i in range(4)]]
        if scenario == 'split_merge' and t in (3, 4):
            groups = [first[:2], first[2:], second[:2], second[2:]]
        ids = sorted(sum(groups, []))
        if scenario in ('no_structure', 'common_cause'):
            groups = [ids]
        of = {ref: i for i, g in enumerate(groups) for ref in g}
        counts = {}
        shared = rng.choice((0.5, 1.5)) if scenario == 'common_cause' else 1.0
        for a, b in combinations(ids, 2):
            together = of[a] == of[b]
            rate = inside if together else between
            if scenario in ('no_structure', 'common_cause'):
                rate = (inside + between) / 2 * shared
            if scenario == 'open_system' and not together:
                rate = inside * 1.5
            if scenario == 'bipartite_roles':
                rate = between if together else inside
            if scenario == 'brief_contact' and {a, b} == {'a0', 'b0'} and t == 4:
                rate = inside * 3
            value = _poisson(rng, rate + background)
            counts[(a, b)] = None if rng.random() < missing else value
        steps.append(dict(step=t, ids=ids, counts=counts, handoffs=handoffs))
        truth.append([sorted(g) for g in groups])
        if t:
            handed = {tuple(h) for h in handoffs}
            links.append({(i, j) for i, g in enumerate(truth[t - 1]) for j, h in enumerate(truth[t])
                          if set(g) & set(h) or any((x, y) in handed for x in g for y in h)})
    return dict(scenario=scenario, seed=seed, steps=steps, truth=truth, links=links)


# --- scores ----------------------------------------------------------------
def _pairs(groups):
    return {frozenset(p) for g in groups for p in combinations(sorted(g), 2)}


def co_membership(found, truth):
    """Pair precision and recall, adjusted Rand index, share of merged boundary pairs."""
    refs = sorted(sum(map(list, truth), []))
    if sorted(sum(map(list, found), [])) != refs:
        raise ValueError('both partitions must cover the same referents once')
    a, b, total = _pairs(found), _pairs(truth), math.comb(len(refs), 2)
    both, across = len(a & b), total - len(b)
    expected, highest = len(a) * len(b) / total, (len(a) + len(b)) / 2
    return dict(precision=both / len(a) if a else None, recall=both / len(b) if b else None,
                adjusted_rand=1.0 if a == b else (both - expected) / (highest - expected),
                boundary_merged=len(a - b) / across if across else None)


def lineage_errors(found, truth):
    """`found` maps (before, after) to supported / not_supported / unresolved."""
    supported = {k for k, v in found.items() if v == 'supported'}
    unresolved = {k for k, v in found.items() if v == 'unresolved'}
    return dict(false_links=len(supported - truth), missed_links=len(truth - supported - unresolved),
                unresolved=len(unresolved))


def log_score(groups, train, test):
    """Mean Poisson log score on held-out steps. One rate per pair of blocks,
    learned from `train` with half a count added so that no rate is zero."""
    of = {ref: i for i, g in enumerate(groups) for ref in g}
    total, seen = Counter(), Counter()
    for counts in train:
        for (a, b), value in counts.items():
            if value is not None:
                key = tuple(sorted((of[a], of[b])))
                total[key] += value
                seen[key] += 1
    scores = []
    for counts in test:
        for (a, b), value in counts.items():
            if value is not None:
                key = tuple(sorted((of[a], of[b])))
                rate = (total[key] + 0.5) / (seen[key] + 1)
                scores.append(value * math.log(rate) - rate - math.lgamma(value + 1))
    if not scores:
        raise ValueError('no held-out observation')
    return math.fsum(scores) / len(scores)


# --- three uncertainties ---------------------------------------------------
def agreement(partition, others):
    """Smallest share of draws in which a pair keeps its relation."""
    refs, base = sorted(sum(map(list, partition), [])), _pairs(partition)
    drawn = [_pairs(p) for p in others]
    return min(sum((frozenset(p) in d) == (frozenset(p) in base) for d in drawn) / len(drawn)
               for p in combinations(refs, 2))


def weight_draws(counts, seed, draws=PROTOCOL['uncertainty']['draws']):
    rng = random.Random(seed)
    return [{k: v * rng.uniform(0.95, 1.05) for k, v in counts.items()} for _ in range(draws)]


def sampling_draws(counts, seed, draws=PROTOCOL['uncertainty']['draws']):
    """Every counted event is drawn again with replacement."""
    rng, keys = random.Random(seed), sorted(counts)
    n = sum(counts.values())
    out = []
    for _ in range(draws):
        c = Counter(rng.choices(keys, [counts[k] for k in keys], k=n))
        out.append({k: c[k] for k in keys})
    return out


def calibration(cases):
    """Brier score over (stated probability, what happened); None without cases."""
    return None if not cases else math.fsum((p - int(y)) ** 2 for p, y in cases) / len(cases)


# --- decision --------------------------------------------------------------
def decide(ties, sampling_agreement, observed, false_group_rate, score, common_rate_score):
    d = PROTOCOL['decisions']
    if false_group_rate > d['false_group_rate_max'] or score is not None and score < common_rate_score:
        return 'rejected'
    if not observed or ties != 1 or sampling_agreement is None or sampling_agreement < d['sampling_agreement_min']:
        return 'unresolved'
    return 'candidate'


def check_result(result):
    """A result reports each metric under its own name and no total."""
    names, stack = set(), [result]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            names |= set(x)
            stack += x.values()
        elif isinstance(x, (list, tuple)):
            stack += x
    bad = names & set(PROTOCOL['forbidden_result_fields'])
    if bad:
        raise ValueError(f'no single score of existence: {sorted(bad)}')
    if result.get('protocol_sha256') != protocol_digest():
        raise ValueError('result does not name this protocol')
    return result
