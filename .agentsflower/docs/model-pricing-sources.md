# Model pricing provenance

`tools/plan_route.py::lookup_model_pricing` reports a price only with a
documented source and an as-of date. A model with no documented price
resolves to the explicit unknown marker (`price_known: false`, rate
fields `null`), which consumers must render as N/A — never as $0.00 or
a guessed tariff.

`as_of` is the date the entry's provenance was recorded in this file.
The table rows were carried over from the pre-provenance price list on
2026-11-12 and are pending re-verification against current vendor
pricing pages.

| `source` value | Meaning |
|---|---|
| `devin acu seat billing (no published per-token price)` | Devin seats are billed per ACU, not per token; no per-token USD price is published. The $0.00/1M rate is the project's planning convention so token estimates stay comparable — it is not a vendor claim that use is free. |
| `local inference (no per-token vendor charge)` | Self-hosted/local models (Ollama & co.) carry no per-token vendor charge; $0.00 is the real per-token cost. |
| `operator-recorded vendor list price` | Vendor list price recorded by the project operator; verify against the vendor's current pricing page before quoting externally. |
| `model-options.json ...` | Price declared by the operator in `docs/model-options.json` (top-level `pricing` or a per-option `pricing`/`rate_per_1m`/`cost_per_1m` field); the file itself is the source, and an `as_of`/`source` field on the entry is honored. |
| `catalog pricing` | Price string supplied by a model catalog entry. |
