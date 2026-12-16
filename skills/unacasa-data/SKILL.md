---
name: unacasa-data
description: Look up the public data of any building, home, plot or area of Spain (cadastre, energy certificate, flood exposure, climate, soil, estimated value and rent) through the unacasa API or MCP server. Use when a task names a Spanish address, a cadastral reference, a street, a neighbourhood or a municipality and needs facts about it.
---

# unacasa data

## When to use

A task needs facts about a place in Spain: a building or a home (year, surface, floors, energy class, flood class, estimated value), a street or neighbourhood (population, income, rents, prices), or a list of homes that match filters.

## Steps

1. Resolve the identifier first. An address: `GET https://api.unacasa.es/facts?address=<street and number>&municipality=<town>&preset=buyer_home`. A point: `?lat=&lon=`. A place name: `GET /places?q=<name>`. Never guess a cadastral reference.
2. Ask for a selection, not everything: `preset=` (`building`, `buyer_home`, `climate`, `soil`, `hazards`, `farmland`), `groups=` or `fields=`. The catalogue is `GET /fields` (free of quota).
3. Read `status` on every field. `ok` = use the value. `absent` = no value, not zero. `forbidden` = the token lacks a scope. `failed` = retry later.
4. Report estimates as estimates with their range, and give the citation from `attribution.citation` and the `source` of each field.
5. Watch `X-Quota-Remaining`. Anonymous use is 20 calls a day per IP address. With a token (`Authorization: Bearer`, client-credentials at `https://auth.unacasa.es/realms/unacasa/protocol/openid-connect/token`) a free account has 100 a day.

## With an MCP client

Add `https://mcp.unacasa.es/mcp`. Tools: `find_parcel`, `check_ref`, `find_place`, `get_parcel_facts`, `get_unit_facts`, `get_place_facts`, `get_valuation`, `get_climate`, `get_soil`, `list_fields`, `search_fields`, `search`. The same rules apply: resolve first, select fields, read `status`, cite.

## Reference

Full instructions: AGENTS.md of https://github.com/unacasa/integrations. Documentation: https://unacasa.es/developers/en/. Methods and sources: https://unacasa.es/ficha-tecnica/.
