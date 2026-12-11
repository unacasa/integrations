"""
The homes of a street with their surface, floor, energy class and estimated value.

    python street_homes_energy.py "Calle Zurbano" Madrid

1. /places finds the street (kind street) in the municipality; 2. /search lists its dwellings (use code V) page by page.
Anonymous use: 20 calls a day; each page of 200 units is one call. Values are estimates with a range, not appraisals.
"""
import sys

sys.path.insert(0, __file__.rsplit("/examples/", 1)[0] + "/clients/python")
from unacasa import Unacasa  # noqa: E402


def main(street, municipality):
    api = Unacasa.from_env()
    hits = api.places(f"{street}, {municipality}", kinds="street", limit=5)["hits"]
    hits = [h for h in hits if any(b["kind"] == "municipality" and b["name"].lower() == municipality.lower() for b in h["breadcrumb"])] or hits
    if not hits:
        sys.exit(f"no street found for {street!r} in {municipality!r}")
    st = hits[0]
    print(f"{st['name']} ({', '.join(b['name'] for b in st['breadcrumb'][:2])}) place_id {st['id']}")
    fields = ["unit_ref", "address", "floor_n", "door", "built_m2", "energy_letter", "value_sale", "rent_month", "value_confidence"]
    n = 0
    letters = {}
    for u in api.search_all("unit", {"use_code": "V"}, place=st["id"], fields=fields, sort="address", limit=200, max_items=1000):
        n += 1
        letters[u.get("energy_letter") or "-"] = letters.get(u.get("energy_letter") or "-", 0) + 1
        v = f"{u['value_sale']:,.0f} € ({u.get('value_confidence', '').lower()} confidence)" if u.get("value_sale") else "no estimate"
        print(f"{u['address']:<40} floor {str(u.get('floor_n') or '-'):>3} {str(u.get('door') or ''):<4} {u.get('built_m2') or '-':>5} m²  energy {u.get('energy_letter') or '-'}  {v}")
    print(f"\n{n} homes; energy letters: {dict(sorted(letters.items()))}; {api.quota.remaining} calls left today")
    print("Values of sale are estimates with a confidence range, not appraisals. Source and citation: the unacasa page of each building.")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
