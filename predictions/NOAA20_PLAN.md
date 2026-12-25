# NOAA-20 comparison plan (secondary), written before opening any NOAA-20 file
Written 2026-12-25. Question: can NOAA-20 replace S-NPP in this rule?

**Data.** FIRMS NOAA-20 (`viirs-jpss1`) US country files, 2018-2025, no key. Same sites, radius, night label and rule as S-NPP. NOAA-20's available nights are counted from its own file, and years with more than 23 missing nights are dropped, with their change-years.

**Measures**
1. Site-years where either satellite has 20 or more hot nights: Spearman correlation of hot-night rates, and median ratio NOAA-20 / S-NPP.
2. Change-years where both satellites have 20 or more hot nights the year before and prior emissions are positive (2023 emissions stand in for 2024): flags by each, flags shared, Cohen's kappa.
3. Change-years up to 2023: how often each satellite's flags were followed by the EPA fall, on the same site-years. These outcomes are already known, so this is descriptive.

**NOAA-20 counts as a like-for-like replacement only if** correlation is at least .90, median ratio is between 0.80 and 1.25, and kappa is at least .60. If any fails, the README says so and the tool does not use NOAA-20 by default. Results are reported either way and never change the S-NPP list.

## Addition, written after the S-NPP outage check failed and still before opening any NOAA-20 file
- S-NPP years over the 23-night cutoff are dropped from the comparison too, so change-years 2024 and 2025 are out.
- If, and only if, all three replacement conditions hold, and NOAA-20 has 23 or fewer missing nights in the years concerned, NOAA-20's own flags for 2024 and 2025 are published as a **separate list from a different satellite**. The rule and scoring are those in `RULE.md`. Its expected hit rate is NOAA-20's own from measure 3, shown beside S-NPP's 17 of 40. If a condition fails, there is no new-year list at all.
