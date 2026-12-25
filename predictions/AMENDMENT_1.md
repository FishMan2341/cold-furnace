# Amendment 1: the outage cutoff (2026-12-25)
**What happened.** `RULE.md` said to flag nothing if a year has more than 23 nights without satellite data. 2024 has 25, most of them in July. Under the rule as first written, **neither 2024 nor 2025 gets any flags**. That is the result of the original plan and it stands on record.

**What was known when this was written.** The number of missing nights per year and the monthly row counts of the two new files. The tool refused both years, so no 2024 or 2025 flag, and no plant's new hot-night count, had been seen.

**Why look again.** The 23-night cutoff was my own addition, not part of the frozen test, which only divides by nights available. It was the highest value seen, not a point where the rule was shown to break.

**Check, set before running it** (`outage_check.py`). Take the calendar dates missing in 2024 and delete them from every tested year 2013-2023, then recount all flags on every site: once deleting them from the change-year (2024's position), once from the year before (2025's position). Nights available are recounted too. The cutoff is raised to 25 only if, in both positions, at least 90% of the original flags survive and new flags number no more than 10% of the original ones. If either fails, no list is published.

**If it passes,** the list is published as made under an amended cutoff, and must be described that way.

## Result: the check failed, so there is no S-NPP list
Full output in `outage_check_output.txt`. With the outage in the change-year, 65 of 68 flags survived but 13 new ones appeared (the limit was 6). With it in the year before, only 55 of 68 survived (the minimum was 62). The cutoff stays at 23 nights and S-NPP gives **no flags for 2024 or 2025**. No count of would-be flags was made.
