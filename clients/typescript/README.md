# unacasa TypeScript client

`fetch` based, no dependencies: Node 18 or later, Deno, Bun and browsers (the API answers `Access-Control-Allow-Origin: *`).

```
cd clients/typescript && npm install && npm run build     # or import src/index.ts directly with a TypeScript-aware runtime
```

```ts
import { Unacasa, UnacasaError } from "@unacasa/client";

const api = new Unacasa();                                   // anonymous: 20 calls a day per IP address
const found = await api.factsAt({ address: "Calle Zurbano 56", municipality: "Madrid", preset: "buyer_home" });
console.log(found.parcel.refcat, found.parcel.found_by?.matched);
for (const [key, f] of Object.entries(found.fields)) {
  if (f.status === "ok") console.log(key, f.value, f.unit, "|", f.source, "|", f.licence);
}
console.log(Unacasa.citation(found), api.quota);
```

With an account: create an API key at https://unacasa.es/account/ (section API keys) and pass `{ clientId, clientSecret, scopes: ["unacasa.read", "unacasa.valuation"] }`; the client requests and renews the short-lived token. Read the secret from the environment, never from source code.

Errors are `UnacasaError` with `status`, `error`, `detail`, `retryAfter` (429) and `needsScope` (403). Values of sale and rent are estimates with a confidence range, not appraisals; every field carries its source and licence.
