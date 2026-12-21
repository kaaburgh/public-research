"""Save immutable, validated live FRED CSV snapshots; no historical backdating."""
import argparse
import csv
from datetime import date, datetime, timezone
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SERIES = ("IHLIDXDETPSOFTDEVE", "IHLIDXUSTPSOFTDEVE", "IHLIDXDE")

def validate(raw, series):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    if reader.fieldnames != ["observation_date", series] and reader.fieldnames != ["DATE", series]:
        raise ValueError(f"Unexpected header: {reader.fieldnames}")
    last = None
    n = 0
    for row in reader:
        d = date.fromisoformat(row[reader.fieldnames[0]])
        if last is not None and d <= last:
            raise ValueError("Dates not strictly increasing")
        last = d
        if row[series] not in ("", "."):
            float(row[series])
            n += 1
    if not n:
        raise ValueError("Empty series")
    return n

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", default=datetime.now(timezone.utc).date().isoformat())
    args = parser.parse_args()
    if args.as_of != datetime.now(timezone.utc).date().isoformat():
        parser.error("Live retrieval must use current UTC date")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = ROOT / "data/raw" / stamp
    results = []
    for series in SERIES:
        url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
        with urlopen(url, timeout=45) as response:
            raw = response.read()
        n = validate(raw, series)
        results.append((series, raw, {"series": series, "url": url, "rows": n,
                        "sha256": hashlib.sha256(raw).hexdigest()}))
    target.mkdir(parents=True, exist_ok=False)
    for series, raw, _ in results:
        (target / f"{series}.csv").write_bytes(raw)
    (target / "manifest.json").write_text(json.dumps({"retrieved_utc":stamp,
        "series":[m for _, _, m in results]}, indent=2) + "\n", encoding="utf-8")
    print(target)

if __name__ == "__main__":
    main()
