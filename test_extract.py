"""Run with: python test_extract.py"""
from dashboard import up_to_date_share
from extract import parse

SAMPLE = """return {
\t{
\t\tunique_id = 'a1',
\t\tgroup_name = 'Côte d\\'Ivoire User Group',
\t\tboard_contacts = 'A Person (President)',
\t},
}
"""

rows = parse(SAMPLE, ["unique_id", "group_name", "region"])
assert rows == [{"unique_id": "a1", "group_name": "Côte d'Ivoire User Group", "region": ""}]

try:
    parse(SAMPLE.replace("\t{", "  {"), ["unique_id"])
except ValueError:
    pass
else:
    raise AssertionError("a layout change must not pass silently")

flags = ["Tick", "Tick-N", "Cross", "Cross-N"]
sample = [{"recognition_status": "recognised", "uptodate_reporting": f, "region": "X"} for f in flags]
sample.append({"recognition_status": "derecognised", "uptodate_reporting": "Cross", "region": "X"})
assert up_to_date_share(sample, "region") == {"X": (2, 4)}

print("ok")
