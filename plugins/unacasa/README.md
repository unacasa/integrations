# unacasa.es: real estate data of Spain

This plugin gives Claude the public facts of every property in Spain and an estimate of its sale value and rent, from [unacasa.es](https://unacasa.es). It has two parts:

- the **unacasa connector** (the MCP server `https://mcp.unacasa.es/mcp`): 12 tools that only read data;
- the skill **property-data**: the method to use the tools correctly (find the cadastral reference first, ask for a selection of fields, report estimates with their range, keep the source of each figure).

## What you can ask

- "What do you know about the building at Calle de Ferraz 94 in Madrid? Give me the year, the number of dwellings and the estimated value of the flats."
- "Give me the income, the population and the rents of the district of Chamberí in Madrid."
- "Find flats of more than 80 m² in Chamberí and list five with their estimated value."
- "What are the climate and the soil of the plot with the cadastral reference 8960310VK3786B?"
- "Is the cadastral reference 1364714VK4716C0010IX correct?"

Coverage: all of Spain, 8 132 municipalities, about 53 million parcels and 83 million cadastral units, the cadastres of the Basque Country and Navarre included. For a building and each of its units: use, surfaces, floors, year, energy certificate, planning class, terrain, flood zones and other hazards, sunlight, climate, soil, services near the building, and the estimated sale value and rent with a confidence range. For a municipality, district, neighbourhood, postal code or street: population, age, income, declared and estimated rents, estimated values, homes by kind and size, the official price trend and sales.

The data comes from the Spanish cadastre and other official open sources. Each figure names its source and its licence. The estimates are the result of statistical models of unacasa. They are not an appraisal.

## Install

In Claude Code:

```
claude plugin marketplace add unacasa/integrations
claude plugin install unacasa@unacasa
```

In Claude (chat) and Cowork: add the plugin from the plugin directory when it is listed there, then connect the unacasa connector on the page of the plugin.

If you have the unacasa connector already, the plugin uses the same server: you see one set of tools.

## Tools

`find_parcel`, `check_ref`, `get_parcel_facts`, `get_unit_facts`, `get_valuation`, `get_climate`, `get_soil`, `find_place`, `get_place_facts`, `search_fields`, `search`, `list_fields`. In Claude Code the skill is `/unacasa:property-data`; Claude also loads it by itself when a task names a Spanish address, a cadastral reference or a place.

## Account and limits

No account is necessary for the first 20 calls of a day. A free [unacasa account](https://unacasa.es/account/) gives 100 calls a day: sign in from the connector (OAuth; the plugin holds no key and no password). Paid plans have no daily limit.

## Data that the plugin sends

The plugin has no code of its own, and it stores nothing on your computer. When Claude uses a tool, the arguments of the call (the address, the cadastral reference, the place name, the search filters) go to `mcp.unacasa.es`, with your IP address and, if you signed in, the access authorisation of your unacasa account. unacasa keeps the call records and the daily counters for 12 months. The plugin does not send your conversation or your files. Privacy policy: https://unacasa.es/privacidad/en/

## Documentation and support

- Documentation of the API and the MCP server: https://unacasa.es/developers/en/
- Methods and sources: https://unacasa.es/ficha-tecnica/
- Support: https://unacasa.es/soporte/en/ or hola@unacasa.es (answer in 2 business days)

## Licence

The files of this plugin: MIT (see `LICENSE`). The data that the tools return stays under the terms of unacasa.es and the licence of each source, which each answer names.
