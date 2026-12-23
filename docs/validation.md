# Validation and interpretation

A clean run of all five notebooks on the pinned packages reproduced the cleaned cohort and the deterministic report CSVs exactly. The model and scenario CSVs depend on gradient boosting, which varies slightly by platform and library version (capture between 38.6% and 39.2%, ROC AUC between 0.670 and 0.671). Run `python scripts/validate.py` from the project root to repeat the checks on the supplied data.

| Check | Result |
| --- | --- |
| Eligibility | 101,766 source rows less 2,423 death or hospice discharges and three remaining unknown or invalid gender records yielded 99,340 stays. |
| Record linkage | Encounter IDs are unique and align across eligible source records, the encounter table and risk scores. Dimension keys are unique and cover the corresponding fact keys. |
| Outcome | 11,314 source records carry the label `<30`. Later returns and no recorded return both count as negatives. |
| Repeated stays | The lowest eligible encounter ID per patient gives 6,285 returns among 69,987 patients. This is a proxy for first observed stay. |
| Predictions | Each decile contains 9,934 stays. Recalculated ROC AUC and average precision agree with the reported values within 0.001. |
| Scenarios | The validator recounts returns at each coverage level and recomputes each sensitivity cell. |

## Why the counts differ by two

The model assigns deciles before rounding. The top two deciles include 4,409 returns. The scenario notebook ranks scores exported to four decimals. Ties at the cutoff change which stays enter the top 19,868 and yield 4,411 returns. Both estimates capture 39.0% of returns. Use the scenario count for cost calculations.

## Reading the report

The seven [page previews](screenshots/) show the saved report state. The Insights cards respond to slider changes. The sensitivity matrix varies follow-up cost and effectiveness at fixed 20% coverage and $15,000 per return.

At 25% assumed effectiveness and $500 per follow-up, the calculation is 4,411 × 0.25 × $15,000 − 19,868 × $500 = **$6,607,250**. It assumes one follow-up per flagged stay. Repeat stays can generate multiple follow-ups for one person.

The data describe historical encounters. Patient-grouped cross-validation measures performance within this dataset. It cannot establish performance in a new hospital or time period. The analysis estimates associations and hypothetical costs. It does not establish intervention effects.


## Known limits

- Scores are rounded to four decimals, so ties at a cutoff make the exact returns count order dependent (for example 6,967 or 6,965 at 40%).
- Confidence intervals and chi-square tests treat each stay as independent although stays come from 69,987 patients; the one-encounter-per-patient check is the more conservative read.
- Heatmap cells with fewer than about 50 stays (left against advice with three or more prior admissions) are unstable.
