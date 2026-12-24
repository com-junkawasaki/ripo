"""Matched interventions on small known systems, for docs/CAUSAL.md.

Every system is simulated from known equations. A verdict is about the system
that was simulated, not about living things.
"""
import argparse
from collections import Counter
from itertools import product
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).parent
PROTOCOL = json.loads((ROOT / 'research/causal/protocol.v1.json').read_text())
A, B, ENV, CONTROL = range(4)       # members a and b, supply e, bystander c
NAMES = ('a', 'b', 'environment', 'control')
P = PROTOCOL['parameters']


def production(x, supply):
    """What one member makes for the other. Without the other there is none."""
    return 0.125 * supply * 4 * x * x / (1 + 4 * x * x)


def step(system, s, z, z_late):
    """One step without noise. `s` has a row for each of a, b, e, c. `z` is the
    latent common cause, `z_late` the same cause five steps earlier."""
    a, b, e, c = s
    da, db = production(b, e) - 0.1 * a, production(a, e) - 0.1 * b
    if system == 'supplied':
        da, db = 0.1 * (e - a), 0.1 * (e - b)
    elif system == 'common_cause':
        da, db = 0.5 * (1 + z - a), 0.5 * (1 + z_late - b)
    elif system == 'resident':
        da, db = -0.0005 * a, -0.0005 * b
    elif system == 'one_way':
        da = 0.1 * (e - a)
    elif system == 'open_mutual':
        da, db = da + 0.1 * (e - a), db + 0.1 * (e - b)
    elif system == 'confounded_mutual':
        da, db = da + 0.05 * z, db + 0.05 * z_late
    elif system not in ('mutual', 'starved_mutual'):
        raise ValueError(system)
    level = 0.5 if system == 'starved_mutual' else 1.0
    return np.array([a + da, b + db, e + 0.5 * (level - e), c + 0.5 * (1 - c)])


def simulate(system, reps, rng, hold=None, noise=None, steps=None, pulse=None):
    """Runs `reps` copies. `hold` = (rows, delta, from, until): in that span the
    rows stay at their own mean before it, minus delta, or at 0 if delta is None.
    `pulse` = (rows, delta, at) subtracts delta once. Returns steps x 4 x reps."""
    noise = P['noise'] if noise is None else noise
    steps = P['steps'] if steps is None else steps
    s = np.ones((4, reps))
    z = np.zeros((steps + 5, reps))
    drive = rng.normal(size=(steps + 5, reps)) * (P['latent_noise'] if noise else 0)
    for t in range(1, steps + 5):
        z[t] = 0.9 * z[t - 1] + drive[t]
    shocks = rng.normal(size=(steps, 4, reps)) * noise
    if system == 'resident':
        shocks[:, :2] *= 0.1            # what hardly exchanges is hardly disturbed
    out = np.empty((steps, 4, reps))
    for t in range(steps):
        s = np.maximum(step(system, s, z[t + 5], z[t]) + shocks[t], 0)
        if pulse and t == pulse[2]:
            s[list(pulse[0])] = np.maximum(s[list(pulse[0])] - pulse[1], 0)
        if hold and hold[2] <= t < hold[3]:
            rows = list(hold[0])
            s[rows] = 0 if hold[1] is None else np.maximum(
                out[hold[2] - P['baseline']:hold[2], rows].mean(0) - hold[1], 0)
        out[t] = s
    return out


# --- one study -------------------------------------------------------------
def difference(x, y):
    """Mean difference with a 95% interval for two independent groups."""
    d = x.mean() - y.mean()
    half = 1.96 * np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
    return float(d), float(d - half), float(d + half)


def judge(low, high):
    """supported, absent or unresolved, against the margin fixed beforehand."""
    m = P['margin']
    return 'supported' if low > m else 'absent' if -m < low and high < m else 'unresolved'


def study(system, reps, rng, noise=None):
    """The arms of the protocol and a verdict. No arm sees the equations."""
    start, stop, delta = P['hold_from'], P['hold_until'], P['delta']
    read = slice(stop - P['window'], stop)
    observed = simulate(system, reps, rng, noise=noise)
    effects = {}
    for source, target in ((A, B), (B, A), (ENV, A), (ENV, B), (CONTROL, A), (CONTROL, B)):
        # Both arms hold the same variable for the same time; only the level differs.
        same, lower = (simulate(system, reps, rng, ((source,), d, start, stop), noise, stop)[read, target].mean(0)
                       for d in (0.0, delta))
        d, low, high = (v / delta for v in difference(same, lower))
        effects[f'{NAMES[source]}->{NAMES[target]}'] = dict(effect=d, low=low, high=high, verdict=judge(low, high))
    gone = simulate(system, reps, rng, ((A, B), None, start, stop), noise)
    level = observed[-P['window']:, :2].mean((0, 1))
    back = gone[-P['window']:, :2].mean((0, 1))
    return dict(effects=effects, held=float((level > P['held']).mean()),
                comeback=float((back > P['held']).mean()),
                verdict=verdict({k: v['verdict'] for k, v in effects.items()},
                                (level > P['held']).mean(), (back > P['held']).mean()),
                observational=observational(observed))


def verdict(effect, held, comeback):
    control = {effect['control->a'], effect['control->b']}
    if 'supported' in control:
        return 'invalid_control'
    if held <= 0.1:
        return 'not_held'
    if held < 0.9 or 0.1 < comeback < 0.9 or 'unresolved' in control:
        return 'unresolved'
    pair = {effect['a->b'], effect['b->a']}
    if 'unresolved' in pair:
        return 'unresolved'
    returns = comeback >= 0.9
    if pair == {'supported'}:
        return 'mutual_and_supplied' if returns else 'mutual'
    if pair == {'supported', 'absent'}:
        return 'one_way'
    return 'supplied_from_outside' if returns else 'resident'


def observational(runs):
    """Two rules that only watch. Correlation of a and b, and whether the past of
    a helps to predict b beyond the past of b (linear, the idea behind transfer
    entropy). Both are controls, not evidence of a cause."""
    a, b = (runs[P['baseline']:, i].T for i in (A, B))
    dense = np.mean([np.corrcoef(x, y)[0, 1] for x, y in zip(a, b)]) > 0.5

    def helps(x, y):
        """Share of runs in which x adds to the prediction of y (|t| > 1.96)."""
        hits = 0
        for past, own in zip(x, y):
            design = np.column_stack([np.ones(len(own) - 1), own[:-1], past[:-1]])
            beta, *_ = np.linalg.lstsq(design, own[1:], rcond=None)
            rest = own[1:] - design @ beta
            cov = np.linalg.inv(design.T @ design) * (rest @ rest) / (len(rest) - 3)
            hits += abs(beta[2]) > 1.96 * np.sqrt(cov[2, 2])
        return hits / len(x)
    return dict(dense=bool(dense), a_predicts_b=bool(helps(a, b) > 0.5),
                b_predicts_a=bool(helps(b, a) > 0.5))


# --- known answers ---------------------------------------------------------
TRUTH = {name: s['truth'] for name, s in PROTOCOL['systems'].items()}


def recovery_curve(system='mutual', sizes=tuple(i / 20 for i in range(20))):
    """Noise-free level long after both members lose `size` at one moment."""
    rng = np.random.default_rng(0)
    return [(q, round(float(simulate(system, 1, rng, noise=0, steps=1500,
                                     pulse=((A, B), q, 10))[-1, A, 0]), 6)) for q in sizes]


def toy_removals():
    """The 2-variable model of engine.py, x' = .45x + .45y + .1, with cuts of
    unequal and of equal size. `removed` is in units per step at the start."""
    def rest(own=0.45, cross=0.45, drive=0.1):
        return drive / (1 - own - cross)
    return [dict(cut='all of the link', removed=0.45, rest=rest(cross=0)),
            dict(cut='all of the input', removed=0.1, rest=rest(drive=0)),
            dict(cut='0.1 taken from the link, as a fixed amount', removed=0.1, rest=rest(drive=0.1 - 0.1)),
            dict(cut='0.1 taken from the link, as a weaker link', removed=0.1, rest=rest(cross=0.35)),
            dict(cut='0.05 of the link, as a fixed amount', removed=0.05, rest=rest(drive=0.05)),
            dict(cut='0.05 of the input', removed=0.05, rest=rest(drive=0.05))]


def cell(args):
    """Many independent studies of one system, one size and one noise level."""
    plan, system, reps, noise = args
    got = [study(system, reps, np.random.default_rng([seed, reps, round(noise * 1000)]), noise)
           for seed in range(plan['first_seed'], plan['first_seed'] + plan['studies'])]

    def mean(values):
        return round(float(np.mean(values)), 6)
    return f'{system}|{reps}|{noise}', dict(
        truth=TRUTH[system], verdicts=dict(Counter(g['verdict'] for g in got).most_common()),
        observational={k: sum(g['observational'][k] for g in got) for k in got[0]['observational']},
        effects={k: dict(mean=mean([g['effects'][k]['effect'] for g in got]),
                         sd=round(float(np.std([g['effects'][k]['effect'] for g in got])), 6),
                         verdicts=dict(Counter(g['effects'][k]['verdict'] for g in got).most_common()))
                 for k in got[0]['effects']},
        held=mean([g['held'] for g in got]), comeback=mean([g['comeback'] for g in got]))


def run(name, workers=6):
    plan = PROTOCOL['runs'][name]
    todo = [(plan, *c) for c in product(PROTOCOL['systems'], plan['replicates'], plan['noise'])]
    with Pool(workers) as pool:
        cells = dict(pool.map(cell, todo, chunksize=1))
    return dict(protocol=PROTOCOL['version'], run=name, plan=plan, cells=cells,
                recovery=recovery_curve(), toy=toy_removals())


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('run', choices=PROTOCOL['runs'])
    name = args.parse_args().run
    target = ROOT / f'results/causal/{name}.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(run(name), indent=1) + '\n')
    print(target)
