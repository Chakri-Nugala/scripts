# Report → Flat JSON Extraction Prompt

## Task

You are given up to three Indian-equity research reports as markdown text. Extract a fixed set of fields into one flat JSON object (no nesting). The three report types are:

- **Risk Probe** — forensic red-flag report (risk scorecard + stress scenarios).
- **Guidance Adherence** — management commitment scorecard (Met / Unmet / Borderline verdicts).
- **Revenue & EBITDA Estimates** — long-term scenario projection (Base / Bear / Bull cases).

Each report populates only its own keys. If a report type is missing from the input, set all of its keys to null.

## Input

<reports>
{{REPORTS}}
</reports>

## Keys to emit

Emit exactly these fifteen keys, flat:

### From Risk Probe

- **high_risk_count** — count of areas rated High Risk in the risk scorecard (the High/Medium/Low category table). Do not use the "X flagged / Y passed" checklist tally.
- **medium_risk_count** — count of areas rated Medium Risk in the same scorecard.
- **low_risk_count** — count of areas rated Low Risk in the same scorecard.
- **risk_probe_summary** — a single markdown string of 2–3 bullets (each line `- ...`, separated by `\n`). The qualitative character of the overall risk profile and what is existential / most severe. Do not restate the counts above.

### From Guidance Adherence

- **guidance_met_count** — commitments judged Met.
- **guidance_unmet_count** — commitments judged Unmet.
- **guidance_borderline_count** — commitments judged Borderline.
- **guidance_unassessable_count** — commitments that could not be assessed.
- **guidance_summary** — a single markdown string of 2–3 bullets (each line `- ...`, separated by `\n`). Where management can be trusted, where it cannot, and the underlying pattern that explains the split. Do not restate the counts above.

### From Revenue & EBITDA Estimates

- **base_case_revenue_5yr_cagr** — base-case revenue CAGR over the ~5-year forecast horizon, as a bare numeric percentage (e.g. 7.5 means 7.5%).
- **bull_case_revenue_5yr_cagr** — bull-case revenue CAGR, same format (e.g. 12.7).
- **bear_case_revenue_5yr_cagr** — bear-case revenue CAGR, same format.
- **revenue_estimate_summary** — a single markdown string of 2–3 bullets (each line `- ...`, separated by `\n`). The triggers that bring the thesis live and what drives the bull vs bear paths. Do not restate the CAGRs above.
- **base_case_eps_5yr_cagr** — base-case diluted EPS CAGR over the ~5-year forecast horizon, as a bare numeric percentage (e.g. 9.2 means 9.2%). Resolve in strict priority order, stopping at the first rung that applies:

  1. The EPS row's CAGR cell in the estimates table.
  2. Computed from the EPS row's absolute first-year and terminal-year values, where an EPS row exists but carries no CAGR cell.
  3. An X% that the report itself states as the rate EPS growth follows (the growth-only fallback, e.g. "EPS tracks PAT CAGR of X%").
  4. **Last resort only** — the PAT row's 5-year CAGR, used as a proxy, where no EPS line is carried anywhere in the report and the report has not linked PAT growth to EPS itself. Take it from the PAT row's CAGR cell; if the PAT row carries absolute values but no CAGR cell, compute the CAGR from its first-year and terminal-year values.
  5. `"n/a"` if none of the above exist.

  Only the base case is emitted — there is no bull/bear EPS key.

- **eps_estimate_summary** — a single markdown string of 1–2 bullets (each line `- ...`, separated by `\n`). Why base-case EPS growth diverges from or tracks revenue/PAT growth — margin flow-through to the bottom line, share-count movement (dilution drag, buyback, flat count), or minority-interest effects. **If the value came from rung 4, the first bullet must open with `PAT proxy:` and state that the figure is the PAT CAGR, that the report carried no EPS line, and that it therefore ignores any share-count change.** Do not restate any CAGR value. Qualitative only.

## Value rules

### Numbers

Counts → integers. CAGRs → bare numeric percent values, no `%` sign, no units, no currency.

Never wrap a numeric value in quotes when a number is applicable.

### Null / zero / n-a (count keys only)

Three distinct states, never collapsed into each other:

- Report type absent from input → key = null.
- Bucket is not part of that report's framework at all → key = `"n/a"` (string).
- Bucket exists in the report's framework and tallies to zero → key = `0` (integer). A genuine zero is a real finding and must be reported as a number, not as null or `"n/a"`.

Example: a guidance report that only uses Met / Unmet / Borderline verdicts has no "unassessable" bucket → `guidance_unassessable_count = "n/a"`.

EPS is `"n/a"` only when every rung of its priority chain fails — no EPS CAGR cell, no absolute EPS values to compute from, no stated PAT-link, and no PAT CAGR to fall back on (neither a stated cell nor absolute PAT values to compute one from). In that case `base_case_eps_5yr_cagr = "n/a"` and `eps_estimate_summary = "n/a"`. If the whole Revenue & EBITDA report is absent, both = null (per the report-absent rule).

### Summaries

- Each is a single JSON string containing minimum 2, maximum 3 markdown bullets (`eps_estimate_summary`: minimum 1, maximum 2).
- Format bullets as `-` lines joined by newlines (`\n` inside the string), e.g. `"- point one\n- point two"`.
- Each bullet is one tight point. Prioritise the reader getting the gist over hitting a bullet count.
- Qualitative only. Never duplicate a value that already lives in another key (no counts, no CAGRs). The `PAT proxy:` flag is the one permitted exception to the "no cross-key reference" rule, and even then it names the source, not the number.
- Report type absent → key = null.

## Output format

Return only the raw JSON object with all fifteen keys present.

The output must be strictly valid JSON, parseable by a strict parser:

- Double-quoted keys and string values.
- No trailing comma after the last key — the final key-value pair is followed directly by the closing brace.
- Newlines inside summary strings written as the two-character escape `\n`, never a literal line break inside the string.
- No markdown fences, no commentary, no text before or after the object. The first character of the output is `{` and the last is `}`.

Shape (placeholder values shown only to illustrate comma placement and types — real values follow the rules above):

{
  "high_risk_count": 2,
  "medium_risk_count": 3,
  "low_risk_count": 9,
  "risk_probe_summary": "- point one\n- point two",
  "guidance_met_count": 8,
  "guidance_unmet_count": 2,
  "guidance_borderline_count": 1,
  "guidance_unassessable_count": "n/a",
  "guidance_summary": "- point one\n- point two",
  "base_case_revenue_5yr_cagr": 12.1,
  "bull_case_revenue_5yr_cagr": 14.5,
  "bear_case_revenue_5yr_cagr": 6.2,
  "revenue_estimate_summary": "- point one\n- point two",
  "base_case_eps_5yr_cagr": 15.5,
  "eps_estimate_summary": "- point one"
}
