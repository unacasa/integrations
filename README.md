# unacasa integrations

**Official clients, AI integrations and geospatial tools for the property data of Spain published by unacasa.es.**

Connect applications, AI assistants and geographic information systems to the unacasa API and MCP server.

This repository provides installable clients, MCP configurations, reusable agent instructions, GIS integrations, working examples and automated tests.

The data: cadastral facts, building characteristics, estimated sale values and rent ranges, energy certificates, climate normals, flood exposure, terrain, soil and neighbourhood statistics for every building, home and plot of Spain, with the source, the licence and the date attached to every value.

**API documentation:** https://unacasa.es/developers/en/ · **OpenAPI:** https://api.unacasa.es/openapi.json · **MCP endpoint:** https://mcp.unacasa.es/mcp

## What you find here

| Folder | Content |
|---|---|
| [`clients/python`](clients/python) | Python client, standard library only, with token handling and paging |
| [`clients/typescript`](clients/typescript) | TypeScript client on `fetch`, typed answers |
| [`mcp`](mcp) | MCP configurations for Claude, Claude Code, Cursor, VS Code, Windsurf, ChatGPT and stdio-only clients |
| [`plugins/unacasa`](plugins/unacasa) | The Claude plugin: the MCP server and a skill with the method to use its tools, in one install |
| [`AGENTS.md`](AGENTS.md), [`skills`](skills) | Instructions for coding agents and assistants: identifiers, routes, quota, pitfalls, workflows |
| [`gis`](gis) | QGIS script, MapLibre page, GeoPandas example, PostGIS load of the research data |
| [`examples`](examples) | Working scripts: value a list of addresses, the homes of a street with their energy class, flood exposure of a municipality |
| [`tests`](tests) | Contract tests against the live API (5 anonymous calls per run) |
| [`openapi`](openapi) | A copy of the OpenAPI description with its retrieval date |
| [`data`](data) | The open CSV data of the flood exposure study, with its licence and citation |

## The Claude plugin

This repository is also a plugin marketplace for Claude Code. Two commands install the MCP server and the skill:

```
claude plugin marketplace add unacasa/integrations
claude plugin install unacasa@unacasa
```

Then ask a question about a Spanish address, or start the skill with `/unacasa:property-data`. The plugin has no code of its own: it holds the address of the MCP server and one instruction file. See [`plugins/unacasa`](plugins/unacasa).

## The service in one minute

- **Base URL** `https://api.unacasa.es`. Routes: `GET /facts/{refcat}`, `GET /facts?address=…&municipality=…` or `?lat=&lon=`, `GET /facts/unit/{unit_ref}`, `GET /fields`, `GET /presets`, `GET /search`, `GET /search/fields`, `GET /places`, `GET /place-facts`. The MCP server is `POST https://mcp.unacasa.es/mcp` (streamable HTTP, JSON-RPC 2.0).
- **Identifiers.** A parcel has a cadastral reference of 14 characters (`3665604VK4736F`). A unit (a flat, a house, a shop, a parking space) has a reference of 20 characters (`3700403VK4830B0001RI`). An area has a page path (`/madrid/zona-malasana`) or a `place_id` from `/places`.
- **Without a token**: 20 calls a day per IP address over `/facts`, `/place-facts`, `/search`, `/places` and the MCP server. `/fields`, `/presets` and the OpenAPI file do not count. **With a token** of a free account: 100 calls a day. Paid plans have no daily limit. Every counted answer carries `X-Quota-Tier`, `X-Quota-Limit` and `X-Quota-Remaining`.
- **Tokens.** Create an API key in your account (unacasa.es/account/, section API keys), then request a short-lived access token with the OAuth 2 client-credentials flow at `https://auth.unacasa.es/realms/unacasa/protocol/openid-connect/token`, and send it as `Authorization: Bearer`. Scope `unacasa.read` gives facts, search and places; `unacasa.valuation` adds the value estimates.
- **The answer.** One object per parcel: `parcel` (refcat, lat, lon, page), `fields` keyed by `group.name`, each with `value`, `unit`, `type`, `status` (`ok`, `absent`, `failed`, `forbidden`), `source`, `source_provider`, `source_url`, `licence`, `dataset_vintage`; `counts`; `partial_failures`; `attribution` with the citation to use.
- **Estimates.** Sale values and rents are estimates from statistical models, given with a confidence range. They are not appraisals.

## Quick start

Python, no dependencies:

```python
from unacasa import Unacasa

api = Unacasa()                                   # anonymous: 20 calls a day
facts = api.facts("3665604VK4736F", preset="building")
print(facts["parcel"]["page"], facts["counts"])
year = facts["fields"]["cadastre.summary.year_built_min"]
print(year["value"], year["source"], year["licence"])
```

TypeScript:

```ts
import { Unacasa } from "./clients/typescript/src/index.js";
const api = new Unacasa();
const found = await api.factsAt({ address: "Calle Zurbano 56", municipality: "Madrid", preset: "buyer_home" });
console.log(found.parcel.refcat, found.parcel.found_by);
```

An AI assistant: add the MCP server `https://mcp.unacasa.es/mcp` to your client ([how, per client](mcp/README.md)) and ask for the facts of an address.

## Reuse and citation

The integration code in this repository is open source under the MIT licence. Access to the data is governed by the [terms of unacasa.es](https://unacasa.es/terminos/) and by the licences of the original sources, which every field names. If you publish a figure, cite the source the field gives and the unacasa page; every answer carries an `attribution.citation` line ready to paste. Methods and sources: https://unacasa.es/ficha-tecnica/.

## Support

hola@unacasa.es, answer within two business days. Issues of this repository are for the clients, the examples and the documentation.
