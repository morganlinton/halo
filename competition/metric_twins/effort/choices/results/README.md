# Choosing an agent from the evidence

The [pilot plan](../README.md) was fixed at 171f0865. The first upload omitted the training script. The retry at a5da8210 reproduced both original prediction files byte for byte. Both jobs count in platform usage. The last three rows add answer examples after seeing the original tie bias. Each adapter trained once. All rows use the same 60 development questions.

| Model and prompt | Exact pairs /30 | Correct decision pairs /30 | Reversals /9 | Exact singles /60 | Right decision /60 | Right evidence request /6 |
|---|---:|---:|---:|---:|---:|---:|
| plain | 0 | 1 | 0 | 2 | 6 | 0 |
| strong | 1 | 1 | 0 | 3 | 6 | 0 |
| ordinary | 5 | 9 | 0 | 15 | 34 | 3 |
| contrast | 8 | 13 | 0 | 16 | 38 | 6 |
| examples | 2 | 7 | 0 | 8 | 32 | 0 |
| ordinary-examples | 4 | 10 | 0 | 12 | 34 | 3 |
| contrast-examples | 7 | 13 | 0 | 15 | 37 | 6 |

## Exact pairs by family

Each cell counts pairs out of six. Both decisions and all requested numbers must match. A correct request for missing evidence also counts.

| Model | Retry | Mix | Budget | Missing links | Causal |
|---|---:|---:|---:|---:|---:|
| plain | 0 | 0 | 0 | 0 | 0 |
| strong | 0 | 0 | 0 | 1 | 0 |
| ordinary | 0 | 0 | 0 | 3 | 2 |
| contrast | 0 | 0 | 0 | 3 | 5 |
| examples | 0 | 0 | 0 | 0 | 2 |
| ordinary-examples | 0 | 0 | 0 | 2 | 2 |
| contrast-examples | 0 | 0 | 0 | 2 | 5 |

Plain and strong are original Glimmer. Both adapters use the strong prompt unless marked with examples. Reversals require both choices when the correct winner changes. They allow arithmetic errors. The [full scores](scores.json) separate invalid outputs and unnecessary requests. The [exploratory audit](audit.json) compares matched cases and checks decisions against each model’s own displayed scores. The six evidence requests include three missing links and three missing study designs.

## Interpretation

The three extra exact pairs for contrast over ordinary were cause-1, cause-3 and cause-5. All required recognizing missing causal evidence. The contrast adapter requested the correct evidence on all six cases and made no unnecessary requests. The wording explicitly signals whether assignment was randomized or ticket IDs were missing. That makes shortcut learning plausible.

On the guided prompt, original Glimmer said tie 59 times. Contrast selected A on 53 of 54 numerical questions and recommended an unaffordable option on three of five constrained cases with one unaffordable plan. No direct condition solved a single reversal pair. Worked output examples raised the original decision count from 6 to 32. The narrow direct-answer format is a substantial limitation. We cannot infer what Glimmer would do with free-form reasoning.

The optional routing panel in the demo checks all integer allocations of easy and hard items between A and B at fixed costs and success rates. It uses synthetic probabilities as known inputs. It makes no claim about real provider performance. This calculation is outside the quiz.
