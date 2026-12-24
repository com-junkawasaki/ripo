# Records, claims and other ontologies

RIPO has two small vocabularies. This page says what each is for, how one is carried into the other and what is lost. It also tests which links to PROV, BFO and CCO hold and which do not. The program is [`semantics.py`](../semantics.py), its tests are [`test_semantics.py`](../test_semantics.py).

## 1. Result in short

1. **0.1 and 0.2 are different vocabularies, not versions of one another.** They share no term and no axiom. A bridge carries the 125 lineage records of 0.2 into claims of 0.1 and back without loss. Hypotheses, memberships and contours are not carried.
2. **A claim is not a fact.** A claimed triple is asserted nowhere, not even after reasoning. Disputed, revised, unresolved and never assessed claims stay apart, and old verdicts stay readable.
3. **Lineage must not become `owl:sameAs`.** In the split and merge example this turns 16 group hypotheses into 2, with a contradiction in every one.
4. **An endpoint role label is not a BFO role.** As information content it contradicts BFO's `role`. Without that statement no contradiction shows, which proves nothing.
5. **0.1 is not OWL 2 DL.** It makes `Claim` a subclass of `rdf:Statement`, a reserved word. OWL tools that ask for DL will reject or ignore this.

## 2. The two vocabularies

| | 0.1 (`ontology/core.ttl`) | 0.2 (`vocabulary.jsonld`) |
|---|---|---|
| Purpose | How to write claims, evidence and changes, as in the article | What one run of the program writes |
| Has | Claim, evidence, assessment, state, transition, participation, unit, valid time, recorded time | Run, hypothesis, membership, contour, lineage, input hash, program version, Markov time |
| Time | Valid time and recorded time, both as UTC dates | A step number. **It is an order, not a time** |
| Units | An IRI for each value | None. Weights have the unit of the input, which the input does not name |
| Origin | `prov:wasGeneratedBy`, `wasDerivedFrom`, `wasAttributedTo` | `prov:wasGeneratedBy`, with input hash and program version on the run |
| Status | Illustration | Output format, experimental |

The higher number does not make 0.2 an extension of 0.1.

## 3. The bridge

[`ontology/bridge.ttl`](../ontology/bridge.ttl) adds one predicate, `corresponds`, and no axiom about the two vocabularies.

| 0.2 | 0.1 | Back again |
|---|---|---|
| `LineageAssertion` | `Claim`, with the two hypotheses as subject and object and `corresponds` as predicate | Yes |
| `evidenceJSON` | `Evidence` with `prov:value` | Yes |
| `correspondenceKind` | Part of the evidence text | Yes |
| That the record exists | `Assessment` with status `supported`, made by the run | Yes |
| `ExtractionRun` | Copied unchanged | Yes |
| `observationStep` | Nothing. It would have to be a valid time, and it is not one | No |
| `IndividuationHypothesis`, 148 records | Only its IRI, inside a claim | No |
| `MembershipAssessment`, 288 | Nothing. A degree without a unit and a date is not a 0.1 state | No |
| `BoundaryRepresentation`, 148 | Nothing. A contour is a drawing | No |

0.2 does not say when a record was made. `to_claims` therefore asks the caller for the recorded time and does not invent it.

## 4. What the shapes and queries hold apart

[`claim-shapes.ttl`](../ontology/claim-shapes.ttl) refuses eleven faulty cases in the tests, among them an identity claim, a supported claim without evidence, an unknown status, a missing or local time, and a revision that is older than the original or about another claim. It accepts a "not supported" or "unresolved" verdict without evidence.

| Question | Query | Answer in the example |
|---|---|---|
| What has nobody assessed? | `unassessed.rq` | One claim. It is unknown, not unsupported |
| Which verdicts stand now? | `current.rq` | Four. The revised verdict is not listed and stays in the data |
| Where do standing verdicts disagree? | `disputed.rq` | One claim, with both verdicts kept |
| What was the verdict earlier? | `as-of.rq` | "Supported" on the first day, "unresolved" on the third |
| Which run and input stand behind a claim? | `origin.rq` | One run for the 125 claims |
| Has a claim become a fact? | `asserted.rq` | None |

## 5. Links to PROV, BFO and CCO

The files are pinned by revision and SHA-256 in [`imports.v1.json`](../research/semantics/imports.v1.json) and are fetched for the check, not copied here.

| Ontology | Revision | Licence |
|---|---|---|
| PROV-O | Recommendation of 2013-04-30 | W3C |
| BFO 2020 core | commit `d8144f41` | CC BY 4.0 |
| CCO 2.2, Information Entity Ontology | commit `0bc7d33e` | BSD 3-Clause |

The CCO file imports two more files, on space and time. They were left out, so nothing is said about them.

### A ladder for every link

1. **Annotation.** The bridge names a candidate. A reasoner draws nothing from it. All links to BFO and CCO are here.
2. **Subclass.** Needs a reason in words, a check without contradiction, **and** the list of new consequences read and wanted. Then a review by someone who knows the target ontology.
3. **Equivalence.** Needs a reason for the other direction as well. No RIPO term has one. For PROV it is excluded: a run is an activity, and most activities are not runs.

The subclass links of 0.1 and 0.2 to `prov:Entity` and `prov:Activity` existed before and stay.

### Trials

The axioms were added to 299 triples of records, both vocabularies and the three files. All consequences by the OWL 2 RL rules were computed (`owlrl` 7.6.2) and searched for contradictions. The result is in [`alignment.json`](../results/semantics/alignment.json).

| Trial | Things in contradiction | Why |
|---|---|---|
| Nothing added | 0 | |
| Candidates as subclasses: records and role labels are information content, runs and observations are processes | 0 | New consequences: records become continuants, runs occurrents |
| and a role label is a BFO role | 2 | A BFO role depends on one bearer, information content can have many |
| and a hypothesis is a process | 16 | The hypothesis is about a process. It is not that process |
| and a boundary representation is a fiat surface | 1 | A drawing of a boundary is not the boundary |
| and a participation record is a process | 2 | The record is about a participation |
| and a run is a record | 1 | A run happens, a record is kept |
| A role label is a BFO role, without the other links | **0** | Nothing contradicts it yet. The absence of a contradiction is no evidence for a link |

In no trial did two records become identical.

### Lineage read as identity

With `owl:sameAs` for each lineage record and one step number per hypothesis, the 16 hypotheses of the split and merge example fall into 2. Every one of them has contradicting step numbers. Two groups that split from one, and the group before the split, would all be the same thing.

## 6. What the OWL checks can say

- **Contradictions found are real.** The RL rules only draw valid consequences.
- **Contradictions not found prove little.** The rules do not cover all of OWL 2 DL, and BFO uses more. No DL reasoner was run.
- **The DL check is a list of known reasons, not a proof.** For 0.1 it finds `rdf:Statement` as a class and `rdf:subject`, `rdf:predicate`, `rdf:object` in the data. For both vocabularies it also reports PROV terms without a declaration, because PROV is not imported.
- **SHACL checks the form of records.** A valid record can be false.

A 0.1 that has to be OWL 2 DL would need its own properties in place of `rdf:subject`, `rdf:predicate` and `rdf:object`. The article uses the present form, so this is left to its author.

No equivalence with Inc is stated. [INC.md](INC.md) describes one encoding for another purpose.

## 7. Run it

    python -m unittest test_semantics
    python semantics.py fetch /some/directory     # three files, checked against the pins
    python semantics.py align /some/directory     # about 30 seconds
