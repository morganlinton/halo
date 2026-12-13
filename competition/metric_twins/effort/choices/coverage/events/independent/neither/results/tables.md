# All results

Every model saw the same 384 prompts. Exact counts workflows with every label right in both orders. Coverage counts workflows with every complete or missing decision right. Correct rejections count irrelevant fields labeled neither. Useful rejections count relevant fields incorrectly labeled neither. Each error column is a count, so lower is better for useful rejections and both false report columns.

| Run | Exact /48 | Coverage /48 | Labels /384 | Correct rejections /96 | Useful rejections /288 | False complete /96 | False missing /96 |
|---|---:|---:|---:|---:|---:|---:|---:|
| base | 9 | 29 | 312 | 59 | 4 | 17 | 11 |
| previous-41 | 0 | 26 | 281 | 2 | 0 | 38 | 0 |
| balanced-41 | 0 | 30 | 287 | 4 | 0 | 33 | 0 |
| neither-41 | 0 | 12 | 96 | 96 | 288 | 0 | 96 |
| previous-42 | 3 | 28 | 282 | 8 | 0 | 38 | 0 |
| balanced-42 | 23 | 37 | 335 | 56 | 2 | 17 | 1 |
| neither-42 | 24 | 34 | 334 | 69 | 17 | 13 | 8 |
| previous-43 | 0 | 21 | 274 | 1 | 0 | 34 | 6 |
| balanced-43 | 3 | 18 | 288 | 77 | 47 | 16 | 39 |
| neither-43 | 0 | 12 | 96 | 96 | 288 | 0 | 96 |

## Extra neither practice minus each control

Negative changes in errors favor extra practice. Positive changes in exact workflows favor extra practice. Each cell shows the mean count difference and a descriptive 95% interval from 10,000 resamples of 48 workflows. Each draw keeps both orders, both questions and all seeds together. The interval describes this quiz mix and does not capture variation from retraining. Original Glimmer ran once. The previous models used fewer updates.

| Control | False complete /96 | False missing /96 | Exact /48 | Rule |
|---|---:|---:|---:|---|
| balanced | -17.67 (-24.00 to -11.67) | +53.33 (+42.33 to +65.00) | -0.67 (-3.00 to +1.67) | fail |
| base | -12.67 (-20.67 to -5.67) | +55.67 (+43.67 to +68.00) | -1.00 (-6.00 to +3.67) | fail |
| previous | -32.33 (-43.33 to -22.00) | +64.67 (+51.33 to +78.33) | +7.00 (+4.67 to +9.33) | context only |

## Training budgets

| Run | Attended tokens | Supervised tokens |
|---|---:|---:|
| previous-41 | 17450 | 1008 |
| balanced-41 | 34838 | 2016 |
| neither-41 | 34654 | 2016 |
| previous-42 | 17450 | 1008 |
| balanced-42 | 34838 | 2016 |
| neither-42 | 34654 | 2016 |
| previous-43 | 17450 | 1008 |
| balanced-43 | 34838 | 2016 |
| neither-43 | 34654 | 2016 |
