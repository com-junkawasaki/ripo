# RIPO snapshots as Inc structures

This page says how a RIPO input is written as a finite structure of [Inc](https://github.com/com-junkawasaki/inc), what survives the way there and back, and what the Inc notions then say about it. The programs are [`inc_models.py`](../inc_models.py) and [`test_inc_models.py`](../test_inc_models.py).

**What was checked.** The definitions were read in the Lean source of Inc at revision `1bb368dc35827133cf42f7e4191f41cbfc754b1f` and written again in Python for finite structures. Lean was **not** run: neither the theorems of Inc nor the statements below were checked by it. Where a theorem of Inc is named, it is named as a theorem in that source. A result here holds for the finite structures of the tests, unless a short proof is given.

## 1. Result in short

1. **The encoding loses nothing it accepts.** Snapshots, groups, handoffs and named attributes come back unchanged, order included. Input that would have to be changed is refused.
2. **Bisimilar is not "the same".** In the replacement example all twelve group descriptions are bisimilar: two groups at one moment, and a group and its later replacement.
3. **Counting is not part of Inc bisimulation.** A uniform group of three and one of four are bisimilar.
4. **RIPO's lineage does not descend to the quotient.** It depends on which group is meant, and bisimilarity forgets that. All three conditions fail. Forcing it to descend makes every group a successor of every group.
5. **An admissible mode has no date and no cause.**

## 2. The mapping

| Inc | RIPO description | Remark |
|---|---|---|
| carrier `I` | One element for each observation in a frame, group description, handoff record and frame, one for the history, and the unit | The same id in two frames gives two elements. That they are one thing is a claim, not part of the encoding |
| `typeFunc` | The relation kind and the weight unit of the study, the same for all elements | Must be the same: see E3 |
| role | `contact`, `member`, `observes`, `describes`, `before`, `after`, `records`, `step n`, `attribute a` | Carries what the type cannot |
| sign | Always `pos` | RIPO input is unsigned. `neg` and `zero` stay available in the structure |
| multiplicity | Weight in units of 1/scale | A weight that is no whole number of units is refused. A weight of 0 is no endpoint |
| `Boundary` | An ordered list of endpoints | Not a physical surface, a contour or a statistical boundary; see [CORE.md](CORE.md), section 5 |
| `resonance g h k` | `k`, in the next frame, is linked to both `g` and `h` by a shared member or a recorded handoff | The rule of `engine.lineage`. `resonance g g k` is "k may come from g" |
| `glue`, the selector | The mode, if there is exactly one | A split has modes and no selection |
| `guards` | Two groups of one frame, if the next frame follows without a gap | Closed means "not asked", which is not "no" |
| unit | A formal element without a boundary | No RIPO counterpart; Inc asks for it |

## 3. Rows

Each row is tested by the tests whose names start with it.

| Row | Statement | Shown by | Not shown |
|---|---|---|---|
| E1 | `decode(encode(x)) = x`, and encoding again gives the same structure | The replacement example with six frames, and a small case with unusual orders | Every possible input |
| E2 | Input is refused rather than changed | Thirds, too small, negative and asymmetric weights, repeated or unknown ids, more than eight observations, empty groups, signed input, unknown fields | |
| E3 | The type cannot separate groups from observations | Inc's law `type_consistent` asks that an endpoint has the type of the element it bounds. Giving groups their own type breaks it | |
| B1 | Three comparisons of boundaries differ | `[e]` and `[e, e]` are matched and not equal as multisets. `[e, f]` and `[f, e]` are equal as multisets and not as lists. `e` twice is not `e` with multiplicity 2 | |
| B2 | A match is needed in both directions | `[e]` and `[e, f]` | |
| B3 | The number of equal partners is not seen | Complete groups of three and four are bisimilar. Counting partners tells them apart | That counting is always enough |
| O1 | Bisimilar elements can be two | The replacement example: 12 group descriptions, one class | |
| O2 | An observation without contacts is bisimilar to the unit | Two observations with weight 0 | |
| O3 | A material can be ignored only under a chosen observation | See section 4 | Independence from material in general |
| C1 | Congruence is needed in each of the three positions | Three structures that fail in one position each | |
| C2 | "A related mode exists" is weaker | A structure where it holds and congruence fails in the third position | |
| C3 | If resonance is only the graph of the selector, congruence holds exactly when no two elements are bisimilar | Proof in section 5; 64 structures | |
| C4 | Lineage does not descend | The replacement example | Another resonance for RIPO may descend |
| R1 | The example has the expected modes | Ten correspondences. Without the handoff record the replaced group has no predecessor | That the record is true |
| R2 | A split has two modes and no selection | One group into two and back | Which part has priority |
| R3 | A gap gives no modes and a closed guard | Steps 0 and 2 | What happened in between |
| R4 | A mode says neither when nor why | Steps 0, 1 and steps 70, 71 give the same resonance. So do a shared member and a handoff | |

## 4. When may the material be left out?

Two pairs with the same contacts, one of steel and one of wood:

| How the material is written down | Pairs bisimilar? |
|---|---|
| Not at all | Yes |
| As elements `steel` and `wood` that the observations point to | **Still yes.** Both elements have an empty boundary, so nothing tells them apart |
| As a role of an endpoint (this is what `attributes` does) | No |
| As a type | No, but then steel cannot be in contact with wood: `type_consistent` forbids it |

So "the material does not matter" is a condition on a chosen model and a chosen observation. It has to be checked against the question asked, for example by comparing the two pairs in an experiment. The encoding cannot supply it.

## 5. When does resonance descend to the quotient?

Let `~` be bisimilarity. Resonance gives an exact relation between classes if, for all `i ~ i'`, `j ~ j'`, `k ~ k'`,

`resonance i j k` holds if and only if `resonance i' j' k'` holds.

This is `QuotientResonanceCongruent` in Inc. Because `~` is an equivalence, it can be checked one position at a time (`quotientResonanceCongruent_iff_coordinatewise` in Inc). It is also the same as "a related mode exists" together with the condition for the third position (`quotientResonanceCongruent_iff_transport_and_outputSaturated`). Both were compared here with the full definition on random structures of four elements, 300 and 200.

| Structure | Position 1 | Position 2 | Position 3 | Descends |
|---|---|---|---|---|
| Twins `x ~ x'`, no extra mode | holds | holds | holds | Yes |
| plus `(x, y, z)` only | **fails** | holds | holds | No |
| plus `(y, x, z)` only | holds | **fails** | holds | No |
| plus `(y, z, x)` only | holds | holds | **fails** | No |
| plus `(x, y, z)` and `(x', y, z)` | holds | holds | holds | Yes |
| RIPO lineage of the replacement example | **fails** | **fails** | **fails** | No |

**C3, proof.** Let resonance be the graph of the selector, which is the default in Inc. Suppose it is congruent and `i ~ i'`. The unit law gives `resonance unit i i`, so `resonance unit i i'`, so the selector gives both `i` and `i'` for the pair `(unit, i)`. Hence `i = i'`. The other direction is `quotientResonanceCongruent_of_faithful` in Inc. So as soon as two different elements are bisimilar, a default resonance cannot descend.

**What to do about lineage.** The smallest congruent resonance that contains the lineage can always be formed (`saturate`). In the example it says that every group may come from every group of any frame, the later ones included. That is a true statement about shapes and useless as lineage. RIPO therefore keeps lineage between the elements themselves, and uses the classes only for the question "which descriptions look alike?".

## 6. Not claimed

- That Inc describes physical things, or that a structure that encodes an observation is the thing observed.
- That a mode is an event, a force, a cause or a birth. Time appears only as the label `step n` of an endpoint, put there by the encoding.
- That bisimilar observations have the same material, history or identity.
- An equivalence of RIPO and Inc. This is one encoding of one input format with at most eight observations per frame.
