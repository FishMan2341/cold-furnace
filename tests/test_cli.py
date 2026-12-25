import urllib.error

import pandas as pd
import pytest

from coldfurnace import cli, sources


def run(capsys, *args):
    code = cli.main([str(a) for a in args])
    out = capsys.readouterr()
    return code, out.out, out.err


def test_shipped_data_matches_the_frozen_test():
    sites, years, _ = cli.load(cli.PACKAGED)
    held = sites[sites.test_group == "held_out"].site_id
    t = years[years.site_id.isin(held) & (years.status == "tested") & years.year.between(2013, 2023) & (years.outcome != "set_aside")]
    cold, fell = t.flag == 1, t.outcome == "fell"
    assert (len(t), cold.sum(), (cold & fell).sum(), (~cold & fell).sum()) == (591, 25, 13, 21)


def test_flags_and_history(capsys):
    code, out, _ = run(capsys, "flags", 2020)
    assert code == 0 and "does not show that a plant closed" in out
    code, out, _ = run(capsys, "flags", 2020, "--csv")
    assert code == 0 and out.startswith("site_id,")
    code, out, _ = run(capsys, "history", "Georgetown")
    assert code == 0 and "2015" in out and "FELL" in out


@pytest.mark.parametrize("args,message", [
    (("flags", 2026), "no data for 2026"), (("flags", 2012), "2012 cannot be flagged"),
    (("history", "zzzz"), "no site matches"), (("history", "nucor"), "Use one of these ids"),
    (("flags", 2020, "--data", "missing-folder"), "cold-furnace rebuild")])
def test_clear_errors(capsys, args, message):
    code, _, err = run(capsys, *args)
    assert code == 2 and message in err


def test_download_error_is_readable(tmp_path, monkeypatch):
    def gone(*a, **k):
        raise urllib.error.HTTPError("u", 404, "no", {}, None)
    monkeypatch.setattr(sources.urllib.request, "urlopen", gone)
    with pytest.raises(sources.SourceError, match="answered 404"):
        sources.firms_file("snpp", 2024, tmp_path)
    with pytest.raises(sources.SourceError, match="no keyless yearly"):
        sources.firms_file("snpp", 2026, tmp_path)
    assert not list(tmp_path.rglob("*.part"))


def test_wrong_satellite_is_refused(tmp_path):
    from coldfurnace.build import read_detections
    f = tmp_path / "x.csv"
    pd.DataFrame(dict(latitude=[40], longitude=[-80], acq_date=["2024-01-01"], acq_time=[700], satellite=["N20"],
                      version=["2"], daynight=["N"])).to_csv(f, index=False)
    with pytest.raises(sources.SourceError, match="mixes satellites"):
        read_detections(f, ("N",))
