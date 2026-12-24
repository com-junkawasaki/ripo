"""Tables of docs/COMPARISON.md, made from results/comparison/*.json."""
import json
from pathlib import Path

import protocol_models as pm

HERE = Path(__file__).parent / 'results' / 'comparison'
NAMES = {'markov@1': 'Markov, tau 1', 'modularity': 'Modularity', 'sbm': 'Block model', 'one_group': 'One group (control)'}
STATIC = ('stable', 'common_cause', 'open_system', 'bipartite_roles', 'brief_contact', 'no_structure')


def table(head, rows):
    show = lambda v: '–' if v is None else f'{v:.2f}'.replace('-0.00', '0.00') if isinstance(v, float) else str(v)
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(map(show, r)) + ' |' for r in rows])


def load(part):
    data = json.loads((HERE / f'{part}.json').read_text())
    return data, {(r['scenario'], r['missing'], r['background'], r['window'], r['method']): r for r in data['rows']}


def tables(part='holdout'):
    data, rows = load(part)
    dev = load('development')[1]
    get = lambda s, key, m, miss=0.0, back=0.0, w=1: rows[s, miss, back, w, m].get(key)
    scenarios, main = pm.PROTOCOL['synthetic']['scenarios'], list(NAMES)
    out = {}
    out['membership'] = table(['Scenario', *NAMES.values()], [[f'`{s}`', *(get(s, 'adjusted_rand', m) for m in main)] for s in scenarios])
    out['border'] = table(['Scenario', *list(NAMES.values())[:3]], [[f'`{s}`', *(get(s, 'boundary_merged', m) for m in main[:3])]
                          for s in scenarios if s not in ('no_structure', 'common_cause')])
    out['noise'] = table(['Method', 'One window, development', 'One window, holdout', 'Six windows added, development', 'Six windows added, holdout'],
                         [[NAMES[m], *(x['no_structure', 0.0, 0.0, 1, m][k] for k in ('groups_found', 'groups_found_in_sum') for x in (dev, rows))] for m in main[:3]])
    out['sum'] = table(['Scenario', *(f'{NAMES[m]}: {k}' for m in main[:3] for k in ('gain', 'sampling'))],
                       [[f'`{s}`', *(get(s, k, m) for m in main[:3] for k in ('prediction_gain', 'sampling_agreement'))] for s in STATIC])
    out['robust'] = table(['Scenario', 'Markov: weights', 'Markov: sampling', 'Modularity: weights', 'Modularity: sampling'],
                          [[f'`{s}`', *(get(s, k, m) for m in main[:2] for k in ('weight_agreement', 'sampling_agreement'))] for s in STATIC])
    out['links'] = table(['Scenario', 'Method', 'False', 'Missed', 'Missed, handoffs withheld', 'False, look-alike control'],
                         [[f'`{s}`', NAMES[m], *(get(s, k, m) for k in ('link_false', 'link_missed', 'link_without_handoffs_missed', 'lookalike_false'))]
                          for s in ('stable', 'replacement', 'copy', 'split_merge') for m in main[:3]])
    out['tau'] = table(['Scenario', *(f'tau {t:g}' for t in pm.PROTOCOL['time']['tau_grid'])],
                       [[f'`{s}`', *(get(s, 'adjusted_rand', f'markov@{t:g}') for t in pm.PROTOCOL['time']['tau_grid'])] for s in scenarios])
    out['quality'] = table(['Scenario', 'Method', 'As planned', 'Missing 10%', 'Missing 30%', 'Background 1', 'Background 3', 'w = 2', 'w = 4'],
                           [[f'`{s}`', NAMES[m], get(s, 'adjusted_rand', m), *(get(s, 'adjusted_rand', m, miss=x) for x in (0.1, 0.3)),
                             *(get(s, 'adjusted_rand', m, back=x) for x in (1.0, 3.0)), *(get(s, 'adjusted_rand', m, w=x) for x in (2, 4))]
                            for s in ('stable', 'bipartite_roles') for m in main[:3]])
    limit = pm.PROTOCOL['decisions']['false_group_rate_max']
    def verdict(s, m):
        if dev['no_structure', 0.0, 0.0, 1, m]['groups_found_in_sum'] > limit:
            return 'rejected (noise control)'
        return ' / '.join(f'{100 * get(s, k, m):.0f}' for k in ('candidate', 'unresolved', 'rejected'))
    out['verdicts'] = table(['Scenario', *list(NAMES.values())[:3]], [[f'`{s}`', *(verdict(s, m) for m in main[:3])] for s in STATIC])
    c = data['cost']
    out['cost'] = table(['Method', 'Median time, ms', 'Peak memory, KiB'], [[NAMES[m], f"{c[k]['median_ms']}", f"{c[k]['peak_kib']}"]
                        for m, k in zip(main, ('markov', 'modularity', 'sbm'))])
    return out


if __name__ == '__main__':
    import sys
    for name, text in tables(*sys.argv[1:]).items():
        print(f'\n## {name}\n{text}')
