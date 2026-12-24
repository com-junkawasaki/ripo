# Does it keep itself going? A study with matched interventions

A dense group, a group that merely stays, and a group that keeps itself going look alike in a graph. This page defines the difference by interventions, fixes the comparison beforehand and tests it on eight simulated systems whose equations are known.

The plan is [`research/causal/protocol.v1.json`](../research/causal/protocol.v1.json), version 1.0.0. The program is [`causal_models.py`](../causal_models.py). Plan, code and development runs (seeds 0 to 19) were committed first. The holdout (seeds 1000 to 1099) was then run once, and all tables are from it.

**Scope.** These are simulations. No real system was observed or changed, and nothing here is about life, consciousness or autonomy in general.

## 1. Result in short

1. **Interventions separated the eight systems.** In 3,200 simulated studies the verdict was right in 1,895 and "unresolved" in 1,304. One study was stopped by its control. None named a wrong kind.
2. **Watching did not.** "Dense" found two systems without any arrow between the members, and missed two that make each other. "a predicts b" was fooled by a common cause every time.
3. **Unresolved is common when it is noisy.** With 10 copies and the larger noise, four of the eight systems were never resolved and two in 2 studies of 100.
4. **The old toy numbers 1, 2/11 and 0 rank nothing.** The two cuts differ in size by a factor of 4.5. With cuts of equal size both arrows give the same result.

## 2. Definitions

The system has two members `a` and `b` (inside), a supply `e` (outside), a bystander `c` that is measured and acts on nobody, and in some cases a latent common cause `z`. Every variable rests at 1 with full supply, so one unit means the same everywhere.

| Term | Definition here |
|---|---|
| Held | The mean of `a` and `b` is above 0.5 at the end, without any intervention |
| Intervention | `do(x := m - delta)` for 200 steps, where `m` is the mean of `x` in the same copy before. All other equations stay as they are |
| Effect of x on y | Mean of `y` in the last 100 steps of the hold with `delta = 0`, minus the same with `delta = 0.3`, divided by 0.3 |
| Comeback | After `a` and `b` were both held at 0 and released, the level is above 0.5 again |
| Supported, absent, unresolved | The 95% interval lies above 0.1, lies inside -0.1 to 0.1, or neither |

| Verdict | Rule |
|---|---|
| `mutual` | Held, each member acts on the other, and it does not come back once both are gone |
| `mutual_and_supplied` | As above, but it does come back, so the outside can start it again |
| `one_way` | One member acts on the other and not the other way round |
| `supplied_from_outside` | Neither acts on the other, and it comes back |
| `resident` | Neither acts on the other, and it does not come back. It was simply still there |
| `not_held` | The level is lost without any intervention |
| `unresolved` | Any part of the rule is unresolved |
| `invalid_control` | The bystander seems to act on a member. The study is discarded |

In this page "keeps itself going" means `mutual` or `mutual_and_supplied`, for this outcome, this size of intervention and this time.

### What is assumed

- The variables are chosen correctly, and each can be held without touching another one directly.
- Holding a variable changes only its own equation.
- Copies are independent and alike.
- 0.3 for 200 steps is long enough to see an effect. A slower effect would be missed.

A latent common cause is allowed, because the held variable no longer listens to it. It makes the result noisier, not biased.

### What is matched

All four variables are held for the same time, by the same amount, in the same unit. Each is compared with a hold of the same variable at its own level, not with an untouched run, because holding alone already removes its fluctuations. The bystander is the control of equal size.

## 3. The systems

| System | Equations in words |
|---|---|
| `mutual` | `a` and `b` make each other from the supply. Without the other, nothing is made |
| `open_mutual` | The same, and both also exchange with the supply at the rate of their loss |
| `confounded_mutual` | `mutual` with a latent common cause |
| `one_way` | `a` is filled from the supply, `b` is made by `a` |
| `supplied` | Both are filled from the supply and leak |
| `common_cause` | A latent cause drives `a`, and five steps later `b` |
| `resident` | Nothing is made and almost nothing is lost |
| `starved_mutual` | `mutual` with half the supply |

The simulator is checked against solutions on paper (resting level, size of the effects, size of the noise), against a second program written with plain numbers, and for the control being exactly 0 without noise.

## 4. Verdicts

Right / unresolved, and discarded if any, out of 100 studies. "Copies" is the number in each arm.

| System | Known answer | 40 copies, noise 0.01 | 40 copies, noise 0.03 | 10 copies, noise 0.01 | 10 copies, noise 0.03 |
|---|---|---|---|---|---|
| `mutual` | `mutual` | 100 / 0 | 38 / 62 | 100 / 0 | 0 / 100 |
| `open_mutual` | `mutual_and_supplied` | 100 / 0 | 100 / 0 | 100 / 0 | 91 / 9 |
| `confounded_mutual` | `mutual` | 46 / 54 | 0 / 100 | 0 / 100 | 0 / 100 |
| `one_way` | `one_way` | 100 / 0 | 96 / 4 | 100 / 0 | 2 / 98 |
| `supplied` | `supplied_from_outside` | 100 / 0 | 97 / 3 | 100 / 0 | 2 / 98 |
| `common_cause` | `supplied_from_outside` | 17 / 83 | 16 / 84 | 0 / 99 / 1 | 0 / 100 |
| `resident` | `resident` | 100 / 0 | 15 / 85 | 75 / 25 | 0 / 100 |
| `starved_mutual` | `not_held` | 100 / 0 | 100 / 0 | 100 / 0 | 100 / 0 |

- `common_cause` is mostly unresolved. The latent cause moves the members by about 0.1 all the time, as much as the margin.
- `confounded_mutual` and the noisy `mutual` fail at the comeback. Noise sometimes lifts a group from 0 over the threshold, in 9% to 43% of the copies. "It does not come back" is then no longer a clear fact about the system.
- The intervals are 95% each and not corrected for the six comparisons in a study. That is one reason for the single discarded study.

## 5. What watching says

Out of 100 studies with 40 copies and noise 0.01. "Dense" means a correlation of `a` and `b` above 0.5. "a predicts b" means that the past of `a` improves a linear prediction of `b` beyond the past of `b`, which is the idea behind transfer entropy.

| System | a acts on b? | b acts on a? | "Dense" | "a predicts b" | "b predicts a" |
|---|---|---|---|---|---|
| `mutual` | yes | yes | 0 | 98 | 96 |
| `open_mutual` | yes | yes | 0 | 83 | 79 |
| `confounded_mutual` | yes | yes | 100 | 100 | 0 |
| `one_way` | yes | no | 0 | 98 | 0 |
| `supplied` | no | no | 0 | 0 | 0 |
| `common_cause` | no | no | 100 | 100 | 100 |
| `resident` | no | no | 100 | 0 | 0 |
| `starved_mutual` | in the equations | in the equations | 0 | 0 | 0 |

`common_cause` has no arrow between the members, and both rules report one in every study. In `confounded_mutual` one of two real arrows is missed. For `resident`, "dense" sees two things that slowly fade together.

## 6. Size of the effects

Mean over 100 studies with 40 copies and noise 0.01. The number is the loss in the target per unit taken from the source.

| Lowered by 0.3 | `mutual` | `open_mutual` | `confounded_mutual` | `one_way` | `supplied` |
|---|---|---|---|---|---|
| a->b | 0.57 | 0.29 | 0.58 | 0.57 | 0.00 |
| b->a | 0.58 | 0.29 | 0.58 | 0.00 | 0.00 |
| environment->a | 3.25 | 1.29 | 3.11 | 1.00 | 1.00 |
| environment->b | 3.25 | 1.29 | 3.11 | 1.40 | 1.00 |
| control->a | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| control->b | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

- The supply has a large effect on `mutual`, because 0.7 of it is not enough: the group collapses. That is a fact about 0.3, not a general weight. Without noise, lowering the supply by 0.15 instead costs 1.9 per unit, not 3.3.
- The table does not say that the supply is "more important" than a member. The supply acts on both members, a member on one.
- The bystander has no effect.

**A loss that is final.** Without noise, `mutual` returns to 1 after both members lose up to 0.7 at one moment, and goes to 0 after a loss of 0.8 or more. At 0.75 it stands exactly on the threshold. `supplied` returns after every loss. So "recovers" always needs the size of the loss beside it.

## 7. Why 1, 2/11 and 0 are not a ranking

The model of `engine.py` is `x' = 0.45x + 0.45y + 0.1`, with a resting level of 1.

| What is cut | Taken away per step at the start | New resting level |
|---|---|---|
| The whole link between the members | 0.45 | 2/11 |
| The whole input | 0.1 | 0 |
| 0.1 from the link, as a fixed amount | 0.1 | 0 |
| 0.1 from the link, by weakening it | 0.1 | 0.5 |
| 0.05 from the link, as a fixed amount | 0.05 | 0.5 |
| 0.05 from the input | 0.05 | 0.5 |

Both arrows add to the same sum. A fixed amount taken from either must have the same result, so a matched cut cannot show which is more important. "The same size" also has two meanings, a fixed amount and a weaker link, and they give 0 and 0.5. A ranking would have to choose one of them, and say why.

## 8. Limits

- **Three verdicts share a blind spot.** `supplied_from_outside` says only that neither member holds the other. In `common_cause` the source is `z`, and lowering `e` does nothing.
- **Same equations, other story.** A tank that fills and leaks, and a controller outside that corrects deviations, can have the same equations. No experiment on these variables separates them. One would have to intervene on the controller.
- **Two members only.** Larger groups can keep going through a ring in which no pair supports each other.
- **No measure of emergence.** Effective information and similar scores are not used. They would need a stated distribution of interventions, a coarse graining and a baseline to compare with.
- **The simulated systems were made for this test.** The error rates hold for them and not for a real experiment, where holding a variable is itself uncertain.
- **Changed during development:** the control rule (an unresolved control makes a study unresolved, not invalid), the reading window (50 to 100 steps), the larger number of copies (30 to 40) and less noise in `resident`. All before the holdout.

To claim that a real group keeps itself going, a study needs what is in section 2: a named outcome, an intervention with a size and a duration, a matched control, and the rule for "unresolved" written down first.

## 9. Run it

    python -m unittest test_causal_models
    python causal_models.py development
    python causal_models.py holdout        # about four minutes with six processes
