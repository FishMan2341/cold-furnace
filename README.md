# cold-furnace
**[Live page](https://fishman2341.github.io/cold-furnace/)**, with every plant's history and the open 2025 list.

When the number of nights a satellite saw heat at a US steel, cement or lime site fell by half or more in a year, EPA-reported emissions had fallen by at least 25%, or stopped, 13 of 25 times, against 21 of 566 otherwise. That was a single test on sites held back from the exploration, with the rule frozen first ([result](RESULT.md)).

A flag means **the satellite heat signal fell**. It does not show that a plant closed or did anything wrong, and about half the flags are wrong.

## Quick start
Needs Python 3.11 or newer. The derived data ships with the tool, so nothing is downloaded.

```
git clone https://github.com/FishMan2341/cold-furnace
cd cold-furnace
pip install .
cold-furnace flags 2020
cold-furnace flags 2025 --satellite noaa20
cold-furnace history Georgetown
```

`history` takes a plant's EPA id or part of its name. `flags` takes `--csv`. To rebuild the tables from the public sources, with no key or account (about 600 MB of traffic, one file kept at a time):

```
cold-furnace rebuild --out my-data --cache my-cache
cold-furnace flags 2020 --data my-data
```

Tests: `pip install .[test]`, then `python -m pytest`.

## How it works
1. Take the plants EPA lists as steel mills and steel foundries, cement plants or lime plants in the lower 48 states. Plants under 3 km apart count as one site.
2. Count the nights each year with at least one VIIRS detection within 1.5 km, divided by the nights the satellite was working.
3. Flag a site if it had 20 or more hot nights the year before and the rate fell to half or less.
4. Compare with emissions reported to EPA for the same year.

## Predictions for 2024 and 2025
EPA's own files stop at 2023. The [open list](predictions/LIST.md) has 8 sites for 2024 and 6 for 2025. It was committed before any later emissions figure or news was looked up (tag `new-year-flags`).

- **It uses NOAA-20, not the satellite in the test.** S-NPP lost 25 nights in 2024, more than the 23 allowed in advance. A check on whether to relax that limit failed, so S-NPP flags neither year ([what happened](predictions/AMENDMENT_1.md)).
- **Expected hit rate: about 33 to 45%.** NOAA-20's flags for 2020-23 were right 8 of 23 times on the site-years both satellites could judge, and 9 of 27 times on all of its own. S-NPP's were right 17 of 40 times once sites from the exploration half are added for years nobody had looked at.
- **Early check of 2024: 5 of 8 right, against 4 of 129 sites not flagged.** The gap is 59 points, with a 95% interval of 23 to 98. This uses EPA reports the Environmental Integrity Project got through a records request, not an EPA release. One hit and one miss only just count, both at 25.1%; with a slightly stricter cutoff it would be 4 of 8 against 3 of 129. This tests a new year, not new plants: 135 of the 137 sites are in the earlier data, and 4 of the 8 flagged ones are from the exploration half. The copy holds 2024 only, so it could not be compared with EPA's own files for an overlapping year.
- **Hand checks of the 14 flags.** News confirms 2, both steel mills their owner idled in mid-2025. One has weak support from Wikipedia. Nothing was found for the other 11, and nothing contradicted a flag.
- **2025 is still open.** All six 2025 sites had positive 2024 emissions in that copy, so the condition on them is met.
- **2025 may never be scored.** EPA [proposed ending the program](https://www.epa.gov/system/files/documents/2025-09/reconsideration-of-ghgrp-proposal-fact-sheet.pdf) for most industries, steel, cement and lime included, after the 2024 reports. The deadline for 2025 reports has been put back again, [to 10 March 2027](https://www.epa.gov/ghgreporting/rulemaking-notices-ghg-reporting).

There are no 2026 flags. No yearly file exists, and S-NPP data [ended on 2 November 2026](https://www.nesdis.noaa.gov/news/cessation-of-suomi-national-polar-orbiting-partnership-s-npp-data-users-onafter-november-01-2026).

## Can NOAA-20 take over?
It met all three conditions set before its files were opened ([plan](predictions/NOAA20_PLAN.md), [numbers](coldfurnace/data/noaa20_comparison.json)). Over 823 site-years the hot-night rates correlate at .99, and NOAA-20 sees about 4% more. Flags agree less well: of 26 S-NPP and 23 NOAA-20 flags for 2020-23, 18 are the same (kappa .72). Sites near the cutoff can flip between satellites. This was a secondary comparison.

## What it misses
- **Most big falls.** In the test 21 of 34 falls got no flag. In 2024 it missed two large US Steel sites whose reported emissions fell by about 80%.
- **Small or cool plants.** Sites with under 20 hot nights a year are never judged.
- **Shared heat.** A neighbour can hide a stop. The Georgetown, South Carolina mill closed in 2015 and filed no emissions reports for 2016 to 2018, yet its site still showed 12 to 15 hot nights a year. (It [restarted in 2018](https://foxbusiness.com/markets/south-carolina-steel-plant-reopened-by-uk-industrialist-avoiding-tariffs) and reported again for 2019.)
- **Timing.** The flag covers the same calendar year as the emissions. It is not a forecast.
- **Small numbers.** 25 flags in the test, at 20 sites, and 8 in the 2024 check, all in one country. Counting only each site's first flag, the test gives 11 of 20.

## Data files
Small CSV and JSON files are in [`coldfurnace/data`](coldfurnace/data), described in [SCHEMA.md](coldfurnace/data/SCHEMA.md).

## Prior work
Finding industrial heat with VIIRS is not new, and neither is reading its yearly changes as activity.
- [Ma and others 2024](https://doi.org/10.1038/s41597-024-03461-3) map 25,544 sources worldwide for 2012-2021. A source counts as not operating in a year with zero detections, and more detections than the year before are read as higher output.
- [Their China dataset for 2012-2023](https://doi.org/10.11834/jrs.20265406) uses the same definition. The full text of the [2012-2021 version](https://doi.org/10.1002/gdj3.259) could not be opened; only its abstract was read.
- [Liu and others 2018](https://doi.org/10.1016/j.rse.2017.10.019) and [Elvidge and others 2023](https://doi.org/10.3390/rs15194760) catalogue industrial heat sources with VIIRS Nightfire.

- [Climate TRACE](https://www.climatetrace.org/news/views-from-above-posco-gwangyang-steel-plant) turns satellite heat at steel plants into estimates of their output.

The papers read in full do not check drops in heat against emissions reported by each plant. I found no earlier published hit rate against plant-reported emissions.

## How this was found
AI agents did the research and the coding, including the choice of idea, the tests and this text. The idea was picked from a search of about 97 hypotheses in five areas. The [research ledger](RESEARCH_LEDGER.md) counts the failures and the four areas never tested. The frozen test is in `CANDIDATE.md`, `code/` and `out/`, at tags `test-freeze` and `test-result`.

## Credits and data terms
- **NASA FIRMS.** We acknowledge the use of data and/or imagery from NASA's Fire Information for Resource Management System (FIRMS) (https://earthdata.nasa.gov/firms), part of NASA's Land, Atmosphere Near real-time Capability for Earth observations (LANCE) (https://earthdata.nasa.gov/lance) and NASA's Earth Science Data and Information System (ESDIS). The data come "as is", and [NASA's disclaimer](https://www.earthdata.nasa.gov/data/projects/lance/disclaimer) applies. NASA does not endorse this project.
- **US EPA** [Greenhouse Gas Reporting Program](https://www.epa.gov/ghgreporting/data-sets), as reported by the plants. EPA does not endorse this project.
- **2024 reports:** EPA data [obtained and posted by the Environmental Integrity Project](https://environmentalintegrity.org/2024-greenhouse-gas-reporting-program-data/). Its workbook is not copied here.
- **Licence.** MIT covers the code only. The NASA, EPA and Environmental Integrity Project data, and figures derived from them, stay under their sources' terms. The site's fonts are under the SIL Open Font License.
