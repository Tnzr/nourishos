/**
 * Typed API boundary (Effect-style): every call returns a Result instead of
 * throwing, so failures are values the UI must handle, never surprises.
 */
import type {
  CampaignAnalytics,
  CampaignLinks,
  CommunityIntakeInput,
  CommunityIntakeSubmitResponse,
  CommunityIntakeSummary,
  EvidencePack,
  GeographyListItem,
  Health,
  LeadsResponse,
  LeadStatusSnapshot,
  OutreachPacket,
  OutreachReviewQueue,
  OutreachReviewState,
  PartyConnectionSnapshot,
  PlanResponse,
  RoadmapActivityPostResponse,
  RoadmapActivityResponse,
  SmartRoadmap,
  Summary,
  TractCollection,
} from "./types";

export type ApiError =
  | { tag: "network"; detail: string }
  | { tag: "http"; status: number; detail: string }
  | { tag: "decode"; detail: string };

export type Result<T> = { ok: true; value: T } | { ok: false; error: ApiError };

export const ok = <T>(value: T): Result<T> => ({ ok: true, value });
export const err = <T>(error: ApiError): Result<T> => ({ ok: false, error });

const BASE = import.meta.env.VITE_API_BASE ?? "";

export function apiUrl(path: string): string {
  return path.startsWith("http://") || path.startsWith("https://") ? path : `${BASE}${path}`;
}

async function request<T>(path: string, decode: (raw: unknown) => T, init?: RequestInit): Promise<Result<T>> {
  try {
    const res = await fetch(`${BASE}${path}`, init);
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    try {
      return ok(decode(raw));
    } catch (e) {
      return err({ tag: "decode", detail: String(e) });
    }
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}

const isRecord = (v: unknown): v is Record<string, unknown> =>
  typeof v === "object" && v !== null;

function apiErrorDetail(body: unknown, fallback: string): string {
  if (!isRecord(body) || body.detail === undefined) return fallback;
  const detail = body.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const parts = detail.map((item) => {
      if (!isRecord(item) || typeof item.msg !== "string") return "Invalid request";
      const loc = Array.isArray(item.loc) ? item.loc.filter((part) => typeof part === "string" || typeof part === "number").join(".") : "";
      return loc ? `${loc}: ${item.msg}` : item.msg;
    });
    return parts.join("; ") || fallback;
  }
  return fallback;
}

export const api = {
  health: () =>
    request<Health>("/api/health", (raw) => {
      if (!isRecord(raw) || typeof raw.tracts !== "number") throw new Error("bad health payload");
      return raw as unknown as Health;
    }),

  summary: () =>
    request<Summary>("/api/summary", (raw) => {
      if (!isRecord(raw) || typeof raw.tract_count !== "number") throw new Error("bad summary");
      return raw as unknown as Summary;
    }),

  tracts: () =>
    request<TractCollection>("/api/geojson", (raw) => {
      if (!isRecord(raw) || raw.type !== "FeatureCollection" || !Array.isArray(raw.features)) {
        throw new Error("bad geojson");
      }
      return raw as unknown as TractCollection;
    }),

  geographies: () =>
    request<GeographyListItem[]>("/api/geographies", (raw) => {
      if (!Array.isArray(raw)) throw new Error("bad geographies");
      return raw as GeographyListItem[];
    }),

  leads: (limit = 12) =>
    request<LeadsResponse>(`/api/leads?limit=${limit}`, (raw) => {
      if (!isRecord(raw) || !Array.isArray(raw.leads)) throw new Error("bad leads");
      return raw as unknown as LeadsResponse;
    }),

  leadStatuses: (operatorToken = "") =>
    request<LeadStatusSnapshot>("/api/leads/status", (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.lead_status.v1" || !isRecord(raw.statuses)) {
        throw new Error("bad lead status payload");
      }
      return raw as unknown as LeadStatusSnapshot;
    }, {
      headers: operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {},
    }),

  evidencePack: (geoid: string) =>
    request<EvidencePack>(`/api/geography/${encodeURIComponent(geoid)}`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.evidence.v1") {
        throw new Error("bad evidence pack");
      }
      return raw as unknown as EvidencePack;
    }),

  outreachPacket: (geoid: string) =>
    request<OutreachPacket>(`/api/outreach/${encodeURIComponent(geoid)}`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.outreach.v1") {
        throw new Error("bad outreach packet");
      }
      return raw as unknown as OutreachPacket;
    }),

  outreachReview: (geoid: string, operatorToken = "") =>
    request<OutreachReviewState>(`/api/outreach/${encodeURIComponent(geoid)}/review`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.outreach_review.v1" || !Array.isArray(raw.artifact_states)) {
        throw new Error("bad outreach review payload");
      }
      return raw as unknown as OutreachReviewState;
    }, {
      headers: operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {},
    }),

  outreachReviewQueue: (limit = 25, operatorToken = "") =>
    request<OutreachReviewQueue>(`/api/review-queue?limit=${encodeURIComponent(String(limit))}`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.outreach_review_queue.v1" || !Array.isArray(raw.items)) {
        throw new Error("bad outreach review queue payload");
      }
      return raw as unknown as OutreachReviewQueue;
    }, {
      headers: operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {},
    }),

  partyConnections: (geoid: string, operatorToken = "") =>
    request<PartyConnectionSnapshot>(`/api/leads/${encodeURIComponent(geoid)}/party-connections`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.party_connections.v1" || !isRecord(raw.connections)) {
        throw new Error("bad party connections payload");
      }
      return raw as unknown as PartyConnectionSnapshot;
    }, {
      headers: operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {},
    }),

  campaignLinks: (geoid: string) =>
    request<CampaignLinks>(`/api/campaigns/${encodeURIComponent(geoid)}`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.campaign_links.v1") {
        throw new Error("bad campaign links");
      }
      return raw as unknown as CampaignLinks;
    }),

  campaignAnalytics: (geoid: string) =>
    request<CampaignAnalytics>(`/api/campaigns/${encodeURIComponent(geoid)}/analytics`, (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.campaign_analytics.v1") {
        throw new Error("bad campaign analytics");
      }
      return raw as unknown as CampaignAnalytics;
    }),

  intakeSummary: (geoid: string) =>
    request<CommunityIntakeSummary>(`/api/intake/summary?geoid=${encodeURIComponent(geoid)}`, (raw) => {
      if (!isRecord(raw) || typeof raw.total !== "number") throw new Error("bad intake summary");
      return raw as unknown as CommunityIntakeSummary;
    }),

  roadmap: () =>
    request<SmartRoadmap>("/api/roadmap", (raw) => {
      if (!isRecord(raw) || raw.schema_version !== "nourishos.smart_roadmap.v1" || !Array.isArray(raw.nodes)) {
        throw new Error("bad smart roadmap payload");
      }
      return raw as unknown as SmartRoadmap;
    }),

  roadmapActivity: (limit = 100) =>
    request<RoadmapActivityResponse>(`/api/roadmap/activity?limit=${limit}`, (raw) => {
      if (!isRecord(raw) || !Array.isArray(raw.events)) throw new Error("bad roadmap activity payload");
      return raw as unknown as RoadmapActivityResponse;
    }),
};

export interface RoadmapActivityInput {
  type: string;
  node?: string;
  actor: string;
  text: string;
  details?: Record<string, unknown>;
}

export async function postRoadmapActivity(input: RoadmapActivityInput, operatorToken = ""): Promise<Result<RoadmapActivityPostResponse>> {
  try {
    const res = await fetch(`${BASE}/api/roadmap/activity`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {}),
      },
      body: JSON.stringify({ node: "", details: {}, ...input }),
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || !isRecord(raw.event)) {
      return err({ tag: "decode", detail: "bad roadmap activity response" });
    }
    return ok(raw as unknown as RoadmapActivityPostResponse);
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}

export async function submitCommunityIntake(input: CommunityIntakeInput): Promise<Result<CommunityIntakeSubmitResponse>> {
  try {
    const res = await fetch(`${BASE}/api/intake`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(input),
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || !isRecord(raw.submission) || typeof raw.submission.id !== "string") {
      return err({ tag: "decode", detail: "bad intake response" });
    }
    return ok(raw as unknown as CommunityIntakeSubmitResponse);
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}

/** POST variant; the helper above is GET-only so plan keeps its own call. */
export type { PlanResponse };
export async function postPlan(
  geographyId: string,
  audience: string,
  language: string,
): Promise<Result<PlanResponse>> {
  try {
    const res = await fetch(`${BASE}/api/plan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ geography_id: geographyId, audience, language }),
    });
    if (!res.ok) {
      return err({ tag: "http", status: res.status, detail: res.statusText });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || typeof raw.plan_markdown !== "string") {
      return err({ tag: "decode", detail: "bad plan payload" });
    }
    return ok(raw as unknown as PlanResponse);
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}
export interface OutreachReviewInput {
  artifact_type: string;
  action: "approved" | "needs_changes" | "rejected";
  actor: string;
  notes?: string;
}

export async function postOutreachReview(
  geoid: string,
  input: OutreachReviewInput,
  operatorToken = "",
): Promise<Result<{ ok: boolean; review: OutreachReviewState }>> {
  try {
    const res = await fetch(`${BASE}/api/outreach/${encodeURIComponent(geoid)}/review`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {}),
      },
      body: JSON.stringify(input),
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || !isRecord(raw.review)) {
      return err({ tag: "decode", detail: "bad outreach review response" });
    }
    return ok(raw as { ok: boolean; review: OutreachReviewState });
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}
export interface LeadStatusInput {
  status: "new" | "researching" | "qualified" | "contacted" | "partner_engaged" | "rejected";
  actor: string;
  notes?: string;
}

export async function postLeadStatus(
  geoid: string,
  input: LeadStatusInput,
  operatorToken = "",
): Promise<Result<{ ok: boolean; lead_statuses: LeadStatusSnapshot }>> {
  try {
    const res = await fetch(`${BASE}/api/leads/${encodeURIComponent(geoid)}/status`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {}),
      },
      body: JSON.stringify(input),
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || !isRecord(raw.lead_statuses)) {
      return err({ tag: "decode", detail: "bad lead status response" });
    }
    return ok(raw as { ok: boolean; lead_statuses: LeadStatusSnapshot });
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}
export interface PartyConnectionInput {
  action: "update_rationale" | "approve_for_contact" | "defer" | "reject" | "record_introduction";
  actor: string;
  notes?: string;
  operator_rationale?: string;
}

export async function postPartyConnection(
  geoid: string,
  partyId: string,
  input: PartyConnectionInput,
  operatorToken = "",
): Promise<Result<{ ok: boolean; party_connections: PartyConnectionSnapshot }>> {
  try {
    const res = await fetch(
      `${BASE}/api/leads/${encodeURIComponent(geoid)}/party-connections/${encodeURIComponent(partyId)}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(operatorToken ? { Authorization: `Bearer ${operatorToken}` } : {}),
        },
        body: JSON.stringify(input),
      },
    );
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = apiErrorDetail(await res.json(), detail);
      } catch {
        /* non-JSON error body */
      }
      return err({ tag: "http", status: res.status, detail });
    }
    const raw: unknown = await res.json();
    if (!isRecord(raw) || !isRecord(raw.party_connections)) {
      return err({ tag: "decode", detail: "bad party connection response" });
    }
    return ok(raw as { ok: boolean; party_connections: PartyConnectionSnapshot });
  } catch (e) {
    return err({ tag: "network", detail: e instanceof Error ? e.message : String(e) });
  }
}
