"""
The flood exposure of a municipality: the counts of the open study data next to the figures of its unacasa page.

    python flood_ground_floors_municipality.py 46900      # INE code, or a name: python ... "Los Alcázares"

Study: Amo García, E. (2026). Casas, bajos y sótanos en zonas inundables de España (versión 1.1). unacasa.
https://unacasa.es/investigacion/viviendas-en-planta-baja-en-zona-inundable/ — data in ../../data/flood-ground-floors.
The page figures come from /place-facts (one counted call); the study counts come from the CSV (no call).
"""
import csv
import sys
import unicodedata

sys.path.insert(0, __file__.rsplit("/examples/", 1)[0] + "/clients/python")
from unacasa import Unacasa  # noqa: E402

DATA = __file__.rsplit("/examples/", 1)[0] + "/data/flood-ground-floors/municipios.csv"


def norm(s):
    """lower case, no accents; "Alcázares, Los" (the INE form) becomes "los alcazares"."""
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    if ", " in s:
        name, article = s.rsplit(", ", 1)
        s = f"{article} {name}"
    return " ".join(s.split())


def main(key):
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    row = next((r for r in rows if r["municipality_code"] == key), None) or next((r for r in rows if norm(r["municipality"]) == norm(key)), None)
    if not row:
        sys.exit(f"{key!r} is not in the study data (INE code of 5 digits or the municipality name)")
    print(f"{row['municipality']} (INE {row['municipality_code']}), study data of 29 November 2026:")
    print(f"  dwellings {int(row['dwellings']):,} · on parcels in the 100-year flood zone {int(row['dw_t100']):,}")
    print(f"  on the ground floor or below {int(row['ground_t100']):,} = recorded floor 0 {int(row['floor0_t100']):,} + below 0 {int(row['below0_t100']):,}"
          f" + houses with no recorded floor (assumption) {int(row['house_nofloor_t100']):,}")
    print(f"  of them also in the 10-year zone {int(row['ground_t100_and_t10']):,} · parking spaces below ground in the zone {int(row['parking_below_t100']):,}")
    api = Unacasa.from_env()
    hits = api.places(row["municipality"], kinds="municipality", limit=3)["hits"]
    hit = next((h for h in hits if h["kind"] == "municipality"), None)
    if hit:
        pf = api.place_facts(place_id=hit["id"], lang="en")
        print(f"\nThe page {pf['url']} ({pf['retrieved']}):")
        for d in pf["data"]:
            if any(k in d["id"] for k in ("population", "dwellings", "flood", "income", "price", "rent")):
                print(f"  {d['label']}: {d['value']} {d.get('unit') or ''} ({d.get('period') or ''}; {d.get('source') or ''})")
        print(f"  {pf['citation']}")
    print(f"\n{api.quota.remaining if api.quota.remaining is not None else '?'} calls left today")


if __name__ == "__main__":
    main(sys.argv[1])
