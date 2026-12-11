# unacasa Python client

Standard library only, Python 3.9 or later. Install from this repository:

```
pip install ./clients/python
```

```python
from unacasa import Unacasa, UnacasaError

api = Unacasa()                       # anonymous: 20 calls a day per IP address
found = api.facts_at(address="Calle Zurbano 56", municipality="Madrid", preset="buyer_home")
print(found["parcel"]["refcat"], found["parcel"]["found_by"]["matched"])
for key, f in found["fields"].items():
    if f["status"] == "ok":
        print(key, f["value"], f["unit"], "|", f["source"], "|", f["licence"])
print(api.citation(found))
print(api.quota)                       # Quota(tier='anonymous', limit=20, remaining=19)
```

With an account: create an API key at https://unacasa.es/account/ (section API keys), then

```
export UNACASA_CLIENT_ID=...  UNACASA_CLIENT_SECRET=...  UNACASA_SCOPES=unacasa.read,unacasa.valuation
```

and `Unacasa.from_env()` requests and renews the short-lived token for you. Never put the secret in code.

Errors raise `UnacasaError` with `status`, `error`, `detail`, `retry_after` (429) and `needs_scope` (403). Values of sale and rent are estimates with a confidence range, not appraisals; every field carries its source and licence, and `Unacasa.citation(answer)` gives the line to cite.
