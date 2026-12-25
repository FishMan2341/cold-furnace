"""Single early check of the 2024 flags against the Environmental Integrity Project's copy of 2024 EPA reports.
Usage: python predictions/score_2024.py CACHE_DIR EIP_WORKBOOK OUT_DIR
Get the workbook by hand from https://environmentalintegrity.org/2024-greenhouse-gas-reporting-program-data/"""
import json
import sys

import numpy as np
import pandas as pd

from coldfurnace import build, rule, sources

cache, book, out = sys.argv[1:4]
old = build.load_plants(sources.epa_workbook(cache))
new = pd.read_excel(book, sheet_name="Direct Point Emitters", header=3).rename(columns={
    "GHGRP ID": "id", "Facility Name": "name", "State": "state", "Latitude": "lat", "Longitude": "lon",
    "Primary NAICS Code": "naics", "Total reported direct emissions": 2024}).set_index("id")
assert new.index.is_unique
everyone = old.join(new[2024])
fresh = new.loc[~new.index.isin(old.index) & new.lat.notna(), ["name", "state", "lat", "lon", "naics", 2024]]
everyone = pd.concat([everyone, fresh[~fresh.state.isin(rule.NOT_LOWER_48)]])
plants = build.add_sites(old).join(new[2024])  # sites stay as they were when the list was frozen
em = plants.groupby("site")[list(range(2012, 2025))].sum(min_count=1)

t = pd.read_csv("coldfurnace/data/noaa20/site_years.csv")
t = t[(t.year == 2024) & (t.status == "tested")].merge(pd.read_csv("coldfurnace/data/sites.csv")[["site_id", "name", "state", "industry", "test_group"]], on="site_id")
listed = pd.read_csv("predictions/flags_frozen.csv")
assert set(t.site_id[t.flag == 1]) == set(listed.site_id[listed.year == 2024])
t["emissions_2023_t"] = t.site_id.map(em[2023])
t["emissions_2024_t"] = t.site_id.map(em[2024])
res = [build.outcome(plants, everyone, em, s, 2024, last=2024) for s in t.site_id]
t["outcome"], t["note"] = [r[0] for r in res], [r[1] for r in res]
t["change"] = (t.emissions_2024_t / t.emissions_2023_t - 1).round(3)
k = t[t.outcome != "set_aside"].reset_index(drop=True)
c, b = (k.flag == 1).values, (k.outcome == "fell").values
gap = b[c].mean() - b[~c].mean()
rng = np.random.default_rng(20261225)
boot = []
for _ in range(5000):
    i = rng.integers(0, len(k), len(k))
    if c[i].any():
        boot.append(b[i][c[i]].mean() - b[i][~c[i]].mean())
low, high = np.percentile(boot, [2.5, 97.5])
groups, more = list(k.groupby("industry").indices.values()), 0
for _ in range(5000):
    z = b.copy()
    for g in groups:
        z[g] = rng.permutation(z[g])
    more += z[c].mean() - z[~c].mean() >= gap - 1e-12
r = {"source": "EPA 2024 reports obtained and posted by the Environmental Integrity Project (unofficial copy)", "year": 2024, "satellite": "noaa20",
     "sites": len(k), "set_aside": int((t.outcome == "set_aside").sum()), "sites_without_2024_report": int(t.emissions_2024_t.isna().sum()),
     "flags": int(c.sum()), "flags_followed_by_fall": int(b[c].sum()), "not_flagged": int((~c).sum()), "not_flagged_but_fell": int(b[~c].sum()),
     "gap": round(gap, 3), "interval": [round(low, 3), round(high, 3)], "permutation_p_within_industry": round((more + 1) / 5001, 4),
     "repeat_of_finding": bool(c.sum() >= 5 and gap >= .15 and low > 0)}
json.dump(r, open(f"{out}/score_2024.json", "w", newline="\n"), indent=1)
print(json.dumps(r, indent=1))
show = t[(t.flag == 1) | (t.outcome != "held")].sort_values(["flag", "outcome"], ascending=False)
show = show[["site_id", "name", "state", "industry", "test_group", "flag", "outcome", "note", "emissions_2023_t", "emissions_2024_t", "change"]]
show.to_csv(f"{out}/score_2024_sites.csv", index=False, lineterminator="\n")
print(show.to_string())
later = listed[listed.year == 2025]
print("2025 flags, 2024 emissions:", {int(s): (None if pd.isna(em.at[s, 2024]) else round(float(em.at[s, 2024]))) for s in later.site_id})
