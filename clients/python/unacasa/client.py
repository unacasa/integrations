"""
A small client for https://api.unacasa.es (standard library only, Python 3.9+).

    from unacasa import Unacasa
    api = Unacasa()                                  # anonymous: 20 calls a day per IP address
    api = Unacasa(token="...")                       # a token you already hold
    api = Unacasa.from_env()                         # UNACASA_TOKEN, or UNACASA_CLIENT_ID + UNACASA_CLIENT_SECRET

    api.facts("3665604VK4736F", preset="building")
    api.facts_at(address="Calle Zurbano 56", municipality="Madrid", fields=["cadastre.summary.year_built_min"])
    api.unit_facts("3700403VK4830B0001RI")
    api.places("Malasaña")
    api.place_facts(path="/madrid/zona-malasana", lang="en")
    api.search("unit", {"property_kind": "FLAT", "built_m2.min": 80}, near=(40.4669, -3.6659), radius_m=300, summary=True)
    for item in api.search_all("unit", {"energy_letter": "A"}, place=place_id, limit=200): ...

Every counted answer updates `api.quota` (tier, limit, remaining). Errors raise UnacasaError with .status, .error, .detail,
.retry_after. Values of sale and rent are estimates with a range, not appraisals; every field carries its source and licence.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Tuple, Union

BASE_URL = "https://api.unacasa.es"
TOKEN_URL = "https://auth.unacasa.es/realms/unacasa/protocol/openid-connect/token"
USER_AGENT = "unacasa-python-client/0.1.0 (+https://github.com/unacasa/integrations)"


class UnacasaError(Exception):
    """An error answer of the API: status, error code, detail, retry_after seconds (429), needs_scope (403)."""

    def __init__(self, status: int, error: str, detail: str = "", retry_after: Optional[int] = None, needs_scope: Optional[str] = None):
        super().__init__(f"{status} {error}: {detail}")
        self.status, self.error, self.detail, self.retry_after, self.needs_scope = status, error, detail, retry_after, needs_scope


@dataclass
class Quota:
    tier: Optional[str] = None
    limit: Optional[int] = None
    remaining: Optional[int] = None


def _join_list(v: Union[str, Sequence[str], None]) -> Optional[str]:
    if v is None:
        return None
    return v if isinstance(v, str) else ",".join(v)


class Unacasa:
    def __init__(self, token: Optional[str] = None, base_url: str = BASE_URL, timeout: float = 30.0,
                 client_id: Optional[str] = None, client_secret: Optional[str] = None,
                 scopes: Sequence[str] = ("unacasa.read",)):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._token = token
        self._token_expires = 0.0
        self._client_id, self._client_secret, self._scopes = client_id, client_secret, tuple(scopes)
        self.quota = Quota()

    @classmethod
    def from_env(cls, **kw) -> "Unacasa":
        """UNACASA_TOKEN, or UNACASA_CLIENT_ID + UNACASA_CLIENT_SECRET (+ UNACASA_SCOPES, comma separated)."""
        scopes = tuple(s for s in os.environ.get("UNACASA_SCOPES", "unacasa.read").split(",") if s)
        return cls(token=os.environ.get("UNACASA_TOKEN"), client_id=os.environ.get("UNACASA_CLIENT_ID"),
                   client_secret=os.environ.get("UNACASA_CLIENT_SECRET"), scopes=scopes, **kw)

    # ------------------------------------------------------------------ token
    def token(self) -> Optional[str]:
        """The access token: the one given, or a fresh client-credentials token (cached until 60 s before it expires)."""
        if self._client_id and self._client_secret and (not self._token or time.time() >= self._token_expires):
            body = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": self._client_id,
                                           "client_secret": self._client_secret, "scope": " ".join(self._scopes)}).encode()
            req = urllib.request.Request(TOKEN_URL, data=body, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                t = json.loads(r.read().decode())
            self._token = t["access_token"]
            self._token_expires = time.time() + float(t.get("expires_in", 300)) - 60
        return self._token

    # ------------------------------------------------------------------ transport
    def get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Any:
        """One GET; raises UnacasaError on a JSON error answer; updates self.quota from the X-Quota-* headers."""
        q = {k: v for k, v in (params or {}).items() if v is not None and v != ""}
        for k, v in list(q.items()):
            if isinstance(v, bool):
                q[k] = "true" if v else "false"
        url = self.base_url + path + ("?" + urllib.parse.urlencode(q, safe=",:/") if q else "")
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        tok = self.token()
        if tok:
            headers["Authorization"] = "Bearer " + tok
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                self._quota_from(r.headers)
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            self._quota_from(e.headers)
            try:
                body = json.loads(e.read().decode())
            except Exception:
                body = {}
            ra = e.headers.get("Retry-After")
            raise UnacasaError(e.code, body.get("error", "http_error"), body.get("detail", e.reason),
                               int(ra) if ra and ra.isdigit() else None, body.get("needs_scope")) from None

    def _quota_from(self, h) -> None:
        tier, lim, rem = h.get("X-Quota-Tier"), h.get("X-Quota-Limit"), h.get("X-Quota-Remaining")
        if tier:
            self.quota = Quota(tier, int(lim) if lim and lim.isdigit() else None, int(rem) if rem and rem.isdigit() else None)

    # ------------------------------------------------------------------ facts
    def facts(self, refcat: str, fields: Union[str, Sequence[str], None] = None, groups: Union[str, Sequence[str], None] = None,
              preset: Optional[str] = None) -> Dict[str, Any]:
        """The facts of a parcel (cadastral reference of 14 characters)."""
        return self.get(f"/facts/{urllib.parse.quote(refcat)}", {"fields": _join_list(fields), "groups": _join_list(groups), "preset": preset})

    def facts_at(self, address: Optional[str] = None, municipality: Optional[str] = None, postal: Optional[str] = None,
                 lat: Optional[float] = None, lon: Optional[float] = None, fields: Union[str, Sequence[str], None] = None,
                 groups: Union[str, Sequence[str], None] = None, preset: Optional[str] = None) -> Dict[str, Any]:
        """The facts of the parcel at an address (give the municipality or the postal code) or at a WGS84 point."""
        return self.get("/facts", {"address": address, "municipality": municipality, "postal": postal, "lat": lat, "lon": lon,
                                   "fields": _join_list(fields), "groups": _join_list(groups), "preset": preset})

    def unit_facts(self, unit_ref: str, fields: Union[str, Sequence[str], None] = None, groups: Union[str, Sequence[str], None] = None,
                   preset: Optional[str] = None, parcel: Optional[bool] = None) -> Dict[str, Any]:
        """The facts of a cadastral unit (reference of 20 characters); parcel=True adds the facts of its parcel."""
        return self.get(f"/facts/unit/{urllib.parse.quote(unit_ref)}", {"fields": _join_list(fields), "groups": _join_list(groups),
                                                                        "preset": preset, "parcel": parcel})

    def fields(self, group: Optional[str] = None, entity: Optional[str] = None) -> Dict[str, Any]:
        """The catalogue of the facts (does not count against the quota)."""
        return self.get("/fields", {"group": group, "entity": entity})

    def presets(self) -> Dict[str, Any]:
        """The named field selections: building, buyer_home, climate, soil, hazards, farmland (does not count)."""
        return self.get("/presets")

    # ------------------------------------------------------------------ places
    def places(self, q: str, kinds: Union[str, Sequence[str], None] = None, limit: Optional[int] = None) -> Dict[str, Any]:
        """Places, streets and addresses by name: hits with id, kind, name, breadcrumb, lat, lon."""
        return self.get("/places", {"q": q, "kinds": _join_list(kinds), "limit": limit})

    def place_facts(self, path: Optional[str] = None, place_id: Optional[str] = None, lang: Optional[str] = None) -> Dict[str, Any]:
        """The figures of an area or a street, by its unacasa page path (/madrid/zona-malasana) or its place_id."""
        return self.get("/place-facts", {"path": path, "place_id": place_id, "lang": lang})

    # ------------------------------------------------------------------ search
    def search_fields(self, entity: str = "unit", lang: Optional[str] = None) -> Dict[str, Any]:
        """The filter fields of a search entity: code, label, type, ops, facet, sortable."""
        return self.get("/search/fields", {"entity": entity, "lang": lang})

    def search(self, entity: str = "unit", filters: Optional[Dict[str, Any]] = None, place: Optional[str] = None,
               near: Optional[Tuple[float, float]] = None, radius_m: Optional[int] = None, bbox: Optional[Sequence[float]] = None,
               poly: Optional[str] = None, q: Optional[str] = None, sort: Optional[str] = None,
               fields: Union[str, Sequence[str], None] = None, facets: Union[str, Sequence[str], None] = None,
               summary: Optional[bool] = None, limit: Optional[int] = None, cursor: Optional[str] = None) -> Dict[str, Any]:
        """Search units, parcels, buildings or agency adverts. filters = {"property_kind": "FLAT", "built_m2.min": 80, ...}
        (the codes and operators come from search_fields). Scope with place=<place_id>, near=(lat, lon) + radius_m, bbox or poly."""
        params: Dict[str, Any] = {"entity": entity, "place": place, "radius": radius_m, "poly": poly, "q": q, "sort": sort,
                                  "fields": _join_list(fields), "facets": _join_list(facets), "summary": summary, "limit": limit, "cursor": cursor}
        if near:
            params["near"] = f"{near[0]},{near[1]}"
        if bbox:
            params["bbox"] = ",".join(str(x) for x in bbox)
        for k, v in (filters or {}).items():
            params[k] = _join_list(v) if isinstance(v, (list, tuple)) else v
        return self.get("/search", params)

    def search_all(self, entity: str = "unit", filters: Optional[Dict[str, Any]] = None, max_items: Optional[int] = None,
                   **kw) -> Iterator[Dict[str, Any]]:
        """Iterate over every item of a search, page by page (each page is one counted call)."""
        n = 0
        cursor = None
        while True:
            page = self.search(entity, filters, cursor=cursor, **kw)
            for item in page.get("items", []):
                yield item
                n += 1
                if max_items is not None and n >= max_items:
                    return
            cursor = page.get("next_cursor")
            if not cursor:
                return

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def values(facts: Dict[str, Any], only_ok: bool = True) -> Dict[str, Any]:
        """{field key: value} from a facts answer; by default only the fields with status ok."""
        return {k: f.get("value") for k, f in facts.get("fields", {}).items() if not only_ok or f.get("status") == "ok"}

    @staticmethod
    def citation(answer: Dict[str, Any]) -> Optional[str]:
        """The citation line of an answer (facts or place facts)."""
        a = answer.get("attribution") or {}
        return a.get("citation") or answer.get("citation") or answer.get("cite_as")
