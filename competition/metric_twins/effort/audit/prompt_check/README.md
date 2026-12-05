# Is the apparent training gain a prompt artifact?

Two results prompted this diagnostic. On the [new SQL layouts](../log_sweep/six/fresh/README.md), both models often added an unwanted column or dropped a setting. On the [integer quiz](../policy_sql/clarify/verifier/README.md), original Glimmer answered minus sixteen 180 times. The example in the prompt contains sixteen, ten and six. We saw these failures before designing this check. All questions here are reused. Keep the original scores, selection and interpretation visible. No model trains here.

## Matched interventions

* SQL. Move the repository and output requirement next to the question. Explicitly request exactly three columns and say the repository is a filter only. Keep the same two models, 64 questions and 128 scoring histories. Report complete pairs, individual successes, nonexecuting answers and runnable errors on both halves. Also count shape failures on the two small logs among executable queries.
* Arithmetic. Keep all ten models and the same 636 requests. In one version change only the worked example bills from 10 and 6 to 19 and 8, and their sum from 16 to 27. In a second remove the example entirely and replace “signed integer” with a plain instruction allowing negative numbers only when warranted. This second intervention changes two things. Measure exact matches, complete groups, invalid replies, changes in predictions, and counts of replies whose absolute value equals an old or new example bill or sum. Recheck downstream decisions with both sources.

Look for a shift toward the new numbers when only the worked numbers change. Compare each training condition with original Glimmer under the same prompt. Retain a claim of improvement on the integer quiz across prompts only if the condition beats original on complete groups in two seeds and on average under **each** prompt. Retain the automatic verification claim only if the same condition meets the prior downstream rule under each prompt. These comparisons describe sensitivity on reused items. They do not provide a fresh estimate of deployment performance.

Greedy decoding, the token cap, weights and isolated executor stay fixed. No answer or prediction from another prompt enters inference.
