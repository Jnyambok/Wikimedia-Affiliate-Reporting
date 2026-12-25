# Wikimedia affiliate reporting

A small look at how consistently Wikimedia affiliates report: a Python pull from Meta-Wiki and a one-page dashboard (`index.html`).

**[View the live dashboard](https://jnyambok.github.io/Wikimedia-Affiliate-Reporting/)**

![Dashboard showing reporting by region, affiliate type and year](dashboard.png)

## Findings (data pulled 25 December 2026)

- 97% of the 184 recognised affiliates are flagged up to date on reporting, and every region is at 93% or higher.
- That figure leaves out derecognised affiliates, so it likely looks better than the full history would.
- Activity reports on record drop from 222 for 2023 to 58 for 2025. This may be late entry or reporting through other systems, so it is worth checking against the compliance flag before reading it as missed reporting.

## Run

Python 3, no packages needed.

```powershell
python extract.py
```

```powershell
python dashboard.py
```

## Data

From the [Wikimedia Affiliates Data Portal](https://meta.wikimedia.org/wiki/Wikimedia_Affiliates_Data_Portal/Organizations_Information) on Meta-Wiki, licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The CSVs keep a subset of fields; contact and board member names are not saved.
