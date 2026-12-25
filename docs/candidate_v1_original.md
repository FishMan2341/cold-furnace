# Candidate: free fire-satellite data flags US steel, cement and lime plants whose output has collapsed
**Claim.** When the number of nights a US steel, cement or lime plant shows up as a hot spot to NASA's VIIRS sensor falls by half or more from one year to the next, its EPA-reported emissions are several times likelier to have dropped by at least a quarter (or stopped) than at other plants.

**Why it might be true.** Furnaces and kilns are hot enough to be seen at night; most CO2 in these sectors tracks fuel and limestone throughput.
**Who would use it.** Local officials, journalists, unions, researchers. EPA's public plant file ends at 2023 (checked 2026-12-25); reporting for 2025 has been postponed to March 2027 and repeal is proposed, while FIRMS is near real time.

## Frozen test (code/confirm.py)
- Data: FIRMS S-NPP country archive; GHGRP by-year workbook (Oct 2024 edition), total direct emissions.
- Plants: NAICS 3311, 3312, 3315, 3273, 3274; lower 48; not in the discovery half; not within 4 km of a discovery plant of these types.
- Heat: distinct nights with any detection within 1.5 km. Plant-year enters if the prior year had >=20 such nights and positive emissions. Years 2013-2023.
- Signal "cold": nights <= 50% of prior year. Outcome: emissions <75% of prior year, or none reported.
- Statistic: P(outcome | cold) - P(outcome | not cold).
- Inference: 5,000 permutations within industry-year (one-sided); 5,000 bootstraps resampling plants.
- **CONFIRMED only if difference >= 15 points AND bootstrap 95% lower bound > 0 AND permutation p < .01.** Otherwise FAILED. Fewer than 15 cold plant-years = inconclusive.
- Minimum effect that matters: 15 points. Secondary results (2020-23, each industry, discovery plants 2020-23) are descriptive and cannot rescue a failure.
- Do not claim it works for cement alone: discovery had 1 hit in 10.

## Power (synthetic simulation, about 600-850 plant-years)
True P(fall | cold) of 39%: 97-99%. 30%: 87-90%. 25%: 71-74%. 20%: 45-48%.

## Known limits
Most alarms are not collapses (12 of 31) and most collapses are missed (27 of 39). Emissions proxy output, not output itself. Archive data differ slightly from the live feed, so real-time performance is untested. Collapses at large plants are often already in the news.

## Run once
`sh code/unseal_download.sh` with the venv's python on PATH, from this folder.
