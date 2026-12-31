"""Mirror the two public GLPz price exports. No credentials or packages required."""
import csv
import io
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = "https://glpz.org/prices"
FIELDS = set("""quote_id provider category medication supply basis pharmacy tier dose
formula limited listed_usd first_usd next_usd next_terms year_usd year_basis fees
coverage terms expires checked source live citation""".split())


def download(fmt, mime):
    url = f"{BASE}?format={fmt}"
    raw = subprocess.check_output([
        "curl", "-q", "-fsS", "--max-time", "45", "-w", "\n%{http_code} %{content_type}", url
    ])
    payload, status = raw.rsplit(b"\n", 1)
    if status.decode().split(";")[0] != f"200 {mime}":
        raise ValueError(f"Unexpected response for {url}")
    return payload


def validate(raw_json, raw_csv):
    data = json.loads(raw_json)
    if set(data) != {"listings", "companies", "records", "baseline", "notes"}:
        raise ValueError("Review the changed JSON metadata before publishing")
    records = data["records"]
    if not records or len(records) != data["listings"]:
        raise ValueError("Missing records or incorrect listing count")
    if len({row["provider"] for row in records}) != data["companies"]:
        raise ValueError("Incorrect provider count")
    reader = csv.DictReader(io.StringIO(raw_csv.decode("utf-8"), newline=""), strict=True)
    if set(reader.fieldnames or []) != FIELDS or len(reader.fieldnames) != len(FIELDS):
        raise ValueError("Review the changed CSV schema before publishing")
    seen = set()
    for record in records:
        row = next(reader, None)
        qid = record["quote_id"]
        if qid in seen or not re.fullmatch(r"q-[a-f0-9]{16}", qid):
            raise ValueError(f"Invalid or repeated quote ID {qid}")
        seen.add(qid)
        if record.get("live") != f"{BASE}#{qid}" or not record.get("source") or not record.get("checked"):
            raise ValueError(f"Missing public evidence for {qid}")
        if set(record) != FIELDS or row is None or set(row) != FIELDS:
            raise ValueError(f"Different fields or missing row for {qid}")
        for name, value in record.items():
            # The public CSV prefixes spreadsheet formula characters with an apostrophe.
            cell = row[name]
            if value is None:
                matches = cell == ""
            elif isinstance(value, str):
                expected = "'" + value if re.match(r"^[\s\x00-\x1f]*[=+@-]", value) else value
                matches = cell == expected
            else:
                matches = json.loads(cell) == value
            if not matches:
                raise ValueError(f"CSV and JSON differ at {qid}, field {name}")
    if next(reader, None) is not None:
        raise ValueError("Unexpected extra CSV row")
    return len(records)


def main():
    raw_json = download("json", "application/json")
    raw_csv = download("csv", "text/csv")
    count = validate(raw_json, raw_csv)
    with TemporaryDirectory(dir=ROOT) as folder:
        files = {"glpz-prices.json": raw_json, "glpz-prices.csv": raw_csv}
        for name, content in files.items():
            (Path(folder) / name).write_bytes(content)
        for name in files:
            (Path(folder) / name).replace(ROOT / name)
    print(f"Refreshed {count} GLPz listings")


if __name__ == "__main__":
    main()
