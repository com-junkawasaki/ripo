# RIPO and physics: claims, assumptions and what is missing, draft 1

This document checks the statements that connect RIPO and the self-boundary study ("Spirit in Physics") to physics. For each one it says what has to be assumed, which primary source covers it, what would have to be measured, and what is still open. It uses the terms of [CORE.md](CORE.md), draft 1.

The author's definition of spirit is kept as a definition: the structure of correlations, carried by brain and body, of where the self ends and how concepts and bodily reactions are linked inside it. A definition is not true or false. The rows below test the bridges from it to physics.

A row with an identifier such as D2 has a small numeric model in [`physics_models.py`](../physics_models.py) and a test in [`test_physics_models.py`](../test_physics_models.py). The models show where an assumption is needed. They are not data about a person.

## 1. Result in short

1. **Supported by physics experiments:** erasing information and using it for control have energy bounds. The bounds were tested on single particles, not on brains.
2. **Follows from mathematics:** a reading taken only from the body cannot carry more information about a stimulus than the body does. This fails when the stimulus reaches the sensor directly, and an estimate from few samples can still be too high.
3. **Not derived:** no result turns a map made from word associations and skin responses into an energy, a force or a heat. A Fisher metric on such a map is a statement about distinguishing distributions, not about dissipation.
4. **Not chosen:** a quantum description. RIPO's `resonance` states which modes are admissible; it is not a quantum amplitude.

## 2. Quantities that must stay apart

| Quantity | Unit | Needs | Does not give |
|---|---|---|---|
| Formal, realized, meaningful (CORE, I1) | none; three predicates on a description | A codec; a carrier; a user and a purpose | An amount of information |
| Shannon entropy, mutual information | nat or bit (1 bit = ln 2 nat) | A probability distribution over named variables | A meaning, or an energy |
| Fisher metric | 1/(parameter unit)² | A family of distributions with parameters | Heat, work or friction |
| Friction metric | power / (control-parameter rate)²; s/J for a parameter in J | A physical system, a bath at temperature T, a control parameter, relaxation times | Anything about a system without these |
| Thermodynamic entropy | J/K | A physical state description, usually equilibrium | The entropy of an answer sheet |
| Variational free energy | nat | A model and an approximate posterior | Thermodynamic free energy, without a further assumption |
| Observation likelihood, calibration | probability | An instrument model and repeated reference measurements | A correct value for one person |

"Semantic information" has a physical definition by Kolchinsky and Wolpert [13]: the part of the information with the environment whose removal by an intervention lowers a system's viability. The scientist chooses the viability function, and the intervention is not unique. RIPO's `meaningful` is wider, and nobody has shown that the two agree.

## 3. Claims

"Status" separates two things. *Mathematics*: does it follow from the assumptions? *Evidence*: has it been observed, and in what system?

| Row | Claim | Assumptions | Source | Status | Limits for this project |
|---|---|---|---|---|---|
| L1 | Resetting one bit releases at least kT ln 2 of heat (2.87 × 10⁻²¹ J at 300 K) | A random bit; memory states of equal entropy; a bath at T | Landauer 1961 [1]; Bérut 2012, 2015 [2, 3] | Mathematics: yes, for a memory with entropy H it is kT·H. Evidence: one colloidal particle; the mean heat approaches the bound for slow cycles | A known bit has H = 0 and no such cost. The bound says nothing about what a brain does pay |
| L2 | Feedback adds at most kT·I of work | I in nats; one bath; equilibrium at start and end | Sagawa and Ueda 2008, 2010 [4, 5]; Toyabe 2010 [7] | Mathematics: yes. Evidence: one rotating particle, 28% of the bound at a delay of 1.1 ms | The 28% leaves out the camera and computer. With more information the bound allows more work; it does not promise it |
| L3 | The full cycle does not beat the second law | Measuring and erasing are counted too | Sagawa and Ueda 2009 [6] | Mathematics: measuring plus erasing costs at least kT·I | Any energy account must include the memory and the instrument |
| C1 | Correlation between systems is itself a resource | Each part is thermal, and a bath at the same temperature is available. Then the extractable work is kT times the (multipartite) mutual information | Perarnau-Llobet 2015, eq. 15 [8] | Mathematics: yes. Without a bath the amount differs. Evidence: not looked up | Mutual information cannot be read from one part alone. The parts of a brain are not in equilibrium, so the formula does not apply to it as it stands |
| J1 | Thermodynamic entropy is k times Shannon entropy | Thermal equilibrium; the distribution is over microscopic states | Jaynes 1957 [9] | Mathematics: yes, for that distribution | Not true for coarse variables such as words or reaction times |
| D1 | A map from readings has at most the information of the body about the stimulus | Stimulus → body → reading, and the sensor sees only the body | Data processing inequality, Cover and Thomas §2.8 [10] | Mathematics: yes | |
| D2 | D1 can fail in a real recording | The stimulus reaches the sensor by another path | Model D2 | Countermodel: the body carries 0 bit, the reading 1 bit | Needs a control: the same stimulus with no person, or with a passive load on the electrodes |
| D3 | An estimate of the information is not automatically a lower bound | Few samples, many categories | Model D3; Paninski 2003 [11] | Independent variables give a positive estimate | Report a shuffled baseline, a bias correction and an interval |
| D4 | Dependence among readings is not automatically structure in the person | The readings share an instrument or a clock | Model D4 | Countermodel: two readings agree fully and say nothing about the body | Repetition across sessions helps only if the shared cause is changed too |
| F1 | Fisher length alone fixes no dissipation | | Crooks 2007 [12]; Sivak and Crooks 2012 [14]; model F1 | Friction = kT × relaxation time × Fisher information. Two systems with one Fisher length and relaxation times of 1 and 10 ms differ tenfold in excess work | Needs a system, T, a control parameter and measured relaxation times |
| F2 | A slow, optimal path is a geodesic with excess work ≥ (friction length)²/duration | Linear response, slow driving | [12], [14]; model F2 | Mathematics: yes, within linear response | A geodesic on a map of associations has no known duration, T or friction |
| F3 | Fisher's is the only natural metric | Invariance under sufficient statistics; unique up to a factor | Chentsov, see Campbell 1986 [15]; Ay 2015 [16] | Mathematics: yes | The theorem says nothing about energy, and does not say that a person's map must be a statistical manifold |
| F4 | A speed limit holds for changing distributions | A Markov master equation | Ito 2018 [17] | Mathematics: duration ≥ L²/(2C) | The cost C is not the entropy production in general |
| E1 | Keeping up the correlations of a living body costs free energy | | Laughlin 1998 [18] | Evidence: blowfly retina, about 10⁴ ATP per bit at a chemical synapse, orders of magnitude above the thermodynamic minimum | A cost of signalling in one tissue. It is not a cost of "spirit" |
| E2 | Task-related metabolism is a small addition to rest | | Jamadar 2025, a review [19] | The figure of about 5% was not confirmed here: it is not in the abstract | Check the full text before quoting the number |
| V1 | Variational free energy is thermodynamic free energy | A system built so that one encodes the other | Kiefer 2020 [20] | An added assumption, not a theorem | Biehl 2021 [21] shows by counterexample that the original free energy lemma is wrong as stated. Use the framework as a description, not as an energy account |
| B1 | A Markov blanket is the edge of the self | A joint distribution and a choice of variables | Bruineberg 2021 [22]; Biehl 2021 [21] | Not derived. Several definitions of the blanket are not equivalent | See the five boundaries in CORE, section 5 |

## 4. Hypotheses about the self that could be tested

No row here has been tested. "Fails if" is written before any data.

| Row | Hypothesis | Measure | Control | Fails if | What support would not show |
|---|---|---|---|---|---|
| H1 | A person's map is stable across sessions | Agreement of two maps from separate days | Shuffled words; two different people; another device on day 2 | Agreement within a person is not above agreement between people | That the map is complete, or is the person |
| H2 | The edge of the body follows the inferred common cause of sight and touch | Ownership reports against timing and visual noise | Asynchronous touch; a non-hand object | A model without a common cause predicts new trials as well. Chancel 2022 [23] supports the common-cause model | That the whole self is such an inference |
| H3 | Regions of the map with slow, strong reactions need more metabolism | A calibrated metabolic measure in J or µmol/min, per region | Words matched for length, frequency, effort and movement | The difference disappears after matching, or its interval includes zero | That the information itself became energy |
| H4 | A Fisher distance on the map predicts a physical cost | Fisher length and measured extra energy for the same change | The same change at two speeds; distance in a plain feature space | Fisher length predicts no better than the plain distance | A friction metric, unless T, the control parameter and relaxation times are measured too |

Mathematical consistency and empirical support are judged separately. H4 can be consistent and false.

## 5. Quantum description: not chosen

No part of RIPO uses one. It stays a research candidate without an implementation. To choose it, a study would have to name a Hilbert space, a state, the channels, the measurement and the Born probabilities, and show a prediction that no classical model gives. The `resonance` of Inc is a condition on admissible modes. It has no phase, no superposition and no Born rule.

## 6. Conclusions for the article

These can be used as they stand:

- "Information is physical" has a precise content: energy bounds on erasing and using information, at a stated temperature, for a stated system.
- Section 2.1: write the feedback bound with information in nats, and say that the tests were on single particles.
- Section 2.2: add that the work from correlations is proportional to mutual information **when a bath at the same temperature is available**. Without one, the source gives another amount. "Information is correlation" is a choice of definition, not a result of these experiments.
- Section 2.3: the equality with thermodynamic entropy holds for equilibrium distributions over microscopic states. The sentence that behaviour is the same information on a coarser scale needs the chain of D1.
- Section 2.5: replace "gives a lower bound on the information of spirit" by "gives a lower bound if the stimulus reaches the sensor only through the body, and after correcting the estimate for sample size".
- Section 2.6: name the blowfly retina as the system measured by Laughlin and colleagues. Leave the 5% out until the full text is checked.
- Say plainly that no energy, force or friction has been derived for spirit. Upkeep of a brain costs energy; that is not a measurement of spirit.

The author decides on the wording. Nothing in this document changes the definition of spirit, a stored result or a published article.

## 7. Sources and how they were checked

Checked 2026-12-25. "Text": the paper or its arXiv version. "Abstract": only the abstract. "Record": only the bibliographic record.

| | Source | Checked |
|---|---|---|
| 1 | Landauer 1961, [10.1147/rd.53.0183](https://doi.org/10.1147/rd.53.0183) | Text |
| 2 | Bérut et al. 2012, [10.1038/nature10872](https://doi.org/10.1038/nature10872) | Abstract; its numbers were not confirmed |
| 3 | Bérut et al. 2015, [arXiv:1503.06537](https://arxiv.org/abs/1503.06537) | Text |
| 4 | Sagawa and Ueda 2008, [arXiv:0710.0956](https://arxiv.org/abs/0710.0956) | Text |
| 5 | Sagawa and Ueda 2010, [arXiv:0907.4914](https://arxiv.org/abs/0907.4914) | Text |
| 6 | Sagawa and Ueda 2009, [arXiv:0809.4098](https://arxiv.org/abs/0809.4098) | Text; an erratum exists (PRL 106, 189901) and was not read |
| 7 | Toyabe et al. 2010, [arXiv:1009.5287](https://arxiv.org/abs/1009.5287) | Text. The "Tanabe paper" of earlier notes is most likely this one: no such paper by a Tanabe was found |
| 8 | Perarnau-Llobet et al. 2015, [arXiv:1407.7765](https://arxiv.org/abs/1407.7765) | Text |
| 9 | Jaynes 1957, [10.1103/PhysRev.106.620](https://doi.org/10.1103/PhysRev.106.620) | Record |
| 10 | Cover and Thomas 2006, [10.1002/047174882X](https://doi.org/10.1002/047174882X) | Statement checked in lecture notes (MIT 6.441), not in the book |
| 11 | Paninski 2003, [10.1162/089976603321780272](https://doi.org/10.1162/089976603321780272) | Abstract |
| 12 | Crooks 2007, [arXiv:0706.0559](https://arxiv.org/abs/0706.0559) | Text |
| 13 | Kolchinsky and Wolpert 2018, [arXiv:1806.08053](https://arxiv.org/abs/1806.08053) | Text |
| 14 | Sivak and Crooks 2012, [arXiv:1201.4166](https://arxiv.org/abs/1201.4166) | Text |
| 15 | Campbell 1986, [10.1090/S0002-9939-1986-0848890-5](https://doi.org/10.1090/S0002-9939-1986-0848890-5) | Abstract |
| 16 | Ay et al. 2015, [arXiv:1207.6736](https://arxiv.org/abs/1207.6736) | Text |
| 17 | Ito 2018, [arXiv:1712.04311](https://arxiv.org/abs/1712.04311) | Text |
| 18 | Laughlin et al. 1998, [10.1038/236](https://doi.org/10.1038/236) | Abstract |
| 19 | Jamadar et al. 2025, [10.1016/j.tics.2024.11.010](https://doi.org/10.1016/j.tics.2024.11.010) | Abstract |
| 20 | Kiefer 2020, [10.1098/rsif.2020.0370](https://doi.org/10.1098/rsif.2020.0370) | Abstract |
| 21 | Biehl et al. 2021, [10.3390/e23030293](https://doi.org/10.3390/e23030293) | Abstract |
| 22 | Bruineberg et al. 2021, [10.1017/S0140525X21002351](https://doi.org/10.1017/S0140525X21002351) | Abstract |
| 23 | Chancel et al. 2022, [10.7554/eLife.77221](https://doi.org/10.7554/eLife.77221) | Abstract |

Landauer 1991, Schrödinger 1944, Horowitz 2013, Seifert 2012, Parrondo 2015 and Friston 2010 appear in the draft article but carry no row here.
