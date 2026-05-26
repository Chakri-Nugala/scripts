import json
from india.models import *
from django.db.models import Q

t = ConferenceCallDate.objects.filter(
    recording_link__isnull=False,
    transcript_pdf_link__isnull=False,
    insight_transcript_pdf_link__isnull=False,
)

result = {}
for i in t:
    isin = i.company.isin
    entry = {
        "company": i.company.short_name,
        "symbol": i.company.symbol if i.company.symbol else i.company.scrip_name,
        "timestamp": str(i.timestamp),
        "recording_link": i.recording_link,
        "tijori_transcript": i.transcript_pdf_link,
        "official_transcript": i.insight_transcript_pdf_link,
    }
    if isin not in result:
        result[isin] = []
    result[isin].append(entry)

with open("/tmp/concall.json", "w") as f:
    json.dump(result, f, indent=2)
