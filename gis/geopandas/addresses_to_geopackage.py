"""
A CSV of addresses -> a GeoPackage of parcel points with the facts you choose.

    pip install geopandas pyproj shapely        (the unacasa client has no dependencies)
    python addresses_to_geopackage.py addresses.csv out.gpkg

addresses.csv has the columns: address, municipality (name or INE code), postal (optional).
Each address is one counted call (anonymous: 20 a day per IP address; set UNACASA_CLIENT_ID and UNACASA_CLIENT_SECRET for
the quota of your account). Values of sale and rent are estimates with a range, not appraisals, and need the scope
unacasa.valuation. Keep the source and licence columns when you publish the result.
"""
import csv
import sys

import geopandas as gpd
from shapely.geometry import Point

sys.path.insert(0, __file__.rsplit("/gis/", 1)[0] + "/clients/python")
from unacasa import Unacasa, UnacasaError  # noqa: E402

FIELDS = ["cadastre.summary.year_built_min", "cadastre.summary.dwellings", "cadastre.summary.declared_floors_above", "energy.profile.letter", "hazards.flood.class",
          "climate.year.tmean_c", "valuation.sale.summary.value_avg"]


def main(src, dst):
    api = Unacasa.from_env()
    rows = []
    with open(src, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                a = api.facts_at(address=r["address"], municipality=r.get("municipality") or None, postal=r.get("postal") or None, fields=FIELDS)
            except UnacasaError as e:
                print(f"{r['address']}: {e}", file=sys.stderr)
                if e.status in (401, 429):
                    break
                continue
            p = a["parcel"]
            row = {"address_in": r["address"], "refcat": p["refcat"], "page": p.get("page"),
                   "match_precision": (p.get("found_by") or {}).get("matched", {}).get("precision"),
                   "match_confidence": (p.get("found_by") or {}).get("matched", {}).get("confidence"),
                   "citation": a["attribution"]["citation"], "geometry": Point(p["lon"], p["lat"])}
            for k in FIELDS:
                fld = a["fields"].get(k) or {}
                row[k.replace(".", "_")] = fld.get("value") if fld.get("status") == "ok" else None
                row[k.replace(".", "_") + "_source"] = fld.get("source")
                row[k.replace(".", "_") + "_licence"] = fld.get("licence")
            rows.append(row)
            print(f"{r['address']} -> {p['refcat']} ({api.quota.remaining} calls left today)")
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")
    gdf.to_file(dst, layer="parcels", driver="GPKG")
    print(f"{len(gdf)} parcels written to {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
