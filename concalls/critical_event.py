import json
from hedwig.models import CriticalEvent

company_ids = [242, 4800]

t = CriticalEvent.objects.filter(company_id__in=company_ids).values(
    "company__isin",
    "company__compname",
    "score",
    "data",
)

t = CriticalEvent.objects.filter(score__gte=7).values(
    "company__isin",
    "company__compname",
    "score",
    "data",
)[:10]

result = {}
for i in t:
    isin = i["company__isin"]
    entry = {
        "compname": i["company__compname"],
        "score": i["score"],
        "data": i["data"],
    }
    if isin not in result:
        result[isin] = []
    result[isin].append(entry)

with open("/tmp/critical_events.json", "w") as f:
    json.dump(result, f, indent=2)
