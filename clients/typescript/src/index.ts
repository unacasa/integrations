/**
 * unacasa API client for TypeScript / JavaScript (fetch based, no dependencies; Node 18+, Deno, Bun, browsers).
 *
 *   import { Unacasa } from "@unacasa/client";          // or from "./clients/typescript/src/index.js"
 *   const api = new Unacasa();                            // anonymous: 20 calls a day per IP address
 *   const api = new Unacasa({ token });                   // a token you hold
 *   const api = new Unacasa({ clientId, clientSecret, scopes: ["unacasa.read", "unacasa.valuation"] });
 *
 *   await api.facts("3665604VK4736F", { preset: "building" });
 *   await api.factsAt({ address: "Calle Zurbano 56", municipality: "Madrid", fields: ["cadastre.summary.year_built_min"] });
 *   await api.places("Malasaña");
 *   await api.search("unit", { property_kind: "FLAT", "built_m2.min": 80 }, { near: [40.4669, -3.6659], radiusM: 300, summary: true });
 *
 * Values of sale and rent are estimates with a range, not appraisals; every field names its source and licence.
 * The API allows cross-origin calls (Access-Control-Allow-Origin: *), so the client works in a browser too.
 */

export const BASE_URL = "https://api.unacasa.es";
export const TOKEN_URL = "https://auth.unacasa.es/realms/unacasa/protocol/openid-connect/token";

export type FactStatus = "ok" | "absent" | "failed" | "forbidden";

export interface Fact {
  value: unknown;
  unit: string | null;
  type: string;
  status: FactStatus;
  source: string;
  source_provider?: string;
  source_url?: string;
  licence: string;
  dataset_vintage?: string | null;
  loaded_on?: string;
  needs_scope?: string;
}

export interface Attribution {
  provider: string;
  provider_url: string;
  page?: string;
  citation: string;
  reuse?: string;
}

export interface Facts {
  parcel: {
    refcat: string;
    lat: number;
    lon: number;
    url: string;
    page?: string;
    municipality_ine?: string;
    found_by?: { method: string; address?: string; matched?: Record<string, unknown> };
  };
  unit?: Record<string, unknown>;
  fields: Record<string, Fact>;
  counts: { ok: number; absent: number; failed: number; forbidden: number };
  partial_failures: Array<Record<string, unknown>>;
  attribution: Attribution;
  next_cursor?: string;
}

export interface PlaceHit {
  id: string;
  kind: string;
  name: string;
  breadcrumb: Array<{ id: string; kind: string; name: string }>;
  lat: number | null;
  lon: number | null;
  bbox: number[] | null;
  score: number;
  match: string;
  refcat?: string | null;
  number?: string | null;
  unit?: string | null;
  [key: string]: unknown;
}

export interface Places {
  q: string;
  normalized: string;
  count: number;
  hits: PlaceHit[];
}

export interface SearchResult<T = Record<string, unknown> & { ref: string }> {
  entity: string;
  count: number;
  count_exact: boolean;
  took_ms: number;
  items: T[];
  facets: Record<string, Array<{ value: string | null; n: number }>>;
  summary?: Record<string, number>;
  next_cursor?: string;
}

export interface PlaceFactsRow {
  id: string;
  label: string;
  value: unknown;
  unit?: string;
  period?: string;
  source?: string;
  comparison?: { name: string; value: unknown };
  spain?: unknown;
}

export interface PlaceFacts {
  title: string;
  subtitle?: string;
  url: string;
  language: string;
  retrieved: string;
  citation: string;
  sources: string[];
  note?: string;
  data: PlaceFactsRow[];
  kind: string;
  path: string;
  attribution: Attribution;
}

export interface Quota {
  tier?: string;
  limit?: number;
  remaining?: number;
}

export class UnacasaError extends Error {
  constructor(
    public status: number,
    public error: string,
    public detail: string,
    public retryAfter?: number,
    public needsScope?: string,
  ) {
    super(`${status} ${error}: ${detail}`);
    this.name = "UnacasaError";
  }
}

export interface UnacasaOptions {
  token?: string;
  clientId?: string;
  clientSecret?: string;
  scopes?: string[];
  baseUrl?: string;
  fetch?: typeof fetch;
}

type Params = Record<string, string | number | boolean | string[] | null | undefined>;

export interface FieldSelection {
  fields?: string | string[];
  groups?: string | string[];
  preset?: string;
}

export interface SearchOptions {
  place?: string;
  near?: [number, number];
  radiusM?: number;
  bbox?: [number, number, number, number];
  poly?: string;
  q?: string;
  sort?: string;
  fields?: string | string[];
  facets?: string | string[];
  summary?: boolean;
  limit?: number;
  cursor?: string;
}

export class Unacasa {
  quota: Quota = {};
  private token?: string;
  private tokenExpires = 0;
  private readonly opts: UnacasaOptions;
  private readonly fetchFn: typeof fetch;

  constructor(opts: UnacasaOptions = {}) {
    this.opts = opts;
    this.token = opts.token;
    this.fetchFn = opts.fetch ?? fetch;
  }

  /** The access token: the one given, or a fresh client-credentials token, renewed 60 s before it expires. */
  async accessToken(): Promise<string | undefined> {
    const { clientId, clientSecret, scopes } = this.opts;
    if (clientId && clientSecret && (!this.token || Date.now() >= this.tokenExpires)) {
      const body = new URLSearchParams({
        grant_type: "client_credentials",
        client_id: clientId,
        client_secret: clientSecret,
        scope: (scopes ?? ["unacasa.read"]).join(" "),
      });
      const r = await this.fetchFn(TOKEN_URL, { method: "POST", body, headers: { "Content-Type": "application/x-www-form-urlencoded" } });
      if (!r.ok) throw new UnacasaError(r.status, "token_error", await r.text());
      const t = (await r.json()) as { access_token: string; expires_in?: number };
      this.token = t.access_token;
      this.tokenExpires = Date.now() + ((t.expires_in ?? 300) - 60) * 1000;
    }
    return this.token;
  }

  /** One GET against the API; throws UnacasaError on an error answer; updates quota from the X-Quota-* headers. */
  async get<T>(path: string, params: Params = {}): Promise<T> {
    const url = new URL((this.opts.baseUrl ?? BASE_URL) + path);
    for (const [k, v] of Object.entries(params)) {
      if (v === undefined || v === null || v === "") continue;
      url.searchParams.set(k, Array.isArray(v) ? v.join(",") : String(v));
    }
    const headers: Record<string, string> = { Accept: "application/json" };
    const tok = await this.accessToken();
    if (tok) headers.Authorization = `Bearer ${tok}`;
    const r = await this.fetchFn(url, { headers });
    const tier = r.headers.get("X-Quota-Tier");
    if (tier) {
      this.quota = {
        tier,
        limit: Number(r.headers.get("X-Quota-Limit") ?? NaN) || undefined,
        remaining: r.headers.get("X-Quota-Remaining") === null ? undefined : Number(r.headers.get("X-Quota-Remaining")),
      };
    }
    if (!r.ok) {
      let body: { error?: string; detail?: string; needs_scope?: string } = {};
      try { body = (await r.json()) as typeof body; } catch { /* no JSON body */ }
      const ra = r.headers.get("Retry-After");
      throw new UnacasaError(r.status, body.error ?? "http_error", body.detail ?? r.statusText, ra ? Number(ra) : undefined, body.needs_scope);
    }
    return (await r.json()) as T;
  }

  /** The facts of a parcel (cadastral reference of 14 characters). */
  facts(refcat: string, sel: FieldSelection = {}): Promise<Facts> {
    return this.get<Facts>(`/facts/${encodeURIComponent(refcat)}`, { fields: sel.fields, groups: sel.groups, preset: sel.preset });
  }

  /** The facts of the parcel at an address (with municipality or postal code) or at a WGS84 point. */
  factsAt(where: { address?: string; municipality?: string; postal?: string; lat?: number; lon?: number } & FieldSelection): Promise<Facts> {
    const { address, municipality, postal, lat, lon, fields, groups, preset } = where;
    return this.get<Facts>("/facts", { address, municipality, postal, lat, lon, fields, groups, preset });
  }

  /** The facts of a cadastral unit (reference of 20 characters); parcel: true adds the facts of its parcel. */
  unitFacts(unitRef: string, sel: FieldSelection & { parcel?: boolean } = {}): Promise<Facts> {
    return this.get<Facts>(`/facts/unit/${encodeURIComponent(unitRef)}`, { fields: sel.fields, groups: sel.groups, preset: sel.preset, parcel: sel.parcel });
  }

  /** The catalogue of the facts (free of quota). */
  fields(group?: string, entity?: string): Promise<Record<string, unknown>> {
    return this.get("/fields", { group, entity });
  }

  /** The named field selections (free of quota). */
  presets(): Promise<{ presets: Array<{ code: string; name: string; description: string; count: number }> }> {
    return this.get("/presets");
  }

  /** Places, streets and addresses by name. */
  places(q: string, kinds?: string | string[], limit?: number): Promise<Places> {
    return this.get<Places>("/places", { q, kinds, limit });
  }

  /** The figures of an area or a street, by page path or place_id. */
  placeFacts(ref: { path?: string; placeId?: string; lang?: string }): Promise<PlaceFacts> {
    return this.get<PlaceFacts>("/place-facts", { path: ref.path, place_id: ref.placeId, lang: ref.lang });
  }

  /** The filter fields of a search entity. */
  searchFields(entity = "unit", lang?: string): Promise<{ entity: string; fields: Array<Record<string, unknown>> }> {
    return this.get("/search/fields", { entity, lang });
  }

  /** Search units, parcels, buildings or agency adverts. filters = { property_kind: "FLAT", "built_m2.min": 80 }. */
  search<T extends { ref: string } = Record<string, unknown> & { ref: string }>(
    entity: "unit" | "parcel" | "building" | "listing" = "unit",
    filters: Params = {},
    o: SearchOptions = {},
  ): Promise<SearchResult<T>> {
    const params: Params = {
      entity, place: o.place, radius: o.radiusM, poly: o.poly, q: o.q, sort: o.sort, fields: o.fields, facets: o.facets,
      summary: o.summary, limit: o.limit, cursor: o.cursor, ...filters,
    };
    if (o.near) params.near = `${o.near[0]},${o.near[1]}`;
    if (o.bbox) params.bbox = o.bbox.join(",");
    return this.get<SearchResult<T>>("/search", params);
  }

  /** Every item of a search, page by page (each page is one counted call). */
  async *searchAll<T extends { ref: string } = Record<string, unknown> & { ref: string }>(
    entity: "unit" | "parcel" | "building" | "listing",
    filters: Params = {},
    o: SearchOptions = {},
    maxItems?: number,
  ): AsyncGenerator<T> {
    let cursor: string | undefined;
    let n = 0;
    for (;;) {
      const page = await this.search<T>(entity, filters, { ...o, cursor });
      for (const item of page.items) {
        yield item;
        if (maxItems !== undefined && ++n >= maxItems) return;
      }
      cursor = page.next_cursor;
      if (!cursor) return;
    }
  }

  /** { field key: value } of the fields with status ok. */
  static values(facts: Facts): Record<string, unknown> {
    return Object.fromEntries(Object.entries(facts.fields).filter(([, f]) => f.status === "ok").map(([k, f]) => [k, f.value]));
  }

  /** The citation line of an answer. */
  static citation(answer: { attribution?: Attribution; citation?: string }): string | undefined {
    return answer.attribution?.citation ?? answer.citation;
  }
}
