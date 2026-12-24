# RIPO study protocol, version 1.0.0

This protocol fixes what a study counts, how it is scored and when it must say "not decided", before any methods are compared. It uses the terms of [CORE.md](CORE.md). Fixing a plan does not start a study: collecting data and running experiments each need their own decision.

The values are in [`protocol.v1.json`](../research/protocol/protocol.v1.json). The rules run in [`protocol_models.py`](../protocol_models.py) and are tested in [`test_protocol.py`](../test_protocol.py).

SHA-256 of the canonical JSON: `22a3aeaaa9547f6420a3c5cabf077ca19942af32a082bf60702693ea09457899`

A test fails when a value changes. A change needs a new version, a new digest and a reason, and results of the old version keep its digest.

## 1. Observations

An observation is one record of one relation between two or more participants.

| Field | Meaning |
|---|---|
| `id` | Name of the record, used once per study |
| `source` | The instrument, and the original record that this one was made from |
| `relation_type` | One of the five types below |
| `participants` | Each with a reference and a role; the roles are kept |
| `directed` | Stated each time, never assumed |
| `value`, `unit` | A finite number and what it counts |
| `valid_from`, `valid_to` | When the relation held, in seconds |
| `recorded_at` | When it was written down; not before `valid_to` |
| `data_version` | The version of the data set |

| Relation type | Within one window | May be an input for extraction | Also needs |
|---|---|---|---|
| `exchange` | Values are added | Yes | A unit |
| `similarity` | One value, otherwise refused | Yes | |
| `correlation` | One value, otherwise refused | Yes | |
| `causation` | One value, otherwise refused | No | The intervention that supports it |
| `authority` | One value, otherwise refused | No | Who granted it |

A study uses one type, one unit and one data version. A correlation never becomes a causation by being used.

## 2. Time

| Symbol | Meaning | Fixed values |
|---|---|---|
| `w` | Width of an observation window, in seconds | 1 (primary), 2, 4 |
| `t` | Window number, `floor(valid_from / w)` | |
| `tau` | Diffusion resolution, without a unit; never seconds | 0.1, 0.3, 1 (primary), 3, 10 |

A study whose events are slower than this needs a new version with its own widths. An observation that crosses a window edge is refused, because sharing it out would need another assumption. A window in which nobody looked is left out. A window in which someone looked and saw nothing is kept, with zeros.

## 3. Border between today's input and richer relations

| | `ripo.snapshots.v1` (runs today) | Typed hypergraph (kept as records, no method yet) |
|---|---|---|
| Participants per relation | 2 | 2 or more |
| Direction and sign | None | Kept |
| Roles | None | Kept |
| Size | At most 8 per frame | Not limited here |

`projection_loss` lists what the first form cannot carry. If the list is not empty, `snapshots` refuses. One meeting of three people and three separate talks give the same pairs; a test shows this collision. A study may publish a projection only as a separate, named input together with its loss list.

## 4. Synthetic data

Eight nodes, eight steps, independent Poisson counts: 6 expected events inside a group and 0.5 between groups. Missing pairs (0, 10, 30%) and background events (0, 1, 3 per pair) are varied one at a time.

| Scenario | What generates it | What a method could get wrong |
|---|---|---|
| `stable` | Two groups | |
| `replacement` | All members of one group change at step 4, with handoffs | Losing the lineage |
| `copy` | The same change, without handoffs | Inventing a lineage |
| `split_merge` | Two groups, four groups at steps 3 and 4, two groups | Reporting one successor |
| `common_cause` | One outside rate moves every pair together | Taking a shared cause for a group |
| `open_system` | More exchange across the border than inside | Drawing the border elsewhere |
| `bipartite_roles` | Contacts only between two roles | Finding no roles, because they are not dense |
| `brief_contact` | One strong contact across groups, in one step | Reporting a merge |
| `no_structure` | Every pair has the same rate | Finding groups in noise |

The generating groups are known to the scoring code only. They are true for the generator and say nothing about real individuals.

## 5. Development and holdout

- **Seeds.** 0 to 19 are for development. 1000 to 1099 are the holdout. They are run once, after the code and all thresholds are committed.
- **Prediction.** A method sees steps 0 to 5. Steps 6 and 7 are only used for scoring. The scenarios with a change of members are left out of this score.

## 6. Scores

| Score | Definition | Does not show |
|---|---|---|
| Shared membership | Pair precision, pair recall, adjusted Rand index | That a group is an individual |
| Border | Share of pairs across a generated border that a method puts together | A physical border |
| Lineage | False links and missed links; unresolved links are counted apart | Identity |
| Prediction | Mean Poisson log score per pair and step | That the groups caused the counts |
| Cost | Seconds and peak bytes on one named machine | Behaviour at larger sizes |

Each score is reported under its own name, per scenario and per method. There is no total. A result with a field such as `overall_score` or `existence` is refused.

## 7. Three things called uncertainty

| Name | Question | How |
|---|---|---|
| Weight robustness | Does the answer change if the weights move by 5%? | 200 draws |
| Sampling uncertainty | Does it change if the events are drawn again? | 200 bootstrap draws |
| Calibration | Is something stated with 80% right in 80% of cases? | Repeated cases with a known outcome |

They can disagree. In the test, five events give an answer that is perfectly robust against weight changes, while redrawing the events changes it in more than a fifth of the draws. The bootstrap treats events as independent. For events that come in bursts it is too optimistic, and a study must then draw whole blocks of time.

## 8. Controls and decisions

| Verdict | When |
|---|---|
| Rejected, for the method in this setting | It finds groups in more than 5% of the `no_structure` development runs, or it predicts worse than one common rate |
| Unresolved | Several optima, a missing step, sampling agreement below 0.8, or nothing observed |
| Candidate | Everything else |

"Finds groups" means any answer other than "all together" or "all apart". A candidate is a proposal of one method under one plan. The limits of 5% and 0.8 are conventions chosen in advance, not measured optima.

## 9. Input manifest

Every data set carries a `ripo.study-input.v1` manifest with these fields: digest of this protocol, name, version and SHA-256 of the data, origin, licence, permitted use, consent, instrument, what is missing, split, and the kind of ground truth with its limits. Measured data need consent, or a statement that they are not about people. "No ground truth" is an allowed answer; an empty one is not. The check reads what the manifest says. It cannot tell whether a consent is genuine.

## 10. Plan for a comparison

1. Commit the code of every method and the digest of this protocol.
2. Run the development seeds: `no_structure` first, then the other scenarios.
3. Fix each method's own settings and commit them.
4. Run the holdout seeds once. Report every scenario, including failures, refusals and unresolved cases.
5. A method that was not implemented is listed as "not implemented", with the reason.

The comparison itself belongs to KOTOBA-347, and real data to KOTOBA-349.
