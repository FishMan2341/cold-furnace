# Result: PASS (single run, 2026-12-25)
Frozen at tag `test-freeze` (GitHub release time 18:18:55 UTC), run at 18:19 UTC. Full output: `out/holdout_run_output.txt`.

| | Heat halved | Other site-years |
|---|---|---|
| Emissions down 25% or more, or stopped | 13 of 25 (52.0%) | 21 of 566 (3.7%) |

Difference 48.3 points, 95% site-bootstrap interval 27.5 to 70.7. Permutation p .0002 (the smallest 5,000 shuffles can give) in both versions. 70 sites, 591 site-years. No ambiguous endings occurred, so the worst-case version is identical.

# After the fact (not part of the test)
- **Independent code** (`posthoc/independent_check.py`) gives the same 13/25 and 21/566.
- **Original v1 rules:** 13/27 against 24/603, difference 44.2 points, interval 23.8 to 65.1.
- **Misses:** 21 of 34 big falls (62%) were not flagged. **False alarms:** 12 of 25 flags, or 2.2% of site-years without a big fall. Nine of the 12 did fall, by 7 to 24%.
- **Industry:** steel 5/10 flags correct, lime 5/11, cement 3/4. Cement's interval includes zero.
- **Period:** 2013-19 7/13, 2020-23 6/12. Discovery-side sites in 2020-23 were weaker at 4/15 against 3.4%.
- **Baselines** on the 504 site-years with a prior change: 17 heat flags found 11 falls. The 17 biggest falls of the year before found 4, the smallest plants 2, the worst industry-years 0. Ranking score (AUC) over all site-years: heat .82, industry-wide change .59; last year's change .52 where defined.
- **Low counts:** 18 of 25 flags came from plants with only 20 to 39 hot nights the year before.
- **Repeated sites:** the 25 flags come from 20 sites and the 13 hits from 12. Each site's first flag only: 11 of 20 against 21 of 566.
- **Cutoffs** (release audit, own code): counting falls of 30% or more, 13 of 25 against 10 of 566. Resampling whole companies gives an interval of about 25 to 69 points, whole years 23 to 72.
- **Hand checks:** see the table.

| Plant, year | Flag | Public record |
|---|---|---|
| AK Steel Ashland KY 2016 | hit | Blast furnace idled from December 2015: https://www.aist.org/ak-steel-temporarily-idles-kentucky-steel-works |
| Hanson Permanente CA 2020, 2021 | hits | Kiln not run since April 2020: https://sanjosespotlight.com/santa-clara-county-cupertino-palo-alto-cement-facility-plant-quarry-shuttering-for-good/ |
| Republic Steel Lackawanna NY 2023 | hit | Owner said in August 2023 it would idle the mill indefinitely: https://www.wgrz.com/article/money/business/republic-steel-owner-to-idle-lackawanna-steelmaking-mill/71-c40ff5d0-4dc1-4adf-bc60-0d4e45e1f74f |
| Felman WV 2013 | hit | Furnaces idled, over 140 laid off: https://www.manufacturing.net/home/news/13145233/idled-west-virginia-plant-back-in-business |
| US Steel Irvin PA 2020 | hit | Reduced running in the pandemic: https://post-gazette.com/business/pittsburgh-company-news/2020/04/30/U-S-Steel-posts-another-loss-in-first-quarter-Stelco-Mon-Valley-Edgar-Thomson/stories/202004300173 |
| Georgetown SC 2015 | false alarm | Mill really closed August 2015; emissions fell only 12% that year: https://aist.org/arcelormittal-finalizes-south-carolina-rod-mill-closure |
| TimkenSteel Canton OH 2021 | false alarm | Owner said the Harrison melt shop would be idled in early 2021; site emissions rose: https://www.news5cleveland.com/news/local-news/akron-canton-news/timkensteel-idling-harrison-plant-in-canton-potentially-impacting-100-jobs |
| Toledo HBI 2022, Charter Steel WI 2022 | false alarms | Nothing found |
| Mercer Lime 2016, Millersville 2015, Millard 2019, Wheatland Council 2020, Redding 2016 | hits | No public confirmation found |

# Limits
- Both halves come from the same country, sensor and program. This is one confirmation, not a general law.
- The flag uses the full year's heat, so it describes the same year and is not a forecast.
- S-NPP stopped on 2 November 2026. Live use needs NOAA-20 or NOAA-21, which this test did not cover.
- Georgetown closed in 2015 and filed no emissions reports for 2016 to 2018, yet its site still showed 12 to 15 hot nights a year, so a neighbour or other source can hide or mimic a plant.
