"""Command line tool: flags, history, rebuild."""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from . import __version__
from .sources import SATELLITES, SourceError

PACKAGED = Path(__file__).parent / "data"
WORDS = {"fell": "emissions fell 25%+ or stopped", "held": "emissions did not fall 25%", "set_aside": "set aside",
         "pending": "not known yet", "": "-"}
CAUTION = {
    "snpp": "A flag means the satellite heat signal fell. It does not show that a plant closed. In the test 13 of 25 flags were right.",
    "noaa20": "A flag means the satellite heat signal fell. It does not show that a plant closed. For 2020-23, 8 of 23 NOAA-20 flags were right, and 5 of 8 for 2024 in an early check."}


class UserError(Exception):
    pass


def load(folder, satellite="snpp"):
    folder = Path(folder) / ("" if satellite == "snpp" else satellite)
    try:
        sites = pd.read_csv(folder / "sites.csv")
        years = pd.read_csv(folder / "site_years.csv", keep_default_na=False, na_values={"emissions_t": [""], "flag": [""]})
        coverage = json.loads((folder / "coverage.json").read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        raise UserError(f"{e.filename} is missing. Run 'cold-furnace rebuild --satellite {satellite}' first, then pass its --out folder as --data.") from e
    return sites, years, coverage


def flags(sites, years, coverage, year):
    known = coverage["years"]
    if str(year) not in known:
        raise UserError(f"no data for {year}. Years covered: {min(known)} to {max(known)}.")
    if not known[str(year)]["flags_supported"]:
        hint = " Try --satellite noaa20." if coverage["satellite"] == "snpp" and year >= 2024 else ""
        raise UserError(f"{year} cannot be flagged with {coverage['satellite']}: {known[str(year)]['why_not']}.{hint}")
    now = years[(years.year == year) & (years.flag == 1)]
    before = years[years.year == year - 1].set_index("site_id").hot_nights
    t = now.assign(before=now.site_id.map(before)).merge(sites, on="site_id")
    return t.sort_values(["industry", "name"])


def find_site(sites, query):
    if query.isdigit():
        hit = sites[(sites.site_id == int(query)) | sites.plants.str.contains(f"({query})", regex=False)]
    else:
        hit = sites[sites.name.str.contains(query, case=False, regex=False) | sites.plants.str.contains(query, case=False, regex=False)]
    if hit.empty:
        raise UserError(f"no site matches '{query}'. Try part of the plant's name or its EPA id.")
    if len(hit) > 1:
        lines = "\n".join(f"  {r.site_id}  {r.name_}, {r.state}" for r in hit.rename(columns={"name": "name_"}).itertuples())
        raise UserError(f"{len(hit)} sites match '{query}'. Use one of these ids:\n{lines}")
    return hit.iloc[0]


def add_early_check(t, folder):
    """Fill in what an unofficial copy of EPA's 2024 reports says, where the official one is still pending."""
    path = Path(folder) / "new_flags.csv"
    t = t.assign(early_outcome="", hand_check="")
    if path.exists() and not t.empty and (t.outcome == "pending").all():
        n = pd.read_csv(path).set_index(["satellite", "site_id", "year"])
        for i, r in t.iterrows():
            key = ("noaa20", r.site_id, r.year)
            if key in n.index:
                t.loc[i, ["early_outcome", "hand_check"]] = n.loc[key, ["early_outcome", "hand_check"]].values
    return t


def show_flags(a):
    t = flags(*load(a.data, a.satellite), a.year)
    if a.satellite == "noaa20":
        t = add_early_check(t, a.data)
    if a.csv:
        t.to_csv(sys.stdout, index=False, lineterminator="\n")
        return
    print(f"{len(t)} sites where the satellite heat signal fell by half or more in {a.year} ({a.satellite})")
    for r in t.to_dict("records"):
        extra = " (conditional on 2024 emissions)" if r["status"] == "conditional" else ""
        if r.get("early_outcome") in ("fell", "held"):
            extra = f"; early check: {WORDS[r['early_outcome']]}"
        print(f"  {r['site_id']}  {r['name']}, {r['state']} ({r['industry']}): {r['before']} -> {r['hot_nights']} hot nights; {WORDS[r['outcome']]}{extra}")
    print(CAUTION[a.satellite])


def show_history(a):
    sites, years, _ = load(a.data, a.satellite)
    s = find_site(sites, a.site)
    print(f"{s['name']}, {s.state} ({s.industry}), site {s.site_id}\nPlants: {s.plants}")
    print(f"{'year':>4} {'hot nights':>10} {'tonnes CO2e':>12}  flag  what emissions did")
    for r in years[years.site_id == s.site_id].itertuples():
        tonnes = "-" if pd.isna(r.emissions_t) else f"{r.emissions_t:,.0f}"
        mark = "-" if pd.isna(r.flag) else ("FELL" if r.flag else "no")
        print(f"{r.year:>4} {r.hot_nights:>10} {tonnes:>12}  {mark:<4}  {WORDS[r.outcome]}{'; ' + r.note if r.note else ''}")
    print(CAUTION[a.satellite])


def run_rebuild(a):
    from .build import rebuild
    out = Path(a.out) / ("" if a.satellite == "snpp" else a.satellite)
    rebuild(out, a.cache, a.satellite, a.keep_raw)
    print(f"Wrote sites.csv, site_years.csv and coverage.json to {out}. Use them with --data {a.out}")


def parser():
    p = argparse.ArgumentParser(prog="cold-furnace", description="US steel, cement and lime sites whose satellite heat signal fell by half or more in a year.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="command", required=True)
    f = sub.add_parser("flags", help="list flagged sites for a year")
    f.add_argument("year", type=int)
    f.add_argument("--csv", action="store_true", help="print CSV")
    f.set_defaults(run=show_flags)
    h = sub.add_parser("history", help="show one site's history")
    h.add_argument("site", help="EPA plant id, site id or part of the name")
    h.set_defaults(run=show_history)
    for s in (f, h):
        s.add_argument("--data", default=PACKAGED, help="folder made by rebuild (default: the data shipped with the tool)")
        s.add_argument("--satellite", choices=SATELLITES, default="snpp", help="snpp was tested; noaa20 covers 2024 and 2025")
    r = sub.add_parser("rebuild", help="download the public data and rebuild the tables (about 600 MB of traffic)")
    r.add_argument("--out", default="cold-furnace-data")
    r.add_argument("--cache", default="cold-furnace-cache", help="where downloads go")
    r.add_argument("--satellite", choices=SATELLITES, default="snpp")
    r.add_argument("--keep-raw", action="store_true", help="keep the yearly satellite files (about 550 MB)")
    r.set_defaults(run=run_rebuild)
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    try:
        a.run(a)
    except (UserError, SourceError) as e:
        print(f"cold-furnace: {e}", file=sys.stderr)
        return 2
    return 0
