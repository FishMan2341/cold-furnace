# Log of hypotheses (every one, including failures)
A1-A16. NO2 work week. H: hybrid work made Friday (and Monday) air relatively cleaner than Tue-Thu in 2022-23 vs 2016-19.
 262 urban/suburban monitors, 86 metros, discovery states. 4 windows (day, am, mid, pm) x 4 contrasts (Mon, Fri, Sat, Sun). ALL 16 NULL.
 Friday all-day shift -0.6% (se 1.4); Friday morning +0.9% (se 1.8). Largest |z| about 1.0.
 Judgement: DROP. Back-of-envelope realistic effect (<1%) is below detectable size, so even the null says little.

## Study B: FIRMS VIIRS night heat vs EPA GHGRP emissions (discovery plants, 2012-2019)
B1 All facility types, yearly change in hot nights vs change in emissions: Spearman +.20 (weak).
B2-B7 By industry (1.5 km, >=20 hot nights prior year): steel +.50, lime +.46, cement +.36, nonferrous +.41 (n=27), refining +.17, chemicals -.04, oil/gas +.11 (n=48), glass -.25 at the 10-night cutoff (n=12). FAILS for refining, chemicals, oil/gas, glass.
B8 18 variants: radius 1/1.5/2 km x minimum 10/20/40 nights x nights vs radiative power. Stable; no gain from radiative power.
B9 CANDIDATE: heat halves -> 38.7% of plant-years show emissions down >=25% or stop reporting vs 5.1% otherwise (31 cold of 563 plant-years, 96 plants). Industries (steel, cement, lime) were chosen AFTER B2-B7.
B10 27 variants of radius/minimum/threshold: 32-67% vs 4-6%. B11 5 fall cutoffs: >=10% 74 vs 22; >=20% 48 vs 8; >=50% 19 vs 1.
B12 By industry at the frozen settings: steel 7/15, lime 4/6, CEMENT ONLY 1/10 (vs 3.7%).
B13 AUC: heat .755; heat net of industry-year median .723; last year's emissions change .45-.55; industry-year median emissions change known only in hindsight .726; size .58.
B14 Placebos: heat change one year early/late, AUC .51/.50. Permutation within industry-year p=.0005.
B15 Isolated plants only: 43% vs 2.8%. B16 Jan-Jun heat only: 24% vs 5% (weaker); Jan-Sep: 36% vs 5%.
B17 Recall: only 12 of 39 large falls (31%) are flagged. B18 Elasticity .27 (se .05); R2 .13 -> .29.
Blocked: EIA files returned 403, not pursued. Hits come from 10 distinct plants.
Counted hypotheses: 16 NO2 contrasts + 8 industry relations (incl. all) = 24; plus about 60 robustness variants.
