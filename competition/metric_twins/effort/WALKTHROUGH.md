# A 90-second demonstration

Use the held-out explorer. These examples were chosen after scoring to illustrate a win and a remaining error. The grid shows every pair.

**0–15 seconds. Start with an easy log.** A coding team asks how many tickets passed tests and how many reviewers approved. Look at Finch on high effort. Original Glimmer says seven for both. Both answers match. Open its SQL. Both queries count tickets with a first attempt.

**15–30 seconds. Change the log.** Keep the questions and SQL fixed. Now five tickets passed tests and reviewers approved only two. Glimmer still says seven twice. Both queries run. A dashboard could publish both numbers without an error message.

**30–40 seconds. Try trained Glimmer.** Halo trained a small adapter on synthetic examples. It now uses the test flag for one question and the human review flag for the other. Show the five and the two, then open the underlying attempts.

**40–65 seconds. Compare ordinary and twin training.** Finch high made 15 attempts on seven tickets. Four attempts passed on four different tickets. Both models get the attempt rate right. Ordinary training sums distinct flags and says only one in seven tickets passed. Twin training counts successful ticket IDs and gets four in seven. That is a change from 14% to the correct 57% on the same data.

**65–75 seconds. Find a remaining error.** Ask about cost. The trained model reports 34.4 cents where the full bill per successful ticket is 144 cents. Show the reference and the query.

**75–90 seconds. Return to the grid.** Original Glimmer solved four of 24 held-out pairs. The adapter selected before this quiz solved fourteen. Each point requires both answers on four versions of the log. Across three matched training seeds, twins gained four pairs, tied, then gained two. Every gain involved success rates. Development had favored ordinary training. The data are fictional.
