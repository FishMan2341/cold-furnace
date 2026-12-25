"""Write coldfurnace/data/test_summary.json from the saved, frozen outputs."""
import json

import pandas as pd

p = pd.read_csv("out/panel_hold.csv")


def tally(q):
    c, b = q.cold, q.big
    return {"flags": int(c.sum()), "flags_followed_by_fall": int((c & b).sum()), "not_flagged": int((~c).sum()), "not_flagged_but_fell": int((~c & b).sum())}


held = p[p.unseen]
r = {"frozen_test": {"satellite": "snpp", "years": "2013-2023", "sites": int(held.id.nunique()), "site_years": len(held), **tally(held),
                     "gap": 0.483, "gap_interval_95": [0.275, 0.707], "permutation_p": 0.0002, "flag_precision_interval_95": [0.31, 0.75], "result": "pass",
                     "by_industry": {k: tally(q) for k, q in held.groupby("c")}},
     "discovery_side_2020_2023": tally(p[~p.unseen & (p.y >= 2020)]),
     "early_check_2024": json.load(open("predictions/score_2024.json")),
     "fall_means": "EPA-reported emissions 25% or more below the year before, or no report"}
json.dump(r, open("coldfurnace/data/test_summary.json", "w", newline="\n"), indent=1)
