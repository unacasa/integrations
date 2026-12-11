"""
Contract tests against the live unacasa API: the routes answer the documented shapes.

    python -m unittest tests/test_api_contract.py -v         (or: pytest tests)

One run costs 5 anonymous calls (20 a day per IP address); set UNACASA_TOKEN or UNACASA_CLIENT_ID/SECRET for more.
The two free routes (/fields, /presets) are tested too and do not count.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "clients", "python"))
from unacasa import Unacasa, UnacasaError  # noqa: E402

REFCAT = "3665604VK4736F"              # avenida Bruselas 36, Madrid
FACT_KEYS = {"value", "unit", "type", "status", "source", "licence"}


class ApiContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api = Unacasa.from_env()

    def test_presets_free(self):
        p = self.api.presets()["presets"]
        self.assertTrue({"building", "buyer_home", "climate", "soil", "hazards", "farmland"} <= {x["code"] for x in p})

    def test_fields_catalogue_free(self):
        d = self.api.fields()
        items = d.get("fields") or d.get("items") or d
        self.assertGreater(len(items), 500)

    def test_facts_by_refcat(self):                                    # call 1
        f = self.api.facts(REFCAT, preset="building")
        self.assertEqual(f["parcel"]["refcat"], REFCAT)
        self.assertTrue(f["parcel"]["page"].startswith("https://unacasa.es/"))
        self.assertEqual(set(f["counts"]), {"ok", "absent", "failed", "forbidden"})
        self.assertGreater(f["counts"]["ok"], 50)
        for key, fact in f["fields"].items():
            self.assertIn(".", key)
            self.assertTrue(FACT_KEYS <= set(fact), key)
            self.assertIn(fact["status"], ("ok", "absent", "failed", "forbidden"))
        self.assertIn("citation", f["attribution"])
        self.assertIsNotNone(self.api.quota.tier)

    def test_facts_by_address(self):                                   # call 2
        f = self.api.facts_at(address="Calle Zurbano 56", municipality="Madrid", fields=["cadastre.summary.year_built_min"])
        self.assertEqual(f["parcel"]["refcat"], "1364714VK4716C")
        self.assertEqual(f["parcel"]["found_by"]["matched"]["precision"], "portal")
        self.assertIn("cadastre.summary.year_built_min", f["fields"])

    def test_places(self):                                             # call 3
        p = self.api.places("Malasaña", limit=3)
        self.assertGreaterEqual(p["count"], 1)
        hit = p["hits"][0]
        for k in ("id", "kind", "name", "breadcrumb"):
            self.assertIn(k, hit)

    def test_search_near(self):                                        # call 4
        s = self.api.search("unit", {"use_code": "V"}, near=(40.4344, -3.6929), radius_m=150, limit=5, summary=True)
        self.assertEqual(s["entity"], "unit")
        self.assertGreater(s["count"], 0)
        self.assertLessEqual(len(s["items"]), 5)
        for k in ("ref", "unit_ref", "parcel_ref", "lat", "lon"):
            self.assertIn(k, s["items"][0])
        self.assertIn("units", s["summary"])

    def test_place_facts(self):                                        # call 5
        pf = self.api.place_facts(path="/madrid/zona-malasana", lang="en")
        self.assertEqual(pf["path"], "/madrid/zona-malasana")
        ids = {d["id"] for d in pf["data"]}
        self.assertIn("population", ids)
        self.assertTrue(pf["citation"].startswith("unacasa ("))

    def test_error_shape(self):                                        # a bad reference answers 400 without a counted call
        with self.assertRaises(UnacasaError) as cm:
            self.api.facts("XXXX")
        self.assertEqual(cm.exception.status, 400)
        self.assertEqual(cm.exception.error, "bad_request")


if __name__ == "__main__":
    unittest.main()
