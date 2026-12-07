# Can another reviewer catch the two remaining errors?

Keep candidate 1. We designed this check after seeing both errors. They repeat one reversed substitution. Removing that entire pair leaves 3,324 correct, zero wrong and 948 open, unchanged by the check. No independent error was caught.

Run `python -m competition.metric_twins.claims.act.forecast.scale.expected_check` from the root. Each row gives correct / wrong / open. The fourth JSON count is wrong claims withheld. A veto can only move a finish to open. It introduces zero wrong finishes and repairs nothing.

We flag approved retries with exactly one extra vote. We run an archived DeepSeek first prediction on the existing input and withhold approval if either helper disagrees. This estimates a model check. Nobody independently supplied human answers. The saved initial prompts omit the repair and reference output. We verify prompt hashes. The simulator runs the helpers with their installed dependencies. The ordinary simulator checks two neutral strings against references. The regression test replaces that function with identity on those strings and forbids every other reference lookup during selection. The same two vetoes survive. Grading and the perfect-answer diagnostic require hidden targets. Neither prompt checks nor reuse of archived predictions removes selection bias.

| Writer | Flagged | Original | Keep missing | Hold missing |
|---|---:|---|---|---|
|503|41|1004/1/427|1004/0/428|997/0/435|
|547|12|1133/0/299|1133/0/299|1129/0/303|
|593|63|1187/1/244|1187/0/245|1173/0/259|
|Pooled|116|3324/2/970|3324/0/972|3299/0/997|

Only 91 approvals had a usable first prediction. The 116 share 32 request/input checks. Perfect answers flag the same two mistakes here. Filling gaps with archived second attempts loses eight correct finishes (3316/0/980, keeping missing). Checking all approvals with first predictions loses twelve (3312/0/984). A blank prediction is no evidence of safety.

Across the other four training conditions, keeping missing also catches two per condition with no correct loss. All catches disappear on excluding the same pair. These writers reuse votes and tickets. See JSON for each seed.

| Other writers pooled by condition | Original | Keep missing | Hold missing |
|---|---|---|---|
|plain1|3254/2/1040|3254/0/1042|3222/0/1074|
|plain2|3194/2/1100|3194/0/1102|3124/0/1172|
|compare1|3264/2/1030|3264/0/1032|3208/0/1088|
|compare2|3462/2/832|3462/0/834|3422/0/874|

Development had no flagged approvals (1121/0/31) and no external predictions here. On different operations only 54 writer episodes finished (41/0/13, no flags). The other 74 are censored. A separate scripted repair with voting covers all 128 (100/0/28, four flags, unchanged). Without voting the script scores 107/9/12. Even checking every approval with the true answer misses all nine errors. Each passes that input and fails on another. Requiring an external prediction there leaves 103/9/16.

Before promotion, freeze the queue and missing policy, collect predictions on unseen requests before grading, and test multiple distinguishing inputs. Count distinct failures and correct approvals lost.
