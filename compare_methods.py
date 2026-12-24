"""Method comparison under docs/PROTOCOL.md (KOTOBA-347).

    python compare_methods.py development      seeds 0..19
    python compare_methods.py holdout          seeds 1000..1099, run once

Methods see counts only. Everything is enumerated over all partitions of eight
nodes; nothing here says how a method behaves on larger graphs.
"""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import json
from pathlib import Path
import platform
import statistics
import sys
import time
import tracemalloc

import numpy as np
from scipy.sparse import csr_matrix
from scipy.special import gammaln

import protocol_models as pm
from engine import groups, kernel, lineage, masks, optimize, partitions

OUT = Path(__file__).parent / 'results' / 'comparison'
METHODS = ('markov', 'modularity', 'sbm', 'one_group')
STATIC = ('stable', 'common_cause', 'open_system', 'bipartite_roles', 'brief_contact', 'no_structure')
TOLERANCE = 1e-10


# --- stochastic block model ------------------------------------------------
@lru_cache(None)
def _block_pairs(n):
    """For every partition: which pairs of nodes belong to which pair of blocks."""
    p = partitions(n)
    x, y = np.triu_indices(n, 1)
    low, high = np.minimum(p[:, x], p[:, y]), np.maximum(p[:, x], p[:, y])
    key = (np.arange(len(p))[:, None] * n * n + low * n + high).ravel()
    used, row, pairs = np.unique(key, return_inverse=True, return_counts=True)
    gather = csr_matrix((np.ones(len(key)), (row, np.tile(np.arange(len(x)), len(p)))), shape=(len(used), len(x)))
    owner = used // (n * n)                              # partition of each block pair
    start = np.flatnonzero(np.r_[True, owner[1:] != owner[:-1]])
    size = (p[:, :, None] == np.arange(n)).sum(1)
    blocks = (size > 0).sum(1)
    prior = (gammaln(n) - gammaln(blocks) - gammaln(n - blocks + 1)      # sizes of the blocks
             + gammaln(n + 1) - gammaln(size + 1).sum(1) + np.log(n)     # which node goes where
             - gammaln(blocks + 1))                                      # blocks have no names here
    return gather, start, pairs, np.diff(np.r_[start, len(used)]), prior


def description_length(events):
    """Poisson block model for counts between different nodes, in nats, for every
    partition. `events` has one row per pair of nodes and one column per data set.

    Send the partition, then the events per pair of blocks, then which pair of
    nodes had each event. Not degree-corrected; no self loops."""
    events = np.asarray(events, float)
    if not np.array_equal(events, np.round(events)) or (events < 0).any():
        raise ValueError('the block model needs whole, nonnegative counts')
    n = round((1 + (1 + 8 * len(events)) ** 0.5) / 2)
    gather, start, pairs, boxes, prior = _block_pairs(n)
    log_factorial = gammaln(np.arange(int(events.sum(0).max()) + 1) + 1)
    m = (gather @ events).astype(int)
    total = events.sum(0)
    where = np.add.reduceat(m * np.log(pairs)[:, None] - log_factorial[m], start, axis=0) + log_factorial[events.astype(int)].sum(0)
    split = gammaln(boxes[:, None] + total) - gammaln(total + 1) - gammaln(boxes)[:, None]
    return where + split + prior[:, None]


def trace_scores(matrices, method, tau):
    """Score of every partition for several graphs, as in engine.optimize."""
    def objective(a):
        d = a.sum(1)
        return kernel(a, tau)[0] if method == 'markov' else a / d.sum() - np.outer(d, d) / d.sum() ** 2
    return _masks(len(matrices[0])) @ np.stack([objective(a).ravel() for a in matrices], 1)


@lru_cache(None)
def _masks(n):
    return masks(n).astype(float)


def pick(scores):
    """Lowest score; ties, and the distance to the next one."""
    best = scores.min()
    tied = scores <= best + TOLERANCE
    return int(np.argmax(tied)), int(tied.sum()), float(scores[~tied].min() - best) if not tied.all() else None


def sbm(a):
    a = np.asarray(a, float)
    if not a.any():
        return dict(labels=list(range(len(a))), ties=None, gap=None, status='no_relational_evidence')
    i, ties, gap = pick(description_length(a[np.triu_indices(len(a), 1)][:, None])[:, 0])
    return dict(labels=partitions(len(a))[i].tolist(), ties=ties, gap=gap, status='tied_optima' if ties > 1 else 'candidate')


def redrawn(method, matrices):
    """Partitions for many redrawn data sets; same choice as run_method. A graph
    with an isolated node takes the slow path, because its node is set apart."""
    if method == 'sbm':
        x, y = np.triu_indices(len(matrices[0]), 1)
        scores = description_length(np.stack([a[x, y] for a in matrices], 1))
        return [partitions(len(matrices[0]))[pick(c)[0]].tolist() for c in scores.T]
    if any((a.sum(1) == 0).any() for a in matrices):
        return [run_method(method, a)['labels'] for a in matrices]
    scores = -trace_scores(matrices, method, pm.PROTOCOL['time']['primary_tau'])
    return [partitions(len(matrices[0]))[pick(c)[0]].tolist() for c in scores.T]


def minimum_over_time(a, tau, points=21):
    """Trace minimised over 0..tau for every partition (grid), and at tau."""
    grid = [masks(len(a)) @ kernel(a, s)[0].ravel() for s in np.linspace(0, tau, points)]
    return np.min(grid, axis=0), grid[-1]


def run_method(name, a, tau=None):
    if name == 'sbm':
        return sbm(a)
    if name == 'one_group':
        return dict(labels=[0] * len(a), ties=1, gap=None, status='control')
    return optimize(a, tau or pm.PROTOCOL['time']['primary_tau'], 'stability' if name == 'markov' else 'modularity')


# --- one synthetic run -----------------------------------------------------
def matrix(ids, counts):
    a = np.zeros((len(ids), len(ids)))
    for (x, y), v in counts.items():
        a[ids.index(x), ids.index(y)] = a[ids.index(y), ids.index(x)] = v or 0
    return a


def nontrivial(found):
    return 1 < len(found) < sum(map(len, found))


def link_errors(found, truth, links, steps, linker):
    """Share of wrong node pairs (x before, y after), against the generating links."""
    wrong, absent, linked, wanted = 0, 0, 0, 0
    for t, real in enumerate(links, 1):
        given = linker(found[t - 1], found[t], steps[t]['handoffs'], t)
        ours = {(x, y) for i, j in given for x in found[t - 1][i] for y in found[t][j]}
        true = {(x, y) for i, j in real for x in truth[t - 1][i] for y in truth[t][j]}
        wrong, absent, linked, wanted = wrong + len(ours - true), absent + len(true - ours), linked + len(ours), wanted + len(true)
    return dict(false=wrong / linked if linked else None, missed=absent / wanted)


def recorded(before, after, handoffs, _):
    return {(l['source'], l['target']) for l in lineage(before, after, handoffs)['links']}


def members_only(before, after, _, __):
    return recorded(before, after, (), None)


def one_run(job):
    scenario, seed, missing, background, window, taus = job
    data = pm.synthetic(scenario, seed, missing, background)
    steps, truth, links = data['steps'], data['truth'], data['links']
    if window > 1:                                   # wider windows: add the counts, only where members stay
        steps = [dict(step=i, ids=steps[i * window]['ids'], handoffs=[], counts={
            k: sum(s['counts'][k] or 0 for s in steps[i * window:(i + 1) * window]) for k in steps[0]['counts']})
            for i in range(len(steps) // window)]
        truth, links = truth[::window], []
    gaps = [any(v is None for v in s['counts'].values()) for s in steps]
    out = {}
    for method in METHODS:
        for tau in (taus if method == 'markov' else (None,)):
            found, rows, ties = [], [], 0
            for s, true in zip(steps, truth):
                r = run_method(method, matrix(s['ids'], s['counts']), tau)
                found.append(groups(s['ids'], r['labels']))
                rows.append(pm.co_membership(found[-1], true))
                ties += r['status'] == 'tied_optima'
            row = dict(adjusted_rand=statistics.mean(r['adjusted_rand'] for r in rows),
                       groups_found=statistics.mean(map(nontrivial, found)), tied=ties / len(steps),
                       refused_if_gaps=statistics.mean(gaps))
            for key in ('precision', 'recall', 'boundary_merged'):
                known = [r[key] for r in rows if r[key] is not None]
                row[key] = statistics.mean(known) if known else None
            if links:
                def lookalike(before, after, _, t):          # control that should fail: same size, similar density
                    dense = [[np.mean([steps[u]['counts'].get(tuple(sorted(p))) or 0 for p in pm._pairs([g])] or [0])
                              for g in part] for u, part in ((t - 1, before), (t, after))]
                    return {(i, j) for i, g in enumerate(before) for j, h in enumerate(after)
                            if len(g) == len(h) and abs(dense[0][i] - dense[1][j]) <= 1.0}
                for name, linker in (('link', recorded), ('link_without_handoffs', members_only), ('lookalike', lookalike)):
                    row.update({f'{name}_{k}': v for k, v in link_errors(found, truth, links, steps, linker).items()})
            out[method if tau is None else f'markov@{tau:g}'] = row
    if scenario in STATIC and window == 1:
        cut, ids = pm.PROTOCOL['split']['train_steps'], steps[0]['ids']
        counts = [s['counts'] for s in steps]
        added = {k: sum(c[k] or 0 for c in counts[:cut]) for k in counts[0]}
        common = pm.log_score([ids], counts[:cut], counts[cut:])
        for method in METHODS:
            name = f"markov@{pm.PROTOCOL['time']['primary_tau']:g}" if method == 'markov' else method
            r = run_method(method, matrix(ids, added))
            found = groups(ids, r['labels'])
            out[name].update(prediction_gain=pm.log_score(found, counts[:cut], counts[cut:]) - common,
                             groups_found_in_sum=nontrivial(found), tied_in_sum=r['status'] == 'tied_optima')
            if missing == background == 0 and method != 'one_group':
                again = [matrix(ids, c) for c in pm.sampling_draws({k: int(v) for k, v in added.items()}, seed)]
                draws = [groups(ids, r) for r in redrawn(method, again)]
                moved = [groups(ids, r) for r in redrawn(method, [matrix(ids, c) for c in pm.weight_draws(added, seed)])] \
                    if method != 'sbm' else None     # the block model needs whole counts
                out[name].update(sampling_agreement=pm.agreement(found, draws),
                                 weight_agreement=pm.agreement(found, moved) if moved else None)
                verdict = pm.decide(r['ties'], out[name]['sampling_agreement'], any(added.values()), 0.0,
                                    out[name]['prediction_gain'], 0.0)       # the noise control is applied to the table
                out[name].update({v: verdict == v for v in ('candidate', 'unresolved', 'rejected')})
    return job, out


def mean(values):
    values = [float(v) for v in values if v is not None]
    return round(statistics.mean(values), 4) if values else None


def study(part, workers=4):
    s, base = pm.PROTOCOL['synthetic'], (pm.PROTOCOL['time']['primary_tau'],)
    settings = [(c, m, b, 1, tuple(pm.PROTOCOL['time']['tau_grid']) if m == b == 0 else base) for c in s['scenarios']
                for m, b in [(0.0, 0.0)] + [(m, 0.0) for m in s['missing_rate'][1:]] + [(0.0, b) for b in s['background_count'][1:]]]
    settings += [(c, 0.0, 0.0, w, base) for c in STATIC for w in pm.PROTOCOL['time']['windows_w'][1:]]
    jobs = [(c, seed, m, b, w, taus) for c, m, b, w, taus in settings for seed in pm.seeds(part)]
    with ProcessPoolExecutor(workers) as pool:
        done = list(pool.map(one_run, jobs, chunksize=8))
    table = []
    for c, m, b, w, _ in settings:
        runs = [out for (jc, _, jm, jb, jw, _), out in done if (jc, jm, jb, jw) == (c, m, b, w)]
        for method in runs[0]:
            keys = dict.fromkeys(k for r in runs for k in r[method])
            table.append(dict(scenario=c, missing=m, background=b, window=w, method=method, runs=len(runs),
                              **{k: mean(r[method].get(k) for r in runs) for k in keys}))
    return pm.check_result(dict(schema='ripo.method-comparison.v1', part=part, protocol_sha256=pm.protocol_digest(),
                                seeds=pm.PROTOCOL['split'][f'{part}_seeds'], cost=cost(), rows=table,
                                not_implemented=dict(
                                    coherent_sets='needs trajectories or a transfer operator; counts between named nodes have neither',
                                    markov_blanket='needs a joint distribution over chosen variables and tests of conditional independence')))


def cost():
    a = matrix(*[pm.synthetic('stable', 0)['steps'][0][k] for k in ('ids', 'counts')])
    out = dict(machine=platform.platform(), processor=platform.machine(), python=platform.python_version(), nodes=8, partitions=4140)
    for name in METHODS[:3]:
        run_method(name, a)                           # tables are built once and left out
        took = []
        for _ in range(50):
            start = time.perf_counter()
            run_method(name, a)
            took.append(time.perf_counter() - start)
        tracemalloc.start()
        run_method(name, a)
        out[name] = dict(median_ms=round(statistics.median(took) * 1000, 3), peak_kib=round(tracemalloc.get_traced_memory()[1] / 1024))
        tracemalloc.stop()
    return out


if __name__ == '__main__':
    part = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f'{part}.json'
    if part == 'holdout' and path.exists():
        sys.exit('the holdout was already run; a new run needs a new protocol version')
    path.write_text(json.dumps(study(part), indent=1) + '\n')
    print(path)
