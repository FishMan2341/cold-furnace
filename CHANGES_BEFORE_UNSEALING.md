# Referee changes made before any holdout outcome was read (2026-12-25)
Discovery numbers from the original code were reproduced exactly: 12/31 (38.7%) against 5.1%, difference 33.6 points, interval 13.4 to 56.3.

| # | Problem found | Change |
|---|---|---|
| 1 | "Lime" was NAICS 3274, which includes gypsum wallboard plants. Two of them only looked hot because of neighbouring mills. 3273 and 3315 also admit concrete-product plants and aluminium foundries. | Scope cut to 327310, 327410, 3311, 3312, 33151 |
| 2 | Neighbouring plants shared the same detections and counted separately. One pair is listed 50 m apart, and one ID was later absorbed by the other, scoring as "stopped". | Plants under 3 km apart merged into one site |
| 3 | Any missing report counted as a collapse, including dropping under the reporting threshold, skipping a year, or a new ID. | Ambiguous endings set aside, plus a worst-case version that must also pass. None occurred in discovery |
| 4 | Satellite outages: 16 nights with no S-NPP night data in 2022, 23 in 2012, 0 to 3 in other years. | Nights divided by nights available |
| 5 | Plants with few hot nights are noisier in both measures, and the original permutation did not account for that. | Second permutation within prior-heat bands, also required |

Checked and fine: the 2020-2023 files contain only S-NPP (satellite N), VIIRS, version 2, so no newer satellite inflates counts. This was read as file metadata without linking to plants. Same-year alignment, the split, the 4 km buffer and the site-level bootstrap are sound. Regression to the mean in hot nights would create false alarms, not a false link to emissions, because the two are measured independently.

Corrected test on discovery only: cold 11/29 (37.9%), other 21/491 (4.3%), difference 33.7 points, interval 12.7 to 56.9, both p .0002. Shuffling cold years within each site gives p .0002 too, so the timing matters, not just which plants are volatile. The holdout branch and ambiguous-ending rules were tested on synthetic data made from discovery plants.

Not fixable here: company-wide or regional shocks can tie sites together, so the interval is somewhat too narrow.
