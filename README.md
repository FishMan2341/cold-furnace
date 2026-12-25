# cold-furnace
Does a sharp drop in satellite-detected night heat flag US steel, cement and lime plants whose reported emissions collapsed?

- `CANDIDATE.md` the frozen claim and pass rule
- `CHANGES_BEFORE_UNSEALING.md` faults found and fixed before the holdout was opened
- `RESEARCH_LEDGER.md` everything else that was tried
- `docs/` the original split, log and candidate
- `code/confirm.py` the test; `code/run_holdout.sh` the single run
- tags: `test-freeze` before the holdout was opened, `test-result` after

Data, not included: NASA FIRMS S-NPP country archive (https://firms.modaps.eosdis.nasa.gov/country/) into `raw_disc/firms` (2012-2019) and `raw_sealed/firms` (2020-2023), and EPA GHGRP `ghgp_data_by_year_2023.xlsx` (https://www.epa.gov/ghgreporting/data-sets) into `raw_disc/ghg`. `INPUT_SHA256.txt` has the checksums.

We acknowledge the use of data from NASA's Fire Information for Resource Management System (FIRMS), part of LANCE. FIRMS data are provided "as is"; NASA's disclaimer applies: https://firms.modaps.eosdis.nasa.gov/download/Readme.pdf
