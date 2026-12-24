# RIPO core, draft 1

This document fixes what the words of RIPO's four questions mean, so that a claim can be checked against them. It is a proposal for review, with its own version, separate from the 0.1 and 0.2 vocabularies and the v0.3 interface. It does not replace [DEFINITIONS.md](../DEFINITIONS.md), which describes the program that runs today.

Every definition has a finite model and a countermodel in [`core_models.py`](../core_models.py), and a test that runs them in [`test_core_models.py`](../test_core_models.py). A finite model shows that a definition can be satisfied, or that a step in an argument does not follow. It shows nothing about real things.

## 1. Four questions, three kinds of statement

| Question | Commitment of RIPO (not tested) | Mathematical assumption (stated, can be varied) | What can be observed |
|---|---|---|---|
| Constitution: what is there? | Existence is described through relations and realized information | A finite set of referents, chosen by the author of a model | Records of members and relations in a window |
| Interaction: what relates to what? | Relation is an explanatory starting point, not an addition to finished things | Typed relations between recorded participants | Contacts, exchanges and dependences, each with its own instrument |
| Evolution: what changes? | Becoming and inheritance are explanatory starting points | Instants are ordered; persistence is judged under a named policy | Members and handoffs at successive observations |
| Epistemology: how is it known? | Observing is part of what is described | A claim, its evidence and its assessment are different records | Which evidence supports or opposes a claim |

The second column is a reading of [MODEL.md](MODEL.md) and the RIPO essays; the author decides its wording. A result in the last column never proves it.

## 2. Signature

| Sort | Meaning | Is not |
|---|---|---|
| `P` process referent | What a description is about | A record, a graph node or an identifier |
| `T` instant | An ordered position in time | A duration, or the diffusion time `tau` |
| `D` description | Content about one referent, valid at one instant | The referent |
| `O` observation occurrence | One dated act of observing, with an instrument | The value it returned |
| `C` claim | A statement that can be supported or opposed | A fact |
| `V` evidence | A record that bears on a claim | An assessment |
| `A` assessment | A verdict on a claim under a rule | Truth |
| `Π` policy | The rule for judging that something goes on | A law of nature |

```text
about      : D → P                      each description has one referent
validAt    : D → T
observes   : O × C → Proposition        an occurrence yields a claim
supports   : V × C → Proposition        opposes : V × C → Proposition
assess     : C × ℘(V) × ℘(Kind) → {supported, not_supported, unresolved}
contentEq  : Codec × D × D → Proposition
obsEq      : ℘(Observation) × P × P → Proposition
continues  : Π × P × T × P × T → {supported, not_supported, unresolved}    for t0 < t1
```

**Range of the quantifiers.** "For all" and "there is" range over the finite sets that one model lists. They never range over everything that exists. `p = q` between referents is part of a model that its author writes down. No function here returns it.

`formal`, `realized` and `meaningful` are three predicates on `D`, not three classes: content is given, something physical carries it now, and someone can use it for a purpose.

## 3. Four kinds of sameness

| Name | Definition | Relative to |
|---|---|---|
| Equal content | Same bytes under a codec | The codec |
| Observational equality | No listed observation tells the two apart | The list of observations |
| Numerical identity | `p = q` | Nothing; it is assumed in a model, never computed |
| Persistence | `continues` under a policy | The policy |

A policy names five things: how many members must be shared, whether a recorded handoff counts, how large a gap is tolerated, what to do at a branch, and whether to compare step by step or only the two ends. A missing observation or a refused branch gives `unresolved`. It never gives a silent yes or no.

The rule used by `engine.lineage` since 0.2 is one such policy: any shared member or a handoff, no gap, every branch kept. A test compares the two.

## 4. Models and countermodels

Each row is one test, `test_<row>_…`. The question in the third column is the competency question that the definition must be able to answer.

| Row | Statement | Question | Model and countermodel | Not shown |
|---|---|---|---|---|
| I1 | The three aspects of information are neither exclusive nor equivalent | Can one record be all three? | A note that is written down and used has all three. Content alone has one, an unread note has two | Whether meaning without a physical carrier is possible |
| S1 | Equal content does not give one referent | Do two equal records describe one thing? | Two rings with the same description | When equal content is good evidence for one referent |
| S2 | One referent does not give equal content | Can one thing have two descriptions? | A room at 20 and then at 21 degrees | How much change a referent can take |
| S3 | Equal content depends on the codec | Equal in which encoding? | `[1,2]` and `[2,1]` differ in JSON and agree when order is dropped | That any codec keeps the meaning |
| S4 | Observational equality depends on the observations | Equal for whom? | Two particles agree in mass and differ in spin | That some finite list of observations is enough |
| P1 | A process can go on after every member is replaced | Is it the same after full replacement? | Replaced by halves: supported step by step, not supported by comparing the ends. Replaced at once: only a recorded handoff supports it | That the handoff record is true |
| P2 | `continues` need not be transitive | If A goes on as B and B as C, does A go on as C? | Comparing ends, both steps hold and the whole does not | Which comparison suits which subject |
| P3 | A missing observation is not evidence of an end | What if nobody looked? | One missing step is unresolved under one policy and tolerated under another | What happened during the gap |
| P4 | A split can have two successors | Which one is the original? | Both are supported, or both unresolved. As they are two, `continues` cannot be `=` | That one of them has priority |
| P5 | A merge can have two predecessors | Which one did it come from? | The same, in the other direction | How shares pass on in a merge |
| P6 | A copy is not a successor | Is a perfect copy the same one? | It agrees in every listed observation but shares no member and has no handoff | That copying never carries persistence; a policy may accept a copy record as a handoff |
| E1 | Support is not truth | Can a supported claim be false? | A faulty sensor supports "door open" while the door is shut | How often that happens, which needs calibration |
| E2 | Two rules can disagree on the same evidence | Who is right? | One rule asks for a sensor, the other also for a witness | Which rule is better |
| E3 | No evidence gives no verdict | Is an unsupported claim false? | An empty evidence set is unresolved | |
| B1 | Five boundaries are different things | Which boundary do you mean? | See section 5 | That they never coincide in a real case |
| N1 | What is not recorded cannot be decided from the record | Can a graph show that something is alive? | Two worlds with the same graph, one alive and one not. Every rule that reads only the graph is wrong about one | Whether some richer record could decide it |

N1 is the reason that no result of the graph method supports a claim about existence as such, life or consciousness. A higher score or a better partition does not change this.

## 5. Five boundaries

| Boundary | Type | Changes when |
|---|---|---|
| Inc boundary | A list of endpoints with role, sign and multiplicity | The formal object changes; repeats in the list count |
| Physical interface | Contacts between members and the rest | Matter or contacts change |
| Statistical separation | Variables that make inside and outside independent, given their values | The joint distribution or the choice of variables changes |
| Authorization boundary | Allowed pairs of actor and object | Someone changes the permission |
| Display contour | A shape in one layout | The drawing changes, and nothing else |

In the model of row B1, the variable `b` separates `x` from `y` while the interface of `x` is a contact, not a variable. A permission can skip `b`. Turning the drawing moves the contour and leaves the rest as it was.

## 6. Proposed changes elsewhere

None of these is applied yet.

| Where | Change | Breaking? |
|---|---|---|
| `docs/MODEL.md`, first table | Add a policy to Evolution, and "unresolved" as a third verdict | No |
| `DEFINITIONS.md` §3 | Say that the lineage rule is the policy `ripo-0.2` of this document | No, the output is the same |
| `ripo.py` output | Add the policy name to each lineage record | Yes for readers that reject unknown fields; needs a new schema version |
| `ripo.py` input | Let a caller choose the policy | No, if `ripo-0.2` stays the default |
| Vocabulary 0.1 and 0.2 | Add a class for the policy and one for the assessment verdict | No, terms are only added |
| Article §1 | Add the table of section 1 above | No |
| Article §3 | Give `continues` three answers instead of a proposition, and make `about` and `validAt` functions | Yes, the signature shown there changes |
| Article §4 | None. `resonance` stays a statement about what is admissible | |
| Article §5 | Add the verdict and the policy to the table of candidate mappings | No |
| Article §10 | Mark "models and countermodels" of the core as available for the rows above | No |

Existing results stay valid: no stored record changes its meaning, because the old rule is kept under its own name.

## 7. Outside this version

Durations and overlapping membership, graded membership, physical theory, a link to Inc proved in Lean, and alignment with BFO or CCO. The rows above are checked on small examples and are not proofs for all models, except where a single countermodel is enough to refute a general statement.
