"""Join the frozen list, the 2024 early check and the hand checks into the data file the tool and website read."""
import pandas as pd

t = pd.read_csv("predictions/flags_frozen.csv")
s = pd.read_csv("predictions/score_2024_sites.csv").assign(year=2024)
t = t.merge(s[["site_id", "year", "outcome", "change"]].rename(columns={"outcome": "early_outcome", "change": "early_change"}), how="left", on=["site_id", "year"])
t["early_outcome"] = t.early_outcome.fillna("pending")
t["early_source"] = t.early_outcome.map(lambda o: "" if o == "pending" else "EPA 2024 reports posted by the Environmental Integrity Project (unofficial copy)")
h = pd.read_csv("predictions/hand_checks.csv")
t = t.merge(h, how="left", on=["site_id", "year"], validate="1:1")
assert t.hand_check.notna().all()
t.to_csv("coldfurnace/data/new_flags.csv", index=False, lineterminator="\n")
print(t.groupby(["year", "early_outcome", "hand_check"]).size())
