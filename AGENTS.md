# Instructions for coding agents and assistants

This file tells an agent how to use the unacasa API and MCP server correctly. Read it before writing code against the API.

## What the service is

unacasa.es publishes the public data of every building, home and plot of Spain: cadastre, buildings, energy certificates, flood zones, climate normals, soil, terrain, surroundings, and estimated sale values and rent ranges. Coverage: all of Spain, 8 132 municipalities, about 53 million parcels and 83 million cadastral units, the foral cadastres of the Basque Country and Navarre included. Every value names its source, its licence and its date.

## Endpoints

- REST base URL: `https://api.unacasa.es`. OpenAPI: `https://api.unacasa.es/openapi.json`.
- MCP server: `https://mcp.unacasa.es/mcp` (streamable HTTP, JSON-RPC 2.0). OAuth 2.1 with dynamic client registration; metadata at `/.well-known/oauth-protected-resource`. A token is optional.
- Human documentation: `https://unacasa.es/developers/en/`. Methods and sources: `https://unacasa.es/ficha-tecnica/`.

## Identifiers, and which route answers which question

| You have | Use | You get |
|---|---|---|
| An address | `GET /facts?address=Calle Zurbano 56&municipality=Madrid` (postal code optional) or MCP `find_parcel` | the parcel, with `parcel.found_by` telling how it was matched (`precision`, `confidence`) |
| A point | `GET /facts?lat=40.43&lon=-3.69` or MCP `find_parcel` | the parcel at the point |
| A cadastral reference, 14 characters | `GET /facts/{refcat}` or MCP `get_parcel_facts` | the facts of the parcel |
| A unit reference, 20 characters | `GET /facts/unit/{unit_ref}` or MCP `get_unit_facts` | the facts of one flat, house, shop or parking space |
| A place name | `GET /places?q=Malasaña` or MCP `find_place` | places with `id`, `kind` and `breadcrumb`; streets and addresses too |
| An area page path or `place_id` | `GET /place-facts?path=/madrid/zona-malasana` or MCP `get_place_facts` | the figures of the area, as on its page |
| Filters | `GET /search?entity=unit&…` or MCP `search`; the filter fields come from `GET /search/fields?entity=unit` | units, parcels, buildings or agency adverts, with facets and a summary |
| Nothing yet | `GET /fields`, `GET /presets` or MCP `list_fields` | the catalogue of about 750 fields and the named selections |

Never guess a cadastral reference. Resolve an address or a point first.

## Selecting fields

A parcel answer without a selection returns every field, in parts (`next_cursor`). Prefer a selection: `preset=` one of `building`, `buyer_home`, `climate`, `soil`, `hazards`, `farmland`; or `groups=cadastre,energy`; or `fields=cadastre.summary.year_built_min,energy.profile.letter`. Field keys are `group.name`; the catalogue gives key, type, unit, label and description.

## Reading a field

```json
"cadastre.summary.year_built_min": {"value": 1972, "unit": null, "type": "number", "status": "ok",
  "source": "Catastro (común) INSPIRE", "source_provider": "Dirección General del Catastro",
  "source_url": "https://www.catastro.hacienda.gob.es/INSPIRE/", "licence": "Free reuse with attribution (DG Catastro)",
  "dataset_vintage": "DGC download of 14/08/2026"}
```

- `status` `ok`: use the value. `absent`: the source has no value for this parcel; it is not zero. `failed`: a layer failed for this call; retry later. `forbidden`: the token lacks the scope (`needs_scope` names it).
- `counts` gives how many fields are `ok`, `absent`, `failed`, `forbidden`. `partial_failures` lists the layers that failed.
- Values of sale and rent (`valuation.*`) are estimates with a confidence range. Call them estimates. They are not appraisals.
- Climate and soil values describe the grid cell around the parcel, not a measurement on the site.

## Quota and errors

- Anonymous: 20 calls a day per IP address over `/facts`, `/place-facts`, `/search`, `/places` and the MCP server; `/fields`, `/presets` and the OpenAPI file do not count. Free account token: 100 a day. Paid: no daily limit. Rate: 30 calls a second per IP, bursts of 60. The day resets at midnight, Madrid time.
- Read `X-Quota-Tier`, `X-Quota-Limit`, `X-Quota-Remaining` on every counted answer and stop before the limit.
- Errors are JSON: `{"error": "bad_request", "detail": "…"}`. `401` without a token = the daily anonymous level is used up (the detail carries the sign-up link). `429` with a token = the daily level is used up, or the rate; wait `Retry-After`. `403 insufficient_scope` = the key lacks `unacasa.valuation`.
- Tokens are short-lived. Request a new one when a call answers `X-Quota-Tier: anonymous` although you sent a token.

## Tokens

1. The user creates an API key at `https://unacasa.es/account/`, section API keys, with the scopes needed (`unacasa.read`, `unacasa.valuation`). The secret is shown once.
2. Exchange it: `POST https://auth.unacasa.es/realms/unacasa/protocol/openid-connect/token` with `grant_type=client_credentials`, `client_id`, `client_secret`, `scope=unacasa.read` (add `unacasa.valuation` when needed).
3. Send `Authorization: Bearer <access_token>`. Never write a secret into source code or a repository; read it from an environment variable (`UNACASA_CLIENT_ID`, `UNACASA_CLIENT_SECRET`).

## Search

`GET /search?entity=unit&property_kind=FLAT&built_m2.min=80&floor_position=top,intermediate&facing=S,SE&coast_m.max=2000&limit=50`. Filters are `code=value`, `code.min=`, `code.max=`, comma lists for several values; the codes and their operators come from `/search/fields?entity=…`. Scope the search with `place=<place_id>` (from `/places`), `near=lat,lon&radius=m`, `bbox=` or `poly=`. `summary=true` adds medians and counts; `facets=municipality` adds counts per value; `next_cursor` pages. Entities: `unit`, `parcel`, `building`, `listing` (agency adverts).

## Citation

Every answer carries `attribution.citation`, for example `unacasa (2026): parcela catastral 3665604VK4736F. https://unacasa.es/madrid/avenida-bruselas/36. Consultado el 11/12/2026.` When you publish a figure, give that line and the `source` of the field. Keep the licence names of the sources.

## Pitfalls seen in practice

- A 14-character reference is a parcel; 20 characters is a unit. The unit route refuses a parcel reference and the reverse.
- An address needs the municipality (name or INE code) or a postal code; a street name alone is ambiguous across Spain.
- `absent` is not zero. Do not sum or average over absent values.
- Do not loop over every parcel of a town with the facts route. Use `/search` with filters and `fields=` for lists, and the facts route for single parcels.
- Do not cache answers longer than a day without the `dataset_vintage`; sources update at different dates.
- Respect the daily quota in tests: one run of the contract tests of this repository costs five anonymous calls.

## MCP tools

`find_parcel`, `check_ref` (checks a reference: current, obsolete with its successors, or unknown), `find_place`, `get_parcel_facts`, `get_unit_facts`, `get_place_facts`, `get_valuation` (needs scope `unacasa.valuation`), `get_climate`, `get_soil`, `list_fields`, `search_fields`, `search`. Each tool answer starts with `cite_as`. For Claude, the plugin in [`plugins/unacasa`](plugins/unacasa) installs the server and a skill for these tools. Configurations per client are in [`mcp/README.md`](mcp/README.md).
