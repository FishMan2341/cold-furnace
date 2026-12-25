# Data files
CSV files are UTF-8 with a header row. Empty means unknown or not applicable. Counts and flags are derived from NASA FIRMS and EPA data; no raw detections are included.

## sites.csv, one row per site
`site_id` smallest EPA plant id in the site. `name`, `state`, `latitude`, `longitude` of its largest emitter. `industry` steel, cement or lime, taken from the member with the largest 2012 emissions, as in the frozen test. `plants` every plant name and EPA id, separated by `; `. `test_group` is `held_out` (in the frozen test) or `discovery_side`.

## site_years.csv, one row per site and year, S-NPP, 2012-2025
| Column | Meaning |
|---|---|
| `site_id`, `year` | key |
| `hot_nights` | nights with a detection within 1.5 km |
| `nights_available` | nights the satellite had any US data |
| `emissions_t` | EPA-reported tonnes CO2 equivalent, empty after 2023 or if there was no report |
| `status` | `tested` rule applied; `conditional` applied, but the year before has no EPA figure yet; `not_tested` too few hot nights or no report the year before; `year_not_supported` too many nights lost |
| `flag` | 1 heat signal fell by half or more, 0 it did not, empty if the rule was not applied |
| `outcome` | `fell` emissions down 25% or more, or no report; `held`; `set_aside` ambiguous ending; `pending` EPA has not published |
| `note` | reason for a status or for setting a row aside |

2023 counts are one night higher than in the frozen `out/panel_hold.csv` for 14 site-years, because the night of 31 December sits in the 2024 file. No flag or outcome changes.

## noaa20/
The same `sites.csv`, `site_years.csv` and `coverage.json` for NOAA-20, 2018-2025. Change-years 2018 and 2019 are not supported: its 2018 file lacks 90 nights.

## new_flags.csv, the 2024 and 2025 list (NOAA-20)
Site columns as above, plus `hot_nights_before`, `hot_nights`, `status`, and:
- `early_outcome` `fell`, `held` or `pending`, from an unofficial copy of EPA's 2024 reports; `early_change` is the fractional change in emissions on 2023; `early_source` names the copy.
- `hand_check` `confirmed` (news or company report of a cut or stop), `contradicted`, `weak_support` (only an unsupported line on Wikipedia) or `nothing_found`; `hand_note`; `hand_links` separated by spaces. For `nothing_found`, the link is background on the plant.

Wording for any page using this file: "satellite heat signal fell". Do not say a named plant closed because of a flag.

## JSON
- `coverage.json` nights available and missing, file versions, and whether flags are supported, per year.
- `test_summary.json` the frozen test, the discovery-side years and the 2024 early check.
- `noaa20_comparison.json` the planned comparison of the two satellites.
