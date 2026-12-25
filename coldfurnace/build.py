"""Turn the public inputs into the small tables the tool reads."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import rule, sources

LAST_EPA_YEAR = 2023
V1_SCOPE = {"3311", "3312", "3315", "3273", "3274"}  # first draft's scope, used only for the leakage buffer


def load_plants(book, last=LAST_EPA_YEAR):
    f = pd.read_excel(book, sheet_name=0, header=3)
    f = f.rename(columns={"Facility Id": "id", "Facility Name": "name", "State": "state", "Latitude": "lat",
                          "Longitude": "lon", "Primary NAICS Code": "naics"})
    f = f.rename(columns={f"{y} Total reported direct emissions": y for y in range(2012, last + 1)})
    f = f[["id", "name", "state", "lat", "lon", "naics", *range(2012, last + 1)]].dropna(subset=["lat", "lon"])
    f = f[~f.state.isin(rule.NOT_LOWER_48)].set_index("id")
    f["naics"] = f.naics.astype(str).str[:6]
    f["industry"] = f.naics.map(rule.industry)
    return f


def add_sites(everyone):
    p = everyone[everyone.industry.notna()].copy()
    p["site"] = rule.merge_sites(p)
    return p


def held_out(plants, everyone):
    """Sites with no discovery-half plant and none within 4 km: the sites the frozen test used."""
    old = everyone[everyone.naics.str[:4].isin(V1_SCOPE)]
    old = old[[rule.in_discovery_half(i) for i in old.index]]
    near = [rule.in_discovery_half(i) or (rule.distance_km(a, b, old.lat, old.lon) < 4).any()
            for i, a, b in zip(plants.index, plants.lat, plants.lon)]
    return ~pd.Series(near, index=plants.index).groupby(plants.site).any()


def read_detections(path, codes):
    use = ["latitude", "longitude", "acq_date", "acq_time", "satellite", "version", "daynight"]
    try:
        v = pd.read_csv(path, usecols=use, dtype={"satellite": str, "version": str})
    except ValueError as e:
        raise sources.SourceError(f"{path} does not look like a FIRMS file: {e}") from e
    if not v.satellite.isin(codes).all():
        raise sources.SourceError(f"{path} mixes satellites: {sorted(v.satellite.astype(str).unique())}")
    versions = v.version.value_counts().to_dict()
    v = v[(v.daynight == "N") & v.latitude.between(24, 50)].copy()
    v["night"] = rule.solar_night(v.acq_date, v.acq_time, v.longitude)
    return v, versions


def site_nights(v, plants):
    """Every (site, night) with a detection within the radius of one of the site's plants."""
    v = v.sort_values("latitude")
    lat, lon, night = v.latitude.values, v.longitude.values, v.night.values
    reach = rule.RADIUS_KM / rule.KM_PER_DEG + 1e-6
    out = []
    for site, a, b in zip(plants.site, plants.lat, plants.lon):
        s = slice(*np.searchsorted(lat, [a - reach, a + reach]))
        hit = rule.distance_km(a, b, lat[s], lon[s]) <= rule.RADIUS_KM
        out.append(pd.DataFrame({"site": site, "night": np.unique(night[s][hit])}))
    return pd.concat(out).drop_duplicates()


def count_heat(satellite, years, plants, cache, keep_raw=False, log=print):
    """Hot nights per site and year, nights available per year, and file versions."""
    codes = sources.SATELLITES[satellite][1]
    hot, seen, versions = [], [], {}
    for y in years:
        existed = (Path(cache) / satellite / f"{y}.csv").exists()
        path = sources.firms_file(satellite, y, cache)
        v, versions[y] = read_detections(path, codes)
        hot.append(site_nights(v, plants))
        seen.append(pd.Series(v.night.unique()))
        if not keep_raw and not existed:
            path.unlink()
        log(f"{satellite} {y}: {len(v)} night detections, versions {versions[y]}")
    hot = pd.concat(hot).drop_duplicates()
    counts = hot.groupby(["site", hot.night.dt.year]).size().unstack(fill_value=0)
    counts = counts.reindex(index=sorted(plants.site.unique()), columns=years, fill_value=0)
    seen = pd.concat(seen)
    return counts, {y: rule.available_nights(seen, y) for y in years}, versions


def newcomer(plants, everyone, site, y, e0, e1, last):
    """True if a new plant id within 3 km takes over the emissions."""
    years = list(range(2012, last + 1))
    pool = everyone[everyone[years].notna().any(axis=1)]
    first = pool[years].notna().values.argmax(axis=1) + 2012
    members = plants[plants.site == site]
    near = np.zeros(len(pool), bool)
    for a, b in zip(members.lat, members.lon):
        near |= (rule.distance_km(a, b, pool.lat, pool.lon) < rule.MERGE_KM).values
    pick = near & (first >= y) & (first <= y + 1) & ~pool.index.isin(members.index)
    add = pool.loc[pick, [c for c in (y, y + 1) if c in years]].max(axis=1).sum()
    return add > 0 and (0 if np.isnan(e1) else e1) + add >= rule.FALL_RATIO * e0


def outcome(plants, everyone, emissions, site, y, last=LAST_EPA_YEAR):
    """('fell' | 'held' | 'set_aside' | 'pending', reason) for one change-year."""
    if y > last:
        return "pending", ""
    e = emissions.loc[site]
    e0, e1 = e[y - 1], e[y]
    big, gone = rule.fell(e0, e1), not e1 > 0
    if gone and e0 < rule.REPORTING_THRESHOLD_T:
        return "set_aside", "below reporting threshold"
    if gone and any(e[z] >= rule.FALL_RATIO * e0 for z in range(y + 1, last + 1)):
        return "set_aside", "reporting gap, came back"
    if big and newcomer(plants, everyone, site, y, e0, e1, last):
        return "set_aside", "new plant id next door"
    return ("fell" if big else "held"), ""


def site_years(plants, everyone, counts, available, last=LAST_EPA_YEAR):
    emissions = plants.groupby("site")[list(range(2012, last + 1))].sum(min_count=1)
    rows = []
    for site in counts.index:
        for y in counts.columns:
            e1 = emissions.at[site, y] if y <= last else np.nan
            r = dict(site_id=site, year=y, hot_nights=counts.at[site, y], nights_available=available[y],
                     emissions_t=e1, status="not_tested", flag="", outcome="", note="")
            reason = rule.year_supported(available, y)
            if y - 1 in counts.columns:
                n0, e0 = counts.at[site, y - 1], emissions.at[site, min(y - 1, last)]
                if reason:
                    r.update(status="year_not_supported", note=reason)
                elif n0 < rule.MIN_PRIOR_NIGHTS:
                    r["note"] = "fewer than 20 hot nights the year before"
                elif not e0 > 0:
                    r["note"] = "no emissions report the year before"
                else:
                    cold = rule.is_cold(n0, counts.at[site, y], available[y - 1], available[y])
                    result, why = outcome(plants, everyone, emissions, site, y, last)
                    r.update(status="tested" if y - 1 <= last else "conditional", flag=int(cold), outcome=result, note=why)
            rows.append(r)
    return pd.DataFrame(rows)


def site_table(plants, everyone):
    rows, unseen = [], held_out(plants, everyone)
    years = [c for c in plants.columns if isinstance(c, int)]
    ranked = plants.sort_values(2012, ascending=False, na_position="last")
    kind = ranked.groupby("site").industry.first()
    for site, g in plants.groupby("site"):
        main = g[years].mean(axis=1).fillna(0).idxmax()  # name the site after its largest emitter
        rows.append(dict(site_id=site, name=g.loc[main, "name"], state=g.state[main],
                         industry=kind[site], latitude=round(g.lat[main], 5), longitude=round(g.lon[main], 5),
                         plants="; ".join(f"{n} ({i})" for i, n in g["name"].items()),
                         test_group="held_out" if unseen[site] else "discovery_side"))
    return pd.DataFrame(rows)


def rebuild(out, cache, satellite="snpp", keep_raw=False, log=print):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    everyone = load_plants(sources.epa_workbook(cache))
    plants = add_sites(everyone)
    _, _, first, last = sources.SATELLITES[satellite]
    counts, available, versions = count_heat(satellite, list(range(first, last + 1)), plants, cache, keep_raw, log)
    table = site_years(plants, everyone, counts, available)
    keep = table.groupby("site_id").hot_nights.transform("sum") > 0  # sites the satellite never saw add nothing
    table = table[keep]
    sites = site_table(plants, everyone)
    sites[sites.site_id.isin(table.site_id)].to_csv(out / "sites.csv", index=False, lineterminator="\n")
    table.to_csv(out / "site_years.csv", index=False, lineterminator="\n")
    info = {"satellite": satellite, "years": {str(y): {"nights_available": available[y], "nights_missing": rule.missing_nights(available[y], y),
            "file_versions": versions[y], "flags_supported": rule.year_supported(available, y) is None,
            "why_not": rule.year_supported(available, y)} for y in available}}
    (out / "coverage.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    return sites, table, info
