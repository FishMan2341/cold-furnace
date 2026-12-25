# Split (written before any outcome was looked at)  2026-12-25
## Study A: the work week as seen by EPA NO2 monitors (AQS hourly_42602, keyless, US public domain)
- States stratified by Census region, ordered by sha256('sensors-split-v1|'+state), alternated (code/split.py).
- DISCOVERY: discovery states, 2016-2019 and 2022-2023 (2020-21 only as described context).
- HOLDOUT (sealed): holdout states, all years; plus discovery states 2024 onward. UK AURN data: sealed, all years.
- National files contain both halves; the loader drops holdout rows on read, before any statistic is computed.
## Study B: satellite heat (FIRMS VIIRS S-NPP, keyless) vs EPA GHGRP facility emissions
- Facilities split by sha256 parity (fac_disc).
- DISCOVERY: discovery facilities, change-years through 2019. HOLDOUT: other facilities, all years; all facilities 2020+.
## Rule
Holdout outcomes may be counted for availability (monitor/facility counts from metadata) but never averaged, plotted or modelled.
