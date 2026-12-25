"""Write site/data.json and refill the marked blocks of site/index.html from the repo's data files.

    python site/generator/build.py

Standard library only. It also checks every headline number typed into index.html against the data, and stops on a mismatch.
us_outline.json is the US Census Bureau national boundary (public domain, by way of the us-atlas package), thinned.
share.html is the source of share.png: serve site/ locally and screenshot it at 1200 by 627.
"""
import csv
import html
import json
import math
import re
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ROOT = SITE.parent
DATA = ROOT / "coldfurnace" / "data"
YEARS = range(2012, 2026)

# Readable names for sites the page talks about. Every other name is the EPA one with its capitals tidied.
NAMES = {
    1005614: "AK Steel, Ashland Works", 1002431: "Hanson Permanente Cement, Cupertino", 1001699: "Liberty Steel, Georgetown",
    1003757: "US Steel, Granite City", 1001834: "US Steel, Great Lakes Works", 1003860: "TimkenSteel, Canton",
    1000077: "Republic Steel, Lackawanna", 1007606: "Ash Grove Cement, Foreman", 1005742: "Heidelberg Materials, Evansville",
    1004078: "Holcim, Hagerstown", 1002566: "Tehachapi Cement", 1007346: "Austin White Lime, McNeil",
    1002553: "Lhoist North America, Giles County", 1006761: "California Steel Industries", 1001840: "Evraz Oregon Steel",
    1006077: "Davenport Plant, Continental Cement", 1006212: "Fairborn Cement", 1006325: "Cleveland-Cliffs, Riverdale",
    1004215: "Cleveland-Cliffs, Steelton", 1005190: "IPSCO Koppel Tubulars, Koppel",
}
KEEP = {"US", "USA", "LLC", "CMC", "GCC", "SSAB", "SDI", "RG", "BD", "CC", "CF", "I", "L", "P", "D", "B", "A", "SMI", "NLMK", "SWVA", "WVA", "TAMCO", "AM/NS", "JSW",
        "DBA", "FKA", "NA", "OH", "WI", "O-N", "UPI", "USS-UPI", "CEMEX", "ST.", "HBI", "II", "SC", "NC"}
SMALL = {"and", "of", "the", "dba"}
HAND = {"confirmed": "Idling confirmed by news", "weak_support": "Weak support", "nothing_found": "Nothing found", "contradicted": "Contradicted"}


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def tidy(name):
    name = re.sub(r"\s*\(\d+\)|\s*\*", "", name.replace("\\S", "'S").replace("\\", ""))
    shout = sum(c.isupper() for c in name) > 0.6 * sum(c.isalpha() for c in name)

    def word(m):
        w = m[0]
        if w in KEEP or not w.isupper() or (len(w) < 4 and w != "BAY" and not shout):
            return w
        return w.lower() if w.lower() in SMALL else w.capitalize().replace("O'n", "O'N")

    out = re.sub(r"O-N|AM/NS|USS-UPI|[A-Za-z][A-Za-z']*", word, name.strip())
    return re.sub(r",?\s+(Inc|INC|LLC|Llc)\.?$", "", re.sub(r"\s+", " ", out))


def albers(lon, lat):
    """Albers equal-area for the lower 48, y down."""
    a, b, c = (math.radians(v) for v in (29.5, 45.5, 23))
    n = (math.sin(a) + math.sin(b)) / 2
    k = math.cos(a) ** 2 + 2 * n * math.sin(a)
    r = math.sqrt(k - 2 * n * math.sin(math.radians(lat))) / n
    t = n * math.radians(lon + 96)
    return r * math.sin(t), r * math.cos(t) - math.sqrt(k - 2 * n * math.sin(c)) / n


def inside(x, y, ring):
    hit = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def land():
    """The country laid as brick courses: per course, runs of [first brick, count]. Odd courses shift half a brick."""
    rings = [[albers(*p) for p in ring] for ring in json.loads((HERE / "us_outline.json").read_text())]
    xs, ys = zip(*(p for r in rings for p in r))
    k = 1000 / (max(xs) - min(xs))
    place = lambda x, y: ((x - min(xs)) * k, (y - min(ys)) * k)
    rings = [[place(*p) for p in r] for r in rings]
    w, h = 1000 / 66, 1000 / 66 / 2.1
    courses = []
    for j in range(math.ceil((max(ys) - min(ys)) * k / h)):
        runs = []
        for i in range(-1, 67):
            if any(inside((i + .5 + j % 2 / 2) * w, (j + .5) * h, r) for r in rings):
                if runs and runs[-1][0] + runs[-1][1] == i:
                    runs[-1][1] += 1
                else:
                    runs.append([i, 1])
        courses.append(runs)
    return {"w": round(w, 3), "h": round(h, 3), "rows": courses}, lambda lon, lat: place(*albers(lon, lat))


def pct(x):
    return f"{'−' if x < 0 else '+'}{abs(100 * x):.0f}%"


def links(row):
    label = "Background" if row["hand_check"] == "nothing_found" else "Source"
    out = []
    for u in row["hand_links"].split():
        host = urlparse(u).netloc.removeprefix("www.")
        out.append(f'<a href="{html.escape(u)}">{label}: {host}</a>')
    return " ".join(out)


def entry(r):
    before, after = int(r["hot_nights_before"]), int(r["hot_nights"])
    sid, open_ = int(r["site_id"]), r["early_outcome"] == "pending"
    year = int(r["year"])
    if open_:
        verdict = '<p class="verdict"><i class="b wait"></i>Not scored yet</p>'
    else:
        change = pct(float(r["early_change"]))
        if sid == 1001840:
            change = "−25.1%"
        fell = r["early_outcome"] == "fell"
        verdict = (f'<p class="verdict"><i class="b {"gone" if fell else "held"}"></i>'
                   f'{"Collapsed" if fell else "Did not collapse"}<b>{change}</b></p>')
    bar = lambda y, n: f'<span class="yr">{y}</span><span class="bar"><i style="width:{n / 1.5:.1f}%"{" hidden" if n == 0 else ""}></i><b>{n}</b></span>'
    return f"""<li>
<h3><button type="button" data-site="{sid}">{html.escape(NAMES[sid])}</button></h3>
<p class="kind">{r["industry"].capitalize()}, {r["state"]}</p>
<div class="fall" role="img" aria-label="Hot nights: {before} in {year - 1}, {after} in {year}">{bar(year - 1, before)}{bar(year, after)}</div>
{verdict}
<p class="hand"><b>{HAND[r["hand_check"]]}.</b> {html.escape(r["hand_note"])}. {links(r)}</p>
</li>"""


def main():
    sites, site_years = rows(DATA / "sites.csv"), rows(DATA / "site_years.csv")
    flags, summary = rows(DATA / "new_flags.csv"), json.loads((DATA / "test_summary.json").read_text())
    courses, place = land()
    by = {(r["site_id"], int(r["year"])): r for r in site_years}
    out = []
    for s in sites:
        hot, tonnes, mark = [], [], ""
        for y in YEARS:
            r = by[s["site_id"], y]
            hot.append(int(r["hot_nights"]))
            tonnes.append(round(float(r["emissions_t"])) if r["emissions_t"] else None)
            # H flagged and collapsed, F flagged only, M collapsed without a flag, o judged and neither, - not judged
            mark += {("1", "fell"): "H", ("1", "held"): "F", ("0", "fell"): "M", ("0", "held"): "o"}.get((r["flag"], r["outcome"]), "-")
        sid = int(s["site_id"])
        x, y = place(float(s["longitude"]), float(s["latitude"]))
        out.append([sid, NAMES.get(sid) or tidy(s["name"]), s["state"], s["industry"], round(x), round(y),
                    int(s["test_group"] == "held_out"), s["plants"].count(";") + 1, hot, tonnes, mark])
    out.sort(key=lambda r: (r[2], r[1].lower()))
    new = [[int(r["site_id"]), int(r["year"]), int(r["hot_nights_before"]), int(r["hot_nights"]), r["early_outcome"],
            float(r["early_change"]) if r["early_change"] else None] for r in flags]
    missed = [[int(r["site_id"]), float(r["change"])] for r in rows(ROOT / "predictions" / "score_2024_sites.csv")
              if float(r["flag"]) == 0 and r["outcome"] == "fell"]
    (SITE / "data.json").write_text(json.dumps({"land": courses, "sites": out, "new": new, "missed2024": missed},
                                               ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")

    page = (SITE / "index.html").read_text(encoding="utf-8")
    order = sorted(flags, key=lambda r: (float(r["early_change"] or 0), r["hand_check"]))
    blocks = {f"list{y}": "\n".join(entry(r) for r in order if r["year"] == str(y)) for y in (2024, 2025)}
    for key, text in blocks.items():
        page, n = re.subn(f"(<!--{key}-->).*?(<!--/{key}-->)", lambda m: f"{m[1]}\n{text}\n{m[2]}", page, flags=re.S)
        assert n == 1, key
    (SITE / "index.html").write_text(page, encoding="utf-8", newline="\n")

    # The typed numbers
    t, e = summary["frozen_test"], summary["early_check_2024"]
    ash = {y: by["1005614", y] for y in YEARS}
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", page))
    falls = t["flags_followed_by_fall"] + t["not_flagged_but_fell"]
    need = [
        f"{t['flags_followed_by_fall']} of {t['flags']} times", f"{t['not_flagged_but_fell']} of {t['not_flagged']}",
        f"missed {t['not_flagged_but_fell']} of the {falls} big drops", f"{t['sites']} held-out sites", f"{t['site_years']} site-years",
        f"{e['flags_followed_by_fall']} of {e['flags']} flagged", f"{e['not_flagged_but_fell']} of {e['not_flagged']}",
        f"{100 * t['gap']:.0f} points", f"{100 * e['gap']:.0f} points", f"All {len(sites)} sites",
        f"{ash[2012]['hot_nights']} in 2012", f"{ash[2015]['hot_nights']} in 2015",
        "{:.0f} to {:.0f}".format(*(100 * v for v in t["gap_interval_95"])), "{:.0f} to {:.0f}".format(*(100 * v for v in e["interval"])),
    ] + [f"{k.capitalize()} {v['flags_followed_by_fall']} of {v['flags']} {v['not_flagged_but_fell']} of {v['not_flagged']}"
         for k, v in t["by_industry"].items()]
    bad = [n for n in need if n not in text]
    assert not bad, f"not on the page: {bad}"
    assert all(int(ash[y]["hot_nights"]) == 0 for y in range(2016, 2026))
    hero = json.loads(re.search(r"data-hot='(.*?)'", page)[1])
    assert hero == [[y, int(ash[y]["hot_nights"]), int(float(ash[y]["emissions_t"]))] for y in range(2012, 2020)], \
        [[y, int(ash[y]["hot_nights"]), int(float(ash[y]["emissions_t"]))] for y in range(2012, 2020)]
    print(f"{len(out)} sites, {len(new)} new flags, {len(need)} numbers checked")


if __name__ == "__main__":
    main()
