"""
QGIS (Python console or Processing script): the cadastral units within a radius of a point, as a memory point layer.

    1. Open the QGIS Python console, load this file and set CENTER, RADIUS_M and FILTERS below.
    2. Run. A layer "unacasa units" appears with one point per unit and the attributes of the search answer
       (address, use, built m², floor, energy letter, estimated sale value and rent, confidence).

Anonymous use is 20 calls a day per IP address and each page of 200 units is one call. Set UNACASA_TOKEN in the
environment for the quota of your account. Values of sale and rent are estimates with a range, not appraisals.
Sources and citation: the answer of the API; see https://unacasa.es/ficha-tecnica/.
"""
import json
import os
import urllib.parse
import urllib.request

from qgis.core import (QgsCoordinateReferenceSystem, QgsFeature, QgsField, QgsFields, QgsGeometry, QgsPointXY, QgsProject,
                       QgsVectorLayer)
from qgis.PyQt.QtCore import QVariant

CENTER = (40.4669, -3.6659)        # lat, lon (WGS84)
RADIUS_M = 300
FILTERS = {"use_code": "V"}        # cadastral use V = dwellings; codes from /search/fields?entity=unit
MAX_PAGES = 3                      # 3 pages x 200 units = 3 counted calls

BASE = "https://api.unacasa.es"
FIELDS = ["unit_ref", "parcel_ref", "address", "use_code", "property_kind", "built_m2", "floor_n", "door", "parcel_year",
          "energy_letter", "value_sale", "price_m2_sale", "rent_month", "value_confidence"]


def fetch(params):
    url = BASE + "/search?" + urllib.parse.urlencode(params, safe=",:")
    headers = {"Accept": "application/json", "User-Agent": "unacasa-qgis-example/0.1"}
    tok = os.environ.get("UNACASA_TOKEN")
    if tok:
        headers["Authorization"] = "Bearer " + tok
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
        return json.loads(r.read().decode())


params = {"entity": "unit", "near": f"{CENTER[0]},{CENTER[1]}", "radius": RADIUS_M, "limit": 200, "fields": ",".join(FIELDS)}
params.update(FILTERS)

fields = QgsFields()
for name in FIELDS:
    kind = QVariant.Double if name in ("built_m2", "value_sale", "price_m2_sale", "rent_month") else QVariant.Int if name in ("floor_n", "parcel_year") else QVariant.String
    fields.append(QgsField(name, kind))
fields.append(QgsField("citation", QVariant.String))

layer = QgsVectorLayer("Point?crs=EPSG:4326", "unacasa units", "memory")
layer.setCrs(QgsCoordinateReferenceSystem("EPSG:4326"))
prov = layer.dataProvider()
prov.addAttributes(fields)
layer.updateFields()

cursor, pages, n = None, 0, 0
while pages < MAX_PAGES:
    if cursor:
        params["cursor"] = cursor
    page = fetch(params)
    pages += 1
    for it in page.get("items", []):
        if it.get("lat") is None or it.get("lon") is None:
            continue
        f = QgsFeature(layer.fields())
        f.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(it["lon"], it["lat"])))
        f.setAttributes([it.get(k) for k in FIELDS] + [f"unacasa (2026), unit {it.get('unit_ref')}: https://unacasa.es/?u={it.get('unit_ref')}"])
        prov.addFeature(f)
        n += 1
    cursor = page.get("next_cursor")
    if not cursor:
        break

layer.updateExtents()
QgsProject.instance().addMapLayer(layer)
print(f"{n} units loaded in {pages} call(s); the search reported {page.get('count')} units in the radius")
