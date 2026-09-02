

import json

def is_number(v):
    try:
        float(v)          # accepts ints, floats, and numeric strings like "12.3"
        return True
    except (TypeError, ValueError):
        return False

missing_key = []   # combined dict exists, but no base_case_eps_5yr_cagr key
non_numeric = []   # key exists, but value isn't a number ("n/a", null, "", ...)
no_combined = []   # summaries has no usable "combined" dict at all

rows = ReportSummary.objects.exclude(summaries__isnull=True).values(
    "id", "company_id", "company__isin", "summaries"
)

for r in rows.iterator():
    combined = (r["summaries"] or {}).get("combined")
    if isinstance(combined, str):                 # combined may be a JSON string
        try:
            combined = json.loads(combined)
        except Exception:
            combined = None
    if not isinstance(combined, dict):
        no_combined.append((r["id"], r["company__isin"]))
        continue
    if "base_case_eps_5yr_cagr" not in combined:
        missing_key.append((r["id"], r["company__isin"]))
    elif not is_number(combined.get("base_case_eps_5yr_cagr")):
        non_numeric.append((r["id"], r["company__isin"], combined.get("base_case_eps_5yr_cagr")))

print("no combined dict :", len(no_combined))
print("key missing      :", len(missing_key))
print("non-numeric value:", len(non_numeric))
print()
print("KEY-MISSING  ids/isin:", missing_key)
print("NON-NUMERIC  ids/isin/value:", non_numeric)   # includes the bad value so you see 'n/a' etc.
