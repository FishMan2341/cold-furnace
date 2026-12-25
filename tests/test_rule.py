import numpy as np
import pandas as pd
import pytest

from coldfurnace import build, rule


def plants(rows):
    f = pd.DataFrame(rows, columns=["id", "lat", "lon", 2012, 2013, 2014]).set_index("id")
    f["naics"], f["industry"], f["state"], f["name"] = "331110", "steel", "OH", "X"
    return f


def test_industry_scope():
    assert [rule.industry(n) for n in (331110, 331513, 327310, 327410, 327420, 331523)] == ["steel", "steel", "cement", "lime", None, None]


def test_flag_boundary_is_half_per_available_night():
    assert rule.is_cold(40, 20, 365, 365)
    assert not rule.is_cold(40, 21, 365, 365)
    assert not rule.is_cold(40, 20, 365, 345)  # an outage in the later year must not create a flag


def test_fall_boundary_and_missing_report():
    assert not rule.fell(100, 75)
    assert rule.fell(100, 74.9)
    assert rule.fell(100, np.nan)


def test_year_support():
    assert rule.year_supported({2023: 365, 2024: 366 - 23}, 2024) is None
    assert "24 nights" in rule.year_supported({2023: 365, 2024: 366 - 24}, 2024)
    assert "no satellite file for 2026" == rule.year_supported({2025: 364}, 2026)


def test_night_label_uses_evening_date():
    n = rule.solar_night(pd.Series(["2024-01-01", "2024-01-02"]), pd.Series([730, 300]), pd.Series([-83.0, -83.0]))
    assert list(n.astype(str)) == ["2023-12-31", "2024-01-01"]


def test_near_plants_merge_and_chain():
    p = plants([(1, 40, -80, 1, 1, 1), (2, 40.02, -80, 1, 1, 1), (3, 40.04, -80, 1, 1, 1), (4, 41, -80, 1, 1, 1)])
    assert list(rule.merge_sites(p)) == [1, 1, 1, 4]


def test_site_nights_counts_each_night_once_and_respects_radius():
    p = plants([(1, 40, -80, 1, 1, 1)])
    p["site"] = 1
    v = pd.DataFrame({"latitude": [40, 40.001, 40.02], "longitude": [-80.0] * 3,
                      "night": pd.to_datetime(["2024-03-01", "2024-03-01", "2024-03-02"])})
    assert len(build.site_nights(v, p)) == 1


@pytest.mark.parametrize("e,expected", [
    ((100000, 70000, 70000), "fell"), ((100000, 80000, 80000), "held"), ((100000, np.nan, np.nan), "fell"),
    ((20000, np.nan, np.nan), "set_aside"), ((100000, np.nan, 90000), "set_aside")])
def test_outcomes(e, expected):
    p = plants([(1, 40, -80, *e)])
    p["site"] = 1
    em = p.groupby("site")[[2012, 2013, 2014]].sum(min_count=1)
    assert build.outcome(p, p, em, 1, 2013, last=2014)[0] == expected
    assert build.outcome(p, p, em, 1, 2015, last=2014)[0] == "pending"


def test_new_id_next_door_is_set_aside():
    p = plants([(1, 40, -80, 100000, np.nan, np.nan)])
    p["site"] = 1
    everyone = pd.concat([p, plants([(9, 40.001, -80, np.nan, 90000, 90000)])])
    em = p.groupby("site")[[2012, 2013, 2014]].sum(min_count=1)
    assert build.outcome(p, everyone, em, 1, 2013, last=2014) == ("set_aside", "new plant id next door")
