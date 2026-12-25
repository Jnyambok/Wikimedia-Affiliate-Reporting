"""Turn the CSVs from extract.py into a one-page dashboard: index.html."""
import csv
from collections import Counter
from datetime import date
from html import escape

YEARS = [str(y) for y in range(2018, 2026)]


def read(name):
    with open(f"data/raw/{name}.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def up_to_date_share(affiliates, column):
    """{group: (up to date, total)} for recognised affiliates. Tick-N is a new affiliate marked compliant."""
    total, ok = Counter(), Counter()
    for a in affiliates:
        if a["recognition_status"] == "recognised":
            total[a[column]] += 1
            ok[a[column]] += a["uptodate_reporting"].startswith("Tick")
    return {g: (ok[g], n) for g, n in total.items()}


def bars(title, rows, note=""):
    """rows: (label, bar width 0-100, text)."""
    body = "".join(
        f'<div class="row"><span>{escape(label)}</span><i><b style="width:{width:.0f}%"></b></i><em>{escape(text)}</em></div>'
        for label, width, text in rows
    )
    return f"<section><h2>{escape(title)}</h2>{body}<p>{escape(note)}</p></section>"


def share_rows(shares):
    ordered = sorted(shares.items(), key=lambda kv: -kv[1][0] / kv[1][1])
    return [(g, 100 * ok / n, f"{ok / n:.0%} ({ok} of {n})") for g, (ok, n) in ordered]


def main():
    affiliates, reports = read("affiliates"), read("activity_reports")
    recognised = [a for a in affiliates if a["recognition_status"] == "recognised"]
    current = sum(a["uptodate_reporting"].startswith("Tick") for a in recognised)
    per_year = Counter(r["end_date"].strip()[-4:] for r in reports)
    peak = max(per_year[y] for y in YEARS)
    # Groups under 5 affiliates give percentages too noisy to compare.
    by_type = {g: v for g, v in up_to_date_share(affiliates, "org_type").items() if v[1] >= 5}

    tiles = "".join(
        f"<div><strong>{value}</strong>{label}</div>"
        for value, label in [
            (len(recognised), "recognised affiliates"),
            (f"{current / len(recognised):.0%}", "up to date on reporting"),
            (f"{len(reports):,}", "activity reports on record"),
        ]
    )
    charts = (
        bars("Up to date on reporting, by region", share_rows(up_to_date_share(affiliates, "region")),
             "The source's own compliance flag, for recognised affiliates only. Derecognised affiliates are excluded, which likely raises these figures.")
        + bars("Up to date on reporting, by affiliate type", share_rows(by_type), "Types with fewer than 5 affiliates are left out.")
        + bars(
            "Activity reports by the year they cover",
            [(y, 100 * per_year[y] / peak, str(per_year[y])) for y in YEARS],
            "Recent years may be low because of late entry or reporting through other systems, not only missed reports.",
        )
    )
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wikimedia affiliate reporting</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;max-width:720px;margin:0 auto;padding:24px;color:#202122}}
h1{{font-size:1.6rem;margin-bottom:0}} h2{{font-size:1.1rem;margin-top:2rem}} p{{color:#54595d;font-size:.85rem}}
.tiles{{display:flex;flex-wrap:wrap;gap:12px}} .tiles div{{flex:1 1 180px;border:1px solid #c8ccd1;padding:12px}}
.tiles strong{{display:block;font-size:1.8rem}}
.row{{display:grid;grid-template-columns:minmax(0,9rem) 1fr 7.5rem;gap:8px;align-items:center;font-size:.9rem;margin:4px 0}}
.row i{{background:#eaecf0}} .row b{{display:block;height:14px;background:#36c}} .row em{{font-style:normal}}
</style></head><body>
<h1>Wikimedia affiliate reporting</h1>
<p>Built {date.today():%d %B %Y} from the Wikimedia Affiliates Data Portal on Meta-Wiki (CC BY-SA 4.0).</p>
<div class="tiles">{tiles}</div>
{charts}
</body></html>
"""
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote index.html")


if __name__ == "__main__":
    main()
