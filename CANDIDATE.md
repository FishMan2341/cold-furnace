# Frozen claim and test (version 2)
**Claim.** When the number of nights NASA's S-NPP VIIRS sensor detects heat within 1.5 km of a US steel, cement or lime plant falls by half or more from one year to the next, the plant's EPA-reported emissions are far likelier to have dropped by at least 25%, or stopped, than at other plants.

**Unit.** Site-year: plants less than 3 km apart are one site (emissions summed, hot nights pooled). NAICS 3311, 3312, 33151 (steel), 327310 (cement), 327410 (lime), lower 48 states.
**Holdout.** Sites with no discovery-half plant and none within 4 km. Change-years 2013-2023.
**Entry.** Prior year had at least 20 hot nights and positive emissions.
**Cold.** Hot nights per available night at or below half the prior year's.
**Outcome.** Emissions below 75% of the prior year, or no report, unless the ending is ambiguous.
**Ambiguous endings.** No report after a year under 25,000 t; no report, but a later year back at 75% or more; a new facility ID within 3 km that takes over the emissions. Set aside in the primary test, and counted AGAINST the claim in a worst-case test.

**PASS only if all of these hold, in both the primary and the worst-case version:**
1. difference in fall rates of at least 15 points
2. lower end of the 95% site-bootstrap interval above 0
3. permutation p below .01 within industry-year
4. permutation p below .01 within industry x prior-heat band (20-39, 40-99, 100+)

Fewer than 15 cold site-years is inconclusive. Everything else (periods, industries, the original v1 specification, discovery-side sites 2020-23) is descriptive and cannot rescue a failure.
