# Comparing extraction methods on synthetic data

This is the comparison planned in [PROTOCOL.md](PROTOCOL.md), version 1.0.0. The code and the development runs (seeds 0 to 19) were committed first. The holdout (seeds 1000 to 1099, 100 runs per setting) was then run once. All tables below are from the holdout and are made by [`report_comparison.py`](../report_comparison.py).

## 1. Result in short

1. **No method works in every case.** Which one is right depends on what counts as a group.
2. **The Markov method used by RIPO today finds groups in noise.** In a single window without any structure it reports groups in 74% of the cases. By the rule of the protocol it is rejected for single windows. With six windows added it is no longer fooled in this way, but it then separates all eight nodes.
3. **It cannot see roles.** When contacts run only between two roles, Markov and modularity do worse than chance. The block model finds the roles.
4. **An open system defeats all three.** When a group exchanges more with its surroundings than inside, no method recovers it.
5. **Looking alike is not lineage.** A control that links groups by size and density is wrong in about half of its links.

These are statements about eight nodes, made-up counts and these three programs. They are not about individuals, life or consciousness.

## 2. Methods

| Method | What it looks for | Status |
|---|---|---|
| Markov, fixed tau | Groups in which a random walker stays | Run; `engine.optimize`, unchanged |
| Modularity | More contacts inside than the degrees suggest | Run; a second structural method, not a block model |
| Block model | Blocks that have the same rate of contact with each other block | Run; new, Poisson counts, not degree-corrected |
| One group | Nothing | Control |
| Coherent sets | Sets that move together | **Not implemented**: needs trajectories or a transfer operator. Counts between named nodes have neither |
| Markov blanket | Variables that separate inside from outside | **Not implemented**: needs a joint distribution and tests of conditional independence |

Three things to know when reading the tables:

- **Home advantage.** The synthetic data are Poisson counts with one rate per pair of blocks. The block model assumes exactly this. On real data it would lose some of its lead.
- **A changed plan.** A degree-corrected block model was tried first, on a development seed. It allows contacts of a node with itself, which these data never have, and with eight nodes this made it separate everything. It was replaced before the holdout.
- **Fixed tau and minimum over time.** The other form of the Markov objective takes the lowest value between 0 and tau. For undirected graphs in continuous time the value only falls, so both forms agree. A test checks this on a grid of 21 times for five random graphs. It need not hold for directed graphs or discrete steps.

All 4,140 partitions of eight nodes are enumerated, so each optimum is exact for its objective. Nothing here is an approximation for larger graphs. A second program with plain loops gives the same optimum and the same gap for five nodes. On the complete graph the Markov method separates all eight nodes, without a tie, and one single group always scores 0.

## 3. Who belongs together, one window at a time

Adjusted Rand index against the generating groups: 1 is right, 0 is chance, below 0 is worse than chance.

| Scenario | Markov, tau 1 | Modularity | Block model | One group (control) |
|---|---|---|---|---|
| `stable` | 0.96 | 1.00 | 0.98 | 0.00 |
| `replacement` | 0.95 | 1.00 | 0.98 | 0.00 |
| `copy` | 0.95 | 1.00 | 0.98 | 0.00 |
| `split_merge` | 0.96 | 0.96 | 0.87 | 0.00 |
| `common_cause` | 0.00 | 0.06 | 0.95 | 1.00 |
| `open_system` | -0.02 | -0.10 | 0.06 | 0.00 |
| `bipartite_roles` | -0.19 | -0.18 | 0.99 | 0.00 |
| `brief_contact` | 0.90 | 0.98 | 0.92 | 0.00 |
| `no_structure` | 0.00 | 0.02 | 0.98 | 1.00 |

In `common_cause` and `no_structure` the right answer is one group, so the control scores 1.

Share of node pairs across a generated border that are put together:

| Scenario | Markov, tau 1 | Modularity | Block model |
|---|---|---|---|
| `stable` | 0.00 | 0.00 | 0.00 |
| `replacement` | 0.00 | 0.00 | 0.00 |
| `copy` | 0.00 | 0.00 | 0.00 |
| `split_merge` | 0.00 | 0.02 | 0.00 |
| `open_system` | 0.02 | 0.61 | 0.93 |
| `bipartite_roles` | 0.17 | 0.44 | 0.00 |
| `brief_contact` | 0.00 | 0.00 | 0.00 |

A 0 can also mean that a method puts nobody together. Read this table with the one above.

Share of runs in which a method finds groups although there are none (the limit is 0.05):

| Method | One window, development | One window, holdout | Six windows added, development | Six windows added, holdout |
|---|---|---|---|---|
| Markov, tau 1 | 0.76 | 0.74 | 0.00 | 0.00 |
| Modularity | 0.99 | 0.98 | 0.00 | 0.01 |
| Block model | 0.02 | 0.02 | 0.05 | 0.00 |

"Finds groups" leaves out "all together" and "all apart". The 0.00 for Markov with six windows is "all apart" in every run, which is not the right answer either.

## 4. Resolution, windows, missing data and noise

Markov at five resolutions (adjusted Rand index):

| Scenario | tau 0.1 | tau 0.3 | tau 1 | tau 3 | tau 10 |
|---|---|---|---|---|---|
| `stable` | 0.00 | 0.01 | 0.96 | 1.00 | 1.00 |
| `replacement` | 0.00 | 0.01 | 0.95 | 1.00 | 1.00 |
| `copy` | 0.00 | 0.01 | 0.95 | 1.00 | 1.00 |
| `split_merge` | 0.00 | 0.22 | 0.96 | 0.93 | 0.85 |
| `common_cause` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| `open_system` | 0.00 | 0.00 | -0.02 | -0.16 | -0.13 |
| `bipartite_roles` | 0.00 | 0.00 | -0.19 | -0.23 | -0.14 |
| `brief_contact` | 0.00 | 0.02 | 0.90 | 0.99 | 1.00 |
| `no_structure` | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

At tau 0.3 and below, nearly every node is alone. At tau 10 the split into four pairs starts to blur. No value of tau helps with roles, an open system or noise.

| Scenario | Method | As planned | Missing 10% | Missing 30% | Background 1 | Background 3 | w = 2 | w = 4 |
|---|---|---|---|---|---|---|---|---|
| `stable` | Markov, tau 1 | 0.96 | 0.87 | 0.65 | 0.63 | 0.24 | 1.00 | 1.00 |
| `stable` | Modularity | 1.00 | 0.99 | 0.86 | 1.00 | 1.00 | 1.00 | 1.00 |
| `stable` | Block model | 0.98 | 0.79 | 0.41 | 0.97 | 0.93 | 0.99 | 1.00 |
| `bipartite_roles` | Markov, tau 1 | -0.19 | -0.21 | -0.22 | -0.15 | -0.07 | -0.15 | -0.08 |
| `bipartite_roles` | Modularity | -0.18 | -0.17 | -0.16 | -0.16 | -0.14 | -0.18 | -0.18 |
| `bipartite_roles` | Block model | 0.99 | 0.67 | 0.12 | 0.96 | 0.88 | 1.00 | 1.00 |

- **Missing pairs.** With 10% of the pairs missing, 94% of the windows have at least one gap; with 30%, 100%. A strict reading refuses all of them. The columns above show what happens if a missing pair is counted as zero: every method gets worse, the block model fastest. This filling-in is shown as a warning. The programs do not do it by themselves: `snapshots` leaves out windows that nobody observed, and `ripo.py` does not link across a missing step.
- **Wider windows** help when the groups stay the same. They were not tested on groups that change.

## 5. Lineage

Shares of wrong node pairs (one before, one after), against the generating links.

| Scenario | Method | False | Missed | Missed, handoffs withheld | False, look-alike control |
|---|---|---|---|---|---|
| `stable` | Markov, tau 1 | 0.00 | 0.00 | 0.00 | 0.50 |
| `stable` | Modularity | 0.00 | 0.00 | 0.00 | 0.49 |
| `stable` | Block model | 0.00 | 0.00 | 0.00 | 0.49 |
| `replacement` | Markov, tau 1 | 0.00 | 0.00 | 0.07 | 0.51 |
| `replacement` | Modularity | 0.00 | 0.00 | 0.07 | 0.50 |
| `replacement` | Block model | 0.00 | 0.00 | 0.07 | 0.51 |
| `copy` | Markov, tau 1 | 0.00 | 0.00 | 0.00 | 0.55 |
| `copy` | Modularity | 0.00 | 0.00 | 0.00 | 0.56 |
| `copy` | Block model | 0.00 | 0.00 | 0.00 | 0.56 |
| `split_merge` | Markov, tau 1 | 0.01 | 0.00 | 0.00 | 0.54 |
| `split_merge` | Modularity | 0.07 | 0.00 | 0.00 | 0.52 |
| `split_merge` | Block model | 0.02 | 0.01 | 0.01 | 0.52 |

- **False, Missed** use recorded members and supplied handoffs, as `engine.lineage` does. This lineage is given by the records; the program does not infer it. The errors come from the groups found before.
- **Handoffs withheld** loses the replaced group in one of seven steps (0.07). Without a record there is no link, and the program does not guess one.
- **The look-alike control** shows what guessing would do, also for the copy. It is not part of any method.
- Splits and merges keep every supported link. None is chosen as "the" successor.

## 6. Prediction and stability, six windows added

Gain: how much better the later two windows are predicted than with one common rate (mean log score per pair and step; higher is better). Sampling: the lowest agreement of any pair when the events are drawn again.

| Scenario | Markov, tau 1: gain | Markov, tau 1: sampling | Modularity: gain | Modularity: sampling | Block model: gain | Block model: sampling |
|---|---|---|---|---|---|---|
| `stable` | 1.43 | 1.00 | 1.43 | 1.00 | 1.43 | 0.75 |
| `common_cause` | -0.11 | 0.96 | 0.00 | 0.60 | 0.00 | 0.72 |
| `open_system` | -0.03 | 1.00 | 0.00 | 0.93 | 0.13 | 0.73 |
| `bipartite_roles` | 0.90 | 0.61 | 0.02 | 0.38 | 1.29 | 0.78 |
| `brief_contact` | 1.37 | 0.97 | 1.37 | 1.00 | 1.31 | 0.63 |
| `no_structure` | -0.10 | 0.97 | 0.00 | 0.64 | 0.00 | 0.73 |

For `open_system` the block model predicts a little better although its groups are not the generating ones. A better prediction does not show that groups are real.

Robustness against 5% changes of the weights is a different thing from sampling:

| Scenario | Markov: weights | Markov: sampling | Modularity: weights | Modularity: sampling |
|---|---|---|---|---|
| `stable` | 1.00 | 1.00 | 1.00 | 1.00 |
| `common_cause` | 1.00 | 0.96 | 0.98 | 0.60 |
| `open_system` | 1.00 | 1.00 | 1.00 | 0.93 |
| `bipartite_roles` | 0.86 | 0.61 | 0.79 | 0.38 |
| `brief_contact` | 1.00 | 0.97 | 1.00 | 1.00 |
| `no_structure` | 1.00 | 0.97 | 0.99 | 0.64 |

In `no_structure`, modularity is almost perfectly robust against weight changes and far less stable when the events are drawn again. None of these numbers is a probability that groups exist. Calibration was not measured, because no case with a known real outcome exists here.

## 7. Verdicts by the protocol

Percent of runs: candidate / unresolved / rejected. The data are six windows added.

| Scenario | Markov, tau 1 | Modularity | Block model |
|---|---|---|---|
| `stable` | 100 / 0 / 0 | 100 / 0 / 0 | 47 / 53 / 0 |
| `common_cause` | 34 / 0 / 66 | 20 / 74 / 6 | 32 / 68 / 0 |
| `open_system` | 39 / 0 / 61 | 98 / 2 / 0 | 41 / 54 / 5 |
| `bipartite_roles` | 2 / 96 / 2 | 0 / 59 / 41 | 49 / 51 / 0 |
| `brief_contact` | 97 / 3 / 0 | 100 / 0 / 0 | 15 / 85 / 0 |
| `no_structure` | 4 / 0 / 96 | 16 / 84 / 0 | 41 / 59 / 0 |

- In `open_system`, modularity gives a "candidate" in 98% of the runs, and the groups are not the generating ones. The rules of the protocol do not catch this. **A candidate is a proposal, and it can be wrong with high stability.**
- The block model is often unresolved even where it is right, because one pair below 0.8 is enough. The threshold was fixed in advance and was not changed afterwards.
- In `no_structure`, "candidate" means the correct answer of one group for the block model and for modularity, and a wrong one, all apart, for Markov.

## 8. Cost

| Method | Median time, ms | Peak memory, KiB |
|---|---|---|
| Markov, tau 1 | 0.435 | 100 |
| Modularity | 0.346 | 100 |
| Block model | 1.665 | 965 |

Median of 50 calls for one window of eight nodes, on one Apple silicon Mac that was also doing other work. Tables that are built once are left out.

## 9. Independence of the drawing

Extraction and scoring receive no positions and no contour settings. `test_viewer.cjs` goes through 720 states of the viewer, with both layouts, and checks that the result stays the same.

## 10. Reproduce

```sh
OPENBLAS_NUM_THREADS=1 python compare_methods.py development   # about 30 seconds
python report_comparison.py                                    # prints the tables
python -m unittest test_comparison
```

`compare_methods.py holdout` stops if its result exists: the holdout is meant to be used once.

Source for the kind of block model: Peixoto, [Nonparametric Bayesian inference of the microcanonical stochastic block model](https://doi.org/10.1103/PhysRevE.95.012317). The version here is a small one of our own without self loops, not the one of that paper.
