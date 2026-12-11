"""
Addresses in a CSV -> the parcel, the year, the energy class, the flood class and the estimated value and rent.

    export UNACASA_CLIENT_ID=... UNACASA_CLIENT_SECRET=... UNACASA_SCOPES=unacasa.read,unacasa.valuation
    python value_addresses_from_csv.py addresses.csv > out.csv

addresses.csv columns: address, municipality (name or INE code), postal (optional).
Without the scope unacasa.valuation the valuation fields answer status "forbidden" and the columns stay empty.
Values are estimates with a confidence range, not appraisals. Each address is one counted call.
"""
import csv
import sys

sys.path.insert(0, __file__.rsplit("/examples/", 1)[0] + "/clients/python")
from unacasa import Unacasa, UnacasaError  # noqa: E402

FIELDS = ["cadastre.summary.year_built_min", "cadastre.summary.dwellings", "energy.profile.letter", "hazards.flood.class"]
OUT = ["address_in", "refcat", "page", "match", "confidence"] + [f.replace(".", "_") for f in FIELDS] + \
      ["value_sale_eur", "value_sale_low_eur", "value_sale_high_eur", "rent_month_eur", "valuation_status", "citation"]


def main(path):
    api = Unacasa.from_env()
    w = csv.DictWriter(sys.stdout, fieldnames=OUT)
    w.writeheader()
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                a = api.facts_at(address=r["address"], municipality=r.get("municipality") or None, postal=r.get("postal") or None,
                                 fields=FIELDS, groups="valuation")
            except UnacasaError as e:
                print(f"{r['address']}: {e}", file=sys.stderr)
                if e.status in (401, 429):
                    print("daily level used up; stop", file=sys.stderr)
                    break
                continue
            p, fl = a["parcel"], a["fields"]
            m = (p.get("found_by") or {}).get("matched") or {}
            row = {"address_in": r["address"], "refcat": p["refcat"], "page": p.get("page"), "match": m.get("precision"),
                   "confidence": m.get("confidence"), "citation": a["attribution"]["citation"]}
            for k in FIELDS:
                x = fl.get(k) or {}
                row[k.replace(".", "_")] = x.get("value") if x.get("status") == "ok" else ""
            # the valuation group (scope unacasa.valuation): the sum over the units of the parcel, with the low and high ends of the range
            val = {k: v for k, v in fl.items() if k.startswith("valuation.")}
            row["valuation_status"] = next((v["status"] for v in val.values()), "absent")
            for col, k in [("value_sale_eur", "valuation.sale.summary.value_sum"), ("value_sale_low_eur", "valuation.sale.summary.value_low_sum"),
                           ("value_sale_high_eur", "valuation.sale.summary.value_high_sum"), ("rent_month_eur", "valuation.rent.summary.value_sum")]:
                row[col] = val[k]["value"] if k in val and val[k]["status"] == "ok" else ""
            w.writerow(row)
            print(f"{r['address']} -> {p['refcat']} ({api.quota.remaining} calls left today)", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
