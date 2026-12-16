---
name: property-data
description: Facts, area figures and estimated sale and rent values for the homes, buildings, plots, streets and areas of Spain, from the unacasa tools. Use when a task names a Spanish address, a cadastral reference, a street, a neighbourhood, a postal code or a municipality and needs data about it.
---

# Property data of Spain with the unacasa tools

The unacasa tools read the public data of every building, home and plot of Spain (cadastre, energy certificates, planning, terrain, flood zones and other hazards, climate, soil, surroundings) and the sale and rent estimates of unacasa. All tools only read data. If the tools are not available, tell the user to connect the unacasa connector of this plugin.

## Which tool for which question

| The user gives | Tool | Result |
|---|---|---|
| An address or a point | `find_parcel` | the parcel reference (`refcat`, 14 characters) and how the address matched (`found_by`) |
| A reference that can be wrong or old | `check_ref` | if it is current, obsolete (with the references that replace it) or unknown, and the nearest references |
| A parcel reference, 14 characters | `get_parcel_facts` | the facts of the plot and its buildings |
| A unit reference, 20 characters | `get_unit_facts` | the facts of one flat, house, shop or parking space |
| A parcel, and the question is the value | `get_valuation` | the sale and rent estimates of the parcel and its units, with the range |
| A parcel, and the question is climate or soil | `get_climate`, `get_soil` | the climate normals, the soil of the area |
| A place name | `find_place` | the `place_id` and the kind of place |
| An area or a street | `get_place_facts` | the figures of its unacasa page: population, income, rents, values, homes, price trend |
| Conditions (kind, size, year, place) | `search`, with the filters of `search_fields` | units, parcels or buildings, with the count of the full result |
| A question about what data there is | `list_fields` | the catalogue of the fields, by group |

## Steps

1. **Find the identifier first.** Do not make a cadastral reference from memory or from its pattern. For an address, call `find_parcel` with the street and number in `address` and the town in `municipality` (or a postal code): a street name alone can be in many towns. Read `found_by.matched.precision`: `portal` is the exact door; `interpolated`, `nearest_number`, `street`, `postal_code` or `municipality` mean that the parcel is an approximation. Then tell the user which address matched, or ask for more data.
2. **Use the correct level.** 14 characters = a parcel (the plot and its buildings). 20 characters = one unit. The parcel tools refuse a unit reference and the unit tool refuses a parcel reference. To list the units of a building, call `search` with entity `unit` and the filter `parcel_ref`. For one flat, find its unit by floor and door in that list, then call `get_unit_facts`.
3. **Ask for a selection, not for all fields.** `get_parcel_facts` without a selection gives about 700 fields in parts. Give a `preset` (`buyer_home`, `building`, `hazards`, `climate`, `soil`, `farmland`), `groups` (for example `cadastre`, `energy`, `planning`, `hazards`, `valuation`) or `fields` (keys from `list_fields`; a key that ends in `*` is a prefix). When an answer has `next_cursor`, call again with the same arguments and `cursor` only if the answer to the user needs the other fields. When the question is only the value, call `get_valuation` and do not also ask `get_parcel_facts` for the group `valuation`: the two give the same estimates.
4. **Read the answer as it is.** Each field has `value`, `unit`, `src` (a key of the `sources` table of the answer: name, provider, licence) and `vintage` (the date of the data). A field that is not in the answer has no value: this is not zero, so do not sum or average over it. `counts.forbidden` above 0 means that fields need a sign-in with more access; `partial_failures` names the layers that failed in this call (try again later).
5. **Areas and streets.** Call `find_place` for the `place_id`, or give `get_place_facts` the path of the unacasa page (`/madrid`, `/madrid/distrito-chamberi`, `/28006`, `/madrid/calle-alcala`). Each row has its value, unit, period and source. To compare areas, call the tool one time for each area and compare rows with the same `id` and period.
6. **Lists.** For "find flats of more than 80 m² in Chamberí", call `search_fields` one time for the filter codes, then `search` with `filters`, a `place`, and `summary` or `facets` when the user wants totals. Do not call the facts tools for each row of a long list: ask `search` for the columns with `fields`.

## How to report

- **Estimates are estimates.** The sale and rent values come from the statistical models of unacasa. Give the range and the confidence with the value, use the word "estimate", and say that it is not an appraisal when the user will make a decision with it.
- **Climate and soil** describe the area around the parcel (grid cells), not a measurement on the site.
- **Sources.** Each tool answer starts with `cite_as`: give that line, with the link of the unacasa page, when you report figures. For an important figure, name its original source also (the `sources` table, or `source` in the rows of an area). Keep the licence names as they are.
- **Dates.** Sources have different dates. Give the `vintage` or the period of a figure when the date is important for the question (prices, rents, population).
- **No value found.** Say that the source has no value. Do not estimate it yourself.

## Limits

Without a sign-in, the tools answer 20 calls a day. A free unacasa account gives 100 calls a day, and the sign-in is in the connector. Plan the calls: one `find_parcel`, then one facts call with a selection, is sufficient for most questions. When a tool answers that the daily limit is used, tell the user that the sign-in gives more calls, and do not try the call again in the same day without it.

## Examples

- "What do you know about Calle Zurbano 56, Madrid?" → `find_parcel` (address `Calle Zurbano 56`, municipality `Madrid`) → `get_parcel_facts` with the preset `buyer_home` → an answer with the year, the dwellings, the energy class, the flood class, the estimated value with its range, and the `cite_as` line.
- "Is the reference 1364714VK4716C0010IX correct?" → `check_ref` → the answer gives the corrected control letters and the unit.
- "Income and rents of Chamberí" → `find_place` (name `Chamberí`, kind `district`) → `get_place_facts` with the `place_id`.

Documentation: https://unacasa.es/developers/en/ · Methods and sources: https://unacasa.es/ficha-tecnica/
