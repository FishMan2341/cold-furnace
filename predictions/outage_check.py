"""Would the 2024 outage have changed past flags? See AMENDMENT_1.md. Prints no 2024 or 2025 site count.
Usage: python predictions/outage_check.py CACHE_DIR"""
import sys

import pandas as pd

from coldfurnace import build, rule, sources

cache = sys.argv[1]
plants = build.add_sites(build.load_plants(sources.epa_workbook(cache)))
hot, seen = [], []
for y in range(2012, 2026):
    v, _ = build.read_detections(f"{cache}/snpp/{y}.csv", ("N",))
    seen.append(pd.Series(v.night.unique()))
    if y < 2024:
        hot.append(build.site_nights(v, plants))
hot = pd.concat(hot).drop_duplicates()
seen = pd.DatetimeIndex(pd.concat(seen).unique())
gaps = pd.date_range("2024-01-01", "2024-12-31").difference(seen).strftime("%m-%d")
print("dates missing in 2024:", " ".join(gaps))


def tally(nights, sites=None):
    if sites is None:
        return nights.year.value_counts()
    return pd.DataFrame({"s": sites, "y": nights.year}).value_counts().to_dict()


night = pd.DatetimeIndex(hot.night)
full, cut = tally(night, hot.site.values), {}
keep = ~night.strftime("%m-%d").isin(gaps)
cut = tally(night[keep], hot.site.values[keep])
a_full, a_cut = tally(seen), tally(seen[~seen.strftime("%m-%d").isin(gaps)])
old = pd.read_csv("out/panel_hold.csv")
base = old.cold
print("site-years", len(old), "original flags", base.sum(), "of which followed by a fall", (base & old.big).sum())
ok = True
for role, (n0, n1, a0, a1) in {"outage in change-year": (full, cut, a_full, a_cut), "outage in year before": (cut, full, a_cut, a_full)}.items():
    new = pd.Series([n0.get((s, y - 1), 0) >= rule.MIN_PRIOR_NIGHTS and rule.is_cold(n0[(s, y - 1)], n1.get((s, y), 0), a0[y - 1], a1[y])
                     for s, y in zip(old.id, old.y)])
    survive, extra = (base & new).sum(), (new & ~base).sum()
    good = survive >= .9 * base.sum() and extra <= .1 * base.sum()
    ok &= good
    print(f"{role}: {survive} of {base.sum()} flags survive, {extra} new; hits {(new & old.big).sum()} of {new.sum()}; {'pass' if good else 'fail'}")
print("CUTOFF RAISED TO 25" if ok else "NO LIST")
