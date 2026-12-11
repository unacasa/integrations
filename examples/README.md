# Examples

Each example is a complete script. The Python ones use the client of this repository without any other dependency (`sys.path` points at `clients/python`; or `pip install ./clients/python` and drop that line).

| Example | Calls | What it shows |
|---|---|---|
| [python/value_addresses_from_csv.py](python/value_addresses_from_csv.py) | 1 per address | Addresses in a CSV → parcel, year, energy class, flood class, estimated value and rent with the range (needs the scope `unacasa.valuation`) |
| [python/street_homes_energy.py](python/street_homes_energy.py) | 1 + pages | The homes of a street with surface, floor, energy class and estimated value, from `/places` and `/search` |
| [python/flood_ground_floors_municipality.py](python/flood_ground_floors_municipality.py) | 1 | The flood exposure of a municipality from the open CSV of the study, next to the figures of its page |
| [typescript/parcel_facts.ts](typescript/parcel_facts.ts) | 1 | The facts of a parcel with the source of each value, in TypeScript |

Quota: anonymous use is 20 calls a day per IP address. Set `UNACASA_CLIENT_ID` and `UNACASA_CLIENT_SECRET` (an API key of your account) for 100 a day or more. Values of sale and rent are estimates with a confidence range; they are not appraisals. Keep the citation and the source of each field when you publish a result.
