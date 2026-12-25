# New-year rule, written before any 2024 or 2025 satellite count was made
Written 2026-12-25. Only file names, sizes and dates had been looked at. The rule is the frozen one in `CANDIDATE.md`. Nothing is tuned.

**Input.** NASA FIRMS S-NPP VIIRS country files for 2012-2025, no key needed, and EPA's 2023 workbook for plant list, positions and emissions.
**Sites.** As frozen: NAICS 3311, 3312, 33151, 327310, 327410, lower 48 states, plants under 3 km apart merged.
**Hot night.** A night with at least one night-time detection within 1.5 km of a plant in the site.
**Flag.** At least 20 hot nights the year before, and hot nights per available night at or below half the year before.
**Available night.** A night with at least one S-NPP night detection anywhere in the US file between 24 and 50 degrees north.

## What the old rule did not have to face
- **Emissions the year before.** The frozen rule needs them to be positive. For 2024 that is checked with EPA's 2023 figures. For 2025 EPA has published nothing for 2024, so a 2025 flag is **conditional**: it needs positive 2023 emissions now, and is withdrawn if 2024 emissions turn out missing or zero.
- **Outages and partial years.** The worst year in the test had 23 nights without data (2012). A change-year is supported only if it and the year before each have 23 or fewer. Otherwise nothing is flagged.
- **2026.** No country file exists and S-NPP stopped on 2 November, so 2026 gets no flags.
- **31 December.** The satellite passes after midnight, so that night sits in the next year's file. With the 2024 file added, 2023 can gain one night. The last night of 2025 is missing and counts as an outage night. Frozen results for 2013-2023 stay as they are; any difference is reported.
- **Near-real-time rows.** If a file has any, its flags are marked provisional.

## Expected hit rate
A hit means emissions below 75% of the year before, or no report, with the frozen set-aside rules.
- Held-out sites in the test: 13 of 25 (52%), interval 31% to 75%.
- Sites on the discovery side, in years nobody had looked at (2020-23): 4 of 15 (27%).
- The list covers both kinds of site, so the honest central guess is the two together: **17 of 40, about 43%**. More than half the flags may well be wrong.
- Sites not flagged: about 3 to 4 in 100 fall that much anyway.

## Scoring
Each year is scored once with EPA reports. The Environmental Integrity Project posted 2024 reports it got from EPA by a records request. At the time of writing only that page's description of its files was read, and no plant's 2024 figure was seen. Once the list is committed and pushed, its 2024 part will be scored once against that copy, if it opens without an account. This is an early check on an unofficial copy. It counts as a repeat of the finding only if there are at least 5 scored flags, the gap in fall rates is at least 15 points and the site-bootstrap interval stays above zero. Any other result is reported as it falls. EPA changed the warming values used for methane and other gases in 2024, which matters little where carbon dioxide dominates.
