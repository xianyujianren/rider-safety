/**
 * 后端接口封装。
 *
 * 演示约定：所有请求走 NEXT_PUBLIC_API_BASE（默认本机 8000），
 * 拿不到数据时由调用方回落到 `lib/demo.ts` 的静态快照，
 * 保证断网 / 隧道挂了也能继续讲"可解释性 + 干预闭环"。
 */

export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE?.replace(/\/$/, "") ?? "http://127.0.0.1:8000";

export type Level = "优秀" | "良好" | "注意" | "高风险" | "样本不足";

export interface DeductItem {
  type?: string;
  label: string;
  v: number;
}

export interface Dimension {
  score: number | null;
  max: number;
  deducts: DeductItem[];
  note?: string;
  raw_deduct?: number;
  capped_deduct?: number;
}

export interface ScoreDetail {
  total: number | null;
  level: Level;
  level_note: string;
  date?: string | null;
  dimensions: Record<"behavior" | "fatigue" | "trend" | "stability", Dimension>;
}

export interface ScorePayload {
  rider_id: string;
  score_date: string | null;
  total: number | null;
  level: Level;
  behavior?: number | null;
  fatigue?: number | null;
  trend?: number | null;
  stability?: number | null;
  detail: ScoreDetail;
  rider?: { rider_id: string; name: string; station_id: string };
  hint_count?: number;
  event_count?: number;
  /** 统计口径对应的日期（后端返回；与 score_date 一致，用于"今日"文案） */
  date?: string | null;
}

export interface RiderEvent {
  event_id: string;
  type: string;
  ts: string;
  lat?: number | null;
  lon?: number | null;
  speed_kmh?: number | null;
  confidence: string;
  deduction: number;
  status: string;
  review_note?: string;
  label?: string;
}

export interface Appeal {
  appeal_id: string;
  event_id: string;
  rider_id: string;
  rider_name?: string;
  reason: string;
  note?: string | null;
  status: "pending" | "approved" | "rejected";
  created_at: string;
  resolved_at?: string | null;
  resolver?: string | null;
  resolution_note?: string | null;
  label?: string;
  ts?: string;
}

export interface Intervention {
  id: number;
  rider_id: string;
  rider_name?: string;
  method: string;
  operator: string;
  note: string;
  created_at: string;
  effect?: { result: string; note: string };
}

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    cache: "no-store",
  });
  const text = await res.text();
  let body: unknown = null;
  try {
    body = text ? JSON.parse(text) : null;
  } catch {
    body = { detail: text };
  }
  if (!res.ok) {
    const detail = (body as { detail?: unknown })?.detail;
    throw new ApiError(
      typeof detail === "string" ? detail : `请求失败（HTTP ${res.status}）`,
      res.status,
    );
  }
  return body as T;
}

/* ------------------------------------------------------------------ 骑手端 */

export const login = (phone: string, code: string, station_id?: string) =>
  request<{ rider_id: string; name: string; station_id: string; token: string }>("/api/login", {
    method: "POST",
    body: JSON.stringify({ phone, code, station_id }),
  });

export const fetchScore = (riderId: string) =>
  request<ScorePayload>(`/api/score/${encodeURIComponent(riderId)}`);

export const fetchEvents = (riderId: string, date?: string) =>
  request<{ events: RiderEvent[] }>(
    `/api/events/${encodeURIComponent(riderId)}${date ? `?date=${date}` : ""}`,
  );

export const submitAppeal = (payload: {
  event_id: string;
  rider_id: string;
  reason: string;
  note?: string;
}) =>
  request<{ ok: boolean; appeal_id: string; message: string }>("/api/appeal", {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const fetchMyAppeals = (riderId: string) =>
  request<{ rider_id: string; appeals: Appeal[] }>(`/api/appeal/${encodeURIComponent(riderId)}`);

export const postHelmetCheck = (rider_id: string, date: string, checked = true) =>
  request<{ ok: boolean; stored: string; photo_uploaded: boolean }>("/api/helmet-check", {
    method: "POST",
    body: JSON.stringify({ rider_id, date, checked }),
  });

export const fetchHelmetStatus = (riderId: string) =>
  request<{ rider_id: string; checked_today: boolean; streak: number }>(
    `/api/helmet/${encodeURIComponent(riderId)}`,
  );

/* ------------------------------------------------------------------ 站长端 */

export interface StationOverview {
  station: string | null;
  total_riders: number;
  rated_riders: number;
  distribution: Record<Level, number>;
  levels: { level: Level; n: number; pct: number }[];
  high_risk: {
    rider_id: string;
    name: string;
    total: number | null;
    level: Level;
    main_risk: string | null;
    main_risk_count: number;
    suggestion: string;
  }[];
  trend: { date: string; n: number }[];
}

export const fetchOverview = (station?: string) =>
  request<StationOverview>(
    `/api/station/overview${station ? `?station=${encodeURIComponent(station)}` : ""}`,
  );

export interface StationRiderDetail {
  rider: { rider_id: string; name: string; station_id: string; phone?: string };
  score: ScorePayload;
  events: RiderEvent[];
  history: { score_date: string; total: number; level: Level }[];
  interventions: Intervention[];
  suggestions: string[];
}

export const fetchStationRider = (riderId: string) =>
  request<StationRiderDetail>(`/api/station/rider/${encodeURIComponent(riderId)}`);

export const fetchStationAppeals = (station?: string) =>
  request<{ appeals: Appeal[]; pending: number }>(
    `/api/station/appeals${station ? `?station=${encodeURIComponent(station)}` : ""}`,
  );

export const resolveAppeal = (
  appealId: string,
  action: "approve" | "reject",
  resolver = "站长",
  note = "",
) =>
  request<{ ok: boolean; status: string; message: string }>(
    `/api/appeal/${encodeURIComponent(appealId)}/resolve`,
    { method: "POST", body: JSON.stringify({ action, resolver, note }) },
  );

export const recordIntervention = (payload: {
  rider_id: string;
  method: string;
  operator?: string;
  note?: string;
}) =>
  request<{ ok: boolean; id: number }>("/api/intervention", {
    method: "POST",
    body: JSON.stringify({ operator: "站长", ...payload }),
  });

export const fetchInterventions = (station?: string) =>
  request<{ interventions: Intervention[]; effective: number; pending: number }>(
    `/api/station/interventions${station ? `?station=${encodeURIComponent(station)}` : ""}`,
  );
