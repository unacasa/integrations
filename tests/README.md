# Tests

`python -m unittest tests/test_api_contract.py -v` runs the contract tests against the live API: the documented routes answer the documented shapes (parcel, fields with status and source, counts, attribution; places; search; place facts; the error object).

One run costs 5 anonymous calls of the 20 a day per IP address. Set `UNACASA_TOKEN`, or `UNACASA_CLIENT_ID` and `UNACASA_CLIENT_SECRET`, to run under the quota of an account.

The GitHub workflow runs the suite on demand and once a week, never on every push, so the shared quota is not spent by mistake.
