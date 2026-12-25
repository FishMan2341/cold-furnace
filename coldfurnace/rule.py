"""The frozen rule as plain functions. Constants match code/confirm.py and must not be tuned."""
import calendar
import hashlib

import numpy as np
import pandas as pd

RADIUS_KM = 1.5
MERGE_KM = 3.0
MIN_PRIOR_NIGHTS = 20
COLD_RATIO = 0.5
FALL_RATIO = 0.75
REPORTING_THRESHOLD_T = 25000
MAX_MISSING_NIGHTS = 23  # the worst year in the test, 2012
NOT_LOWER_48 = ("AK", "HI", "PR", "GU", "VI")
KM_PER_DEG = 111.2


def industry(naics):
    n = str(naics)
    if n[:4] in ("3311", "3312") or n[:5] == "33151":
        return "steel"
    return {"327310": "cement", "327410": "lime"}.get(n[:6])


def distance_km(lat, lon, lats, lons):
    return np.hypot((lats - lat) * KM_PER_DEG, (lons - lon) * KM_PER_DEG * np.cos(np.radians(lat)))


def in_discovery_half(plant_id):
    return int(hashlib.sha256(f"sensors-split-v1|fac{plant_id}".encode()).hexdigest(), 16) % 2 == 0


def merge_sites(plants):
    """Map plant id -> site id (the smallest id in the group) for plants under 3 km apart."""
    parent = {i: i for i in plants.index}

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    for i in plants.index:
        d = distance_km(plants.lat[i], plants.lon[i], plants.lat, plants.lon)
        for j in plants.index[d < MERGE_KM]:
            a, b = sorted((root(i), root(j)))
            parent[b] = a
    return pd.Series({i: root(i) for i in plants.index})


def solar_night(acq_date, acq_time, longitude):
    """Label a detection with the local evening the night began on."""
    t = pd.to_datetime(acq_date) + pd.to_timedelta(acq_time // 100, unit="h")
    return (t + pd.to_timedelta(longitude / 15 - 12, unit="h")).dt.normalize()


def available_nights(nights, year):
    """Nights of the year with any detection at all, given every night label seen."""
    return int(pd.DatetimeIndex(nights).unique().year.isin([year]).sum())


def missing_nights(available, year):
    return (366 if calendar.isleap(year) else 365) - available


def year_supported(available, year):
    """None if the change-year can be flagged, otherwise the reason it cannot."""
    for y in (year - 1, year):
        if y not in available:
            return f"no satellite file for {y}"
        gap = missing_nights(available[y], y)
        if gap > MAX_MISSING_NIGHTS:
            return f"{gap} nights without satellite data in {y}, more than the {MAX_MISSING_NIGHTS} the test covered"
    return None


def is_cold(n0, n1, avail0, avail1):
    return bool(n1 / avail1 <= COLD_RATIO * n0 / avail0)


def fell(e0, e1):
    """True if emissions dropped by 25% or more, or there was no report."""
    return not e1 >= FALL_RATIO * e0
