"""Pull Wikimedia affiliate records from Meta-Wiki's Lua modules into CSVs."""
import csv
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://meta.wikimedia.org/w/index.php?title=Module:{}&action=raw"

# Allowlist: the source also holds contact and board member names, which we never save.
REPORT = ["unique_id", "group_name", "report_type", "start_date", "end_date", "dos_stamp"]
SOURCES = {
    "affiliates": ("Organizational_Informations", [
        "unique_id", "affiliate_code", "group_name", "org_type", "region", "group_country",
        "legal_entity", "member_count", "agreement_date", "fiscal_year_start",
        "fiscal_year_end", "uptodate_reporting", "recognition_status",
        "out_of_compliance_level", "reporting_due_date", "derecognition_date", "dos_stamp",
    ]),
    "activity_reports": ("Activities_Reports", REPORT),
    "financial_reports": ("Financial_Reports", REPORT + ["total_budget", "total_expense", "currency"]),
}


def parse(lua, columns):
    """One dict per record. Values stay as written; cleaning happens in dbt."""
    rows = []
    for block in re.findall(r"^\t\{\n(.*?)^\t\},?", lua, re.M | re.S):
        found = dict(re.findall(r"^\t\t(\w+) = '((?:\\.|[^'\\\n])*)'", block, re.M))
        rows.append({c: re.sub(r"\\(.)", r"\1", found.get(c, "")) for c in columns})
    # If the source layout changes, fail instead of silently saving fewer rows.
    expected = len(re.findall(r"^\s*unique_id\s*=", lua, re.M))
    if not rows or len(rows) != expected or not all(r["unique_id"] for r in rows):
        raise ValueError(f"parsed {len(rows)} records, source has {expected}")
    return rows


def main(out_dir="data/raw"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name, (module, columns) in SOURCES.items():
        request = urllib.request.Request(URL.format(module), headers={"User-Agent": "affiliate-reporting-analysis"})
        with urllib.request.urlopen(request, timeout=60) as response:
            rows = parse(response.read().decode("utf-8"), columns)
        with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        print(f"{name}: {len(rows)} rows")


if __name__ == "__main__":
    main(*sys.argv[1:])
