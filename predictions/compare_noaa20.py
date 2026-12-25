"""Run the comparison in NOAA20_PLAN.md.
Usage: python predictions/compare_noaa20.py SNPP_DIR NOAA20_DIR OUT_JSON"""
import json
import sys

import pandas as pd

from coldfurnace.rule import MAX_MISSING_NIGHTS, MIN_PRIOR_NIGHTS

tables, cover = [], []
for d in sys.argv[1:3]:
    tables.append(pd.read_csv(f"{d}/site_years.csv").set_index(["site_id", "year"]))
    cover.append({int(y): v["nights_missing"] for y, v in json.load(open(f"{d}/coverage.json"))["years"].items()})
good = [y for y in cover[1] if all(c.get(y, 999) <= MAX_MISSING_NIGHTS for c in cover)]
m = tables[0].add_suffix("_s").join(tables[1].add_suffix("_n"), how="outer")
m = m[m.index.get_level_values("year").isin(good)]
m[["hot_nights_s", "hot_nights_n"]] = m[["hot_nights_s", "hot_nights_n"]].fillna(0)
avail = [m.index.get_level_values("year").map({y: t.nights_available.xs(y, level="year").iloc[0] for y in good}) for t in tables]
rs, rn = m.hot_nights_s / avail[0], m.hot_nights_n / avail[1]
use = m[["hot_nights_s", "hot_nights_n"]].max(axis=1) >= MIN_PRIOR_NIGHTS
rho = rs[use].rank().corr(rn[use].rank())
ratio = (rn[use & (rs > 0)] / rs[use & (rs > 0)]).median()
f = m[(m.status_s == "tested") & (m.status_n == "tested")]
a, b = f.flag_s == 1, f.flag_n == 1
agree, chance = (a == b).mean(), a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
kappa = (agree - chance) / (1 - chance)
k = f[f.outcome_s.isin(["fell", "held"])]
fall = k.outcome_s == "fell"


def score(flag):
    return {"flags": int(flag.sum()), "followed_by_fall": int((flag & fall).sum()),
            "not_flagged": int((~flag).sum()), "not_flagged_but_fell": int((~flag & fall).sum())}


r = {"plan": "predictions/NOAA20_PLAN.md", "role": "secondary", "nights_missing_noaa20": cover[1], "years_compared": good,
     "site_years_compared": int(use.sum()), "rate_correlation": round(rho, 3), "median_rate_ratio_noaa20_to_snpp": round(ratio, 3),
     "change_years": sorted(f.index.get_level_values("year").unique().tolist()), "flag_site_years": len(f),
     "flags_snpp": int(a.sum()), "flags_noaa20": int(b.sum()), "flags_shared": int((a & b).sum()), "kappa": round(kappa, 3),
     "outcomes_snpp": score(k.flag_s == 1), "outcomes_noaa20": score(k.flag_n == 1)}
r["conditions"] = {"correlation_at_least_0.90": bool(rho >= .9), "ratio_0.80_to_1.25": bool(.8 <= ratio <= 1.25), "kappa_at_least_0.60": bool(kappa >= .6)}
r["replacement"] = all(r["conditions"].values())
json.dump(r, open(sys.argv[3], "w", newline="\n"), indent=1)
print(json.dumps(r, indent=1))
