"""Download the public inputs. No key or account is used."""
import shutil
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

FIRMS = "https://firms.modaps.eosdis.nasa.gov/data/country/{s}/{y}/{s}_{y}_United_States.csv"
SATELLITES = {  # folder, value in the satellite column, first and last yearly file
    "snpp": ("viirs-snpp", ("N",), 2012, 2025),
    "noaa20": ("viirs-jpss1", ("N20", "1"), 2018, 2025),
}
EPA_ZIP = "https://www.epa.gov/system/files/other-files/2024-10/2023_data_summary_spreadsheets.zip"
EPA_BOOK = "ghgp_data_by_year_2023.xlsx"


class SourceError(RuntimeError):
    pass


def download(url, path, need_bytes=300_000_000):
    path = Path(path)
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(path.parent).free < need_bytes:
        raise SourceError(f"less than {need_bytes // 1_000_000} MB free in {path.parent}; free some space or use --cache")
    part = path.with_name(path.name + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "cold-furnace research script"})
    try:
        with urllib.request.urlopen(request, timeout=120) as r, open(part, "wb") as f:
            size = r.headers.get("Content-Length")
            shutil.copyfileobj(r, f)
        if size and part.stat().st_size != int(size):
            raise SourceError(f"{url} was cut short; run the command again")
        part.replace(path)
    except urllib.error.HTTPError as e:
        raise SourceError(f"{url} answered {e.code}. The file may not be published, or has moved.") from e
    except OSError as e:
        raise SourceError(f"could not fetch {url}: {e}") from e
    finally:
        part.unlink(missing_ok=True)
    time.sleep(2)  # be gentle with the server
    return path


def firms_file(satellite, year, cache):
    folder, _, first, last = SATELLITES[satellite]
    if not first <= year <= last:
        raise SourceError(f"no keyless yearly {satellite} file for {year}; they cover {first} to {last}")
    return download(FIRMS.format(s=folder, y=year), Path(cache) / satellite / f"{year}.csv")


def epa_workbook(cache):
    book = Path(cache) / EPA_BOOK
    if not book.exists():
        archive = download(EPA_ZIP, Path(cache) / "epa_2023.zip")
        with zipfile.ZipFile(archive) as z:
            names = [n for n in z.namelist() if n.endswith(EPA_BOOK)]
            if not names:
                raise SourceError(f"{EPA_BOOK} is not in EPA's zip file any more")
            book.write_bytes(z.read(names[0]))
        archive.unlink()
    return book
