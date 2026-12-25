"""Check that the package reproduces the frozen panels for 2013-2023, using only files up to 2023.
Usage: python predictions/check_frozen.py CACHE_DIR"""
import sys

import pandas as pd

from coldfurnace import build, sources

cache = sys.argv[1]
everyone = build.load_plants(sources.epa_workbook(cache))
plants = build.add_sites(everyone)
counts, available, _ = build.count_heat("snpp", list(range(2012, 2024)), plants, cache, keep_raw=True)
print("nights missing", {y: build.rule.missing_nights(n, y) for y, n in available.items()})
t = build.site_years(plants, everyone, counts, available)
t = t[t.status == "tested"].set_index(["site_id", "year"]).sort_index()
old = pd.read_csv("out/panel_hold.csv").set_index(["id", "y"]).sort_index()
assert list(t.index) == list(old.index), (len(t), len(old))
assert (t.hot_nights == old.n1).all() and ((t.flag == 1) == old.cold).all()
assert ((t.outcome == "fell") == (old.big & ~old.amb)).all() and ((t.outcome == "set_aside") == old.amb).all()
unseen = build.held_out(plants, everyone)
assert (pd.Series([unseen[s] for s, _ in t.index], index=t.index) == old.unseen).all()
a = t[old.unseen.values]
print("same", len(t), "site-years; held-out flags", int((a.flag == 1).sum()), "hits", int(((a.flag == 1) & (a.outcome == "fell")).sum()))
