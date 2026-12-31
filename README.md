# GLPz US GLP-1 prices, fees and pharmacy coverage

Compare published cash prices for semaglutide and tirzepatide across US telehealth providers. Each listing includes its source and check date. Where the evidence supports it, GLPz separates the advertised price, first payment, next payment and estimated annual cost.

| Get the data | Repository snapshot | Latest public export |
| --- | --- | --- |
| JSON with listing counts, notes and nested records | [glpz-prices.json](glpz-prices.json) | [Download JSON](https://glpz.org/prices?format=json) |
| CSV with one row per listing | [glpz-prices.csv](glpz-prices.csv) | [Download CSV](https://glpz.org/prices?format=csv) |

[Explore the offers on Hugging Face](https://huggingface.co/datasets/bmadiuk/glpz-prices) · [Official MCP Registry entry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.lepontneuf%2Fglpz-prices/versions/latest)

Use [GLPz price data](https://glpz.org/price-data) for the API guide, dated editions and corrections. See the [price directory](https://glpz.org/prices), [payment examples](https://glpz.org/prices?format=md) or [changes since the baseline](https://glpz.org/prices?format=changes). The snapshot reflects the last repository refresh. Check the date on each row before quoting a price.

## Query the public API

[OpenAPI specification](openapi.json) · [APIs.json](apis.json) · [MCP server manifest](server.json)

[Search GLPz prices](https://glpz.org/api/quotes?drug=tirzepatide&state=FL&no_membership=true&limit=5) for tirzepatide listings with confirmed absence of a membership fee in Florida. No API key is required. Keep patient details and prescriptions out of queries.

```sh
curl -fsS 'https://glpz.org/api/quotes?drug=tirzepatide&state=FL&no_membership=true&limit=5'
```

Results are alphabetical. Pass the returned `next_offset` as `offset` until it is null. The default page size is 10 and the maximum is 25. Other filters include `provider`, `pharmacy`, `choice`, `dose_mg` with `drug`, `supply` and `quote_id`. False confirmation flags mean the condition could not be established.

## Connect an MCP client

Add `https://glpz.org/api/mcp` as a Streamable HTTP server. No credentials are needed. Use only public plan filters. Do not send patient data.

[Import the Postman examples](glpz.postman_collection.json) · [Connector status](https://glama.ai/mcp/connectors/io.github.lepontneuf/glpz-prices) · [December 31 research snapshot](https://github.com/lepontneuf/glpz-prices/releases/tag/study-2026-12-31-r3)

| Read-only tool | Purpose | Example input |
| --- | --- | --- |
| `search_glpz_prices` | Search listings by drug, state or fees | `{"drug": "semaglutide", "limit": 3}` |
| `compare_providers` | Compare two to four companies for the same drug | `{"providers": ["Collective", "Embody"], "drug": "tirzepatide", "supply": "1 month"}` |
| `get_provider_details` | Find a company’s plans, review and listed medical team | `{"provider": "Big Easy Weight Loss", "limit": 2}` |
| `find_pharmacies` | Find documented pharmacy routes by destination | `{"state": "FL", "drug": "tirzepatide", "limit": 3}` |
| `get_dose_prices` | Filter listings by weekly dose | `{"drug": "tirzepatide", "dose_mg": 5, "limit": 3}` |
| `calculate_treatment_cost` | Look up initial, next, six-month and annual costs where known | `{"quote_id": "q-0e97b57940412fe7"}` |
| `get_price_history` | See comparable dated records for one listing | `{"quote_id": "q-0e97b57940412fe7"}` |
| `get_price_index` | Read published one-month starting price medians and sources | `{"drug": "semaglutide"}` |

Use a current quote ID from search for payment and history requests. Same-day revisions count once. A single observation cannot establish a trend. The index covers a dated sample of package prices before separate fees.

## Read a listing

The JSON object contains `records`, `companies`, `listings`, `notes` and `baseline`. The baseline identifies the reference edition for tracking changes. Each CSV row corresponds to a JSON record. Parse the CSV with a CSV reader before decoding the JSON arrays in `fees` and `coverage`.

| Fields | Meaning |
| --- | --- |
| `quote_id`, `provider`, `category` | A listing identifier, company and listing type. A company plan and a pharmacy route can describe the same offer. |
| `medication`, `dose`, `formula`, `pharmacy`, `tier`, `limited` | Product, dose terms, formulation, pharmacy, plan tier and limited-supply flag. |
| `listed_usd`, `basis`, `supply` | Advertised amount and what it buys. Separate monthly rates from full package charges. Four weeks and one calendar month differ. |
| `first_usd`, `next_usd`, `next_terms`, `fees` | Known payment sequence and fees. A next payment can be a membership charge. Check the terms before adding fees to a total. |
| `year_usd`, `year_basis` | Estimated cost and calculation assuming unchanged price and eligibility. |
| `coverage`, `terms`, `expires` | Geographic rules, eligibility, other conditions and any stated expiry. A listed route cannot guarantee fulfillment. |
| `checked`, `source`, `citation`, `live` | Date checked, provider evidence, dated GLPz record when available and current listing link. |

Amounts are in US dollars. Missing fields mean unknown or inapplicable. Never substitute zero. Confirm pricing and eligibility directly with the provider. GLPz provides information only.

## Cite and verify

Credit GLPz and include the provider, medication, dose, pharmacy when known, supply, fees and check date. Link to the dated `citation` when present, otherwise identify the `live` link as subject to change. See an [archived payment example](https://glpz.org/prices?edition=2026-12-31&quote=q-0e97b57940412fe7).

[Review methods](https://glpz.org/how-we-review) · [Corrections](https://glpz.org/corrections) · [Terms of use](https://glpz.org/terms)

## Refresh the local snapshot

Run `python3 refresh.py` with Python 3.9 or newer and curl installed. The script downloads both public exports from GLPz, checks their structure and compares every row before replacing the local files. Review any differences before publishing a new snapshot.

## Daily updates

[Refresh GLPz prices](https://github.com/lepontneuf/glpz-prices/actions/workflows/refresh.yml) is scheduled for 14:37 UTC each day. It compares the public JSON and CSV field by field. A failed check stops publication. Changed files land together in one commit. The next step compares both Hugging Face downloads with that commit even when GitHub was already current. It repairs missing or different files and checks the downloads again.

Only the two price files are mirrored. The dataset card stays independent. Hugging Face authorizes this workflow on main using short-lived credentials. A manual run also exercises publication when the files already match. The source dates in the records describe when prices were checked. Running this workflow does not change those dates.
