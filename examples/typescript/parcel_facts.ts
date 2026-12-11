/**
 * The facts of a parcel with the source of each value.
 *   npx tsx examples/typescript/parcel_facts.ts 3665604VK4736F        (or: deno run -A ..., bun run ...)
 * One counted call. Anonymous use: 20 calls a day per IP address; set UNACASA_TOKEN for your account.
 */
import { Unacasa, UnacasaError } from "../../clients/typescript/src/index.js";

const refcat = process.argv[2] ?? "3665604VK4736F";
const api = new Unacasa({ token: process.env.UNACASA_TOKEN });
try {
  const f = await api.facts(refcat, { preset: "building" });
  console.log(`${f.parcel.refcat} — ${f.parcel.page ?? f.parcel.url}`);
  console.log(`${f.counts.ok} facts with a value, ${f.counts.absent} absent, ${f.counts.forbidden} need a scope`);
  for (const [key, fact] of Object.entries(f.fields)) {
    if (fact.status !== "ok") continue;
    console.log(`${key.padEnd(40)} ${String(fact.value).padEnd(24)} ${fact.unit ?? ""}  | ${fact.source} | ${fact.licence}`);
  }
  console.log(`\n${f.attribution.citation}`);
  console.log(`${api.quota.remaining ?? "?"} of ${api.quota.limit ?? "?"} calls left today (${api.quota.tier})`);
} catch (e) {
  if (e instanceof UnacasaError) console.error(`${e.status} ${e.error}: ${e.detail}${e.retryAfter ? ` (retry after ${e.retryAfter} s)` : ""}`);
  else throw e;
}
