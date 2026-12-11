# GIS integrations

| Tool | File | What it does |
|---|---|---|
| QGIS | [qgis/load_units_near.py](qgis/load_units_near.py) | A PyQGIS script: the cadastral units around a point as a memory point layer with address, surface, floor, energy class and estimated value |
| MapLibre GL JS | [maplibre/index.html](maplibre/index.html) | A web map: click a building and read its facts from the API (works from a static file, the API allows cross-origin calls) |
| GeoPandas | [geopandas/addresses_to_geopackage.py](geopandas/addresses_to_geopackage.py) | A CSV of addresses becomes a GeoPackage of parcel points with the facts you choose |
| PostGIS | [postgis/load_flood_study.sql](postgis/load_flood_study.sql) | Loads the open data of the flood exposure study and joins it to your municipality layer by INE code |

The API gives points (the parcel centroid as `parcel.lat`, `parcel.lon`; the unit position in search items) and facts. It does not serve the parcel polygons: those are the open data of the Dirección General del Catastro (INSPIRE services) and of the foral cadastres, which these scripts leave to the user's own layers.

Every value carries its source and licence. When you publish a map, keep the credit lines of the sources (the cadastre, INE, AEMET, IGN and the others named in the fields) and the citation of unacasa.
