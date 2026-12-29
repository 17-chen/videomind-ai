import type { AiSettings, AiSettingsWrite, ChatResponse, Video, VideoListResponse, VideoTask } from "@/lib/types";
import { getSupabaseBrowserClient } from "@/lib/supabase/client";

const BROWSER_API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";
const SERVER_API_BASE_URL = process.env.INTERNAL_API_BASE_URL ?? BROWSER_API_BASE_URL;

function getApiBaseUrl() {
  return typeof window === "undefined" ? SERVER_API_BASE_URL : BROWSER_API_BASE_URL;
}

async function request<T>(path: string, init?: RequestInit, accessToken?: string): Promise<T> {
  const confirmKey = typeof window !== "undefined" && BROWSER_API_BASE_URL === "/api/v1" &&
    init?.method === "POST" && (path === "/chat" || /\/(run|analyze)$/.test(path));
  if (confirmKey && !window.confirm(document.documentElement.lang.startsWith("en")
    ? "Use your personal API key? Your model provider may charge you for this request."
    : "本次操作会使用你自己的 API Key，模型服务商可能按用量向你收费。确认继续吗？")) {
    throw new Error(document.documentElement.lang.startsWith("en") ? "Cancelled" : "已取消，未发送模型请求。");
  }
  let token = accessToken;
  if (!token && typeof window !== "undefined") {
    const supabase = getSupabaseBrowserClient();
    token = (await supabase?.auth.getSession())?.data.session?.access_token;
  }
  const response = await fetch(`${getApiBaseUrl()}${path}`, {
    ...init,
    headers: {
      ...(init?.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
      ...(confirmKey ? { "X-Confirm-Personal-Key": "yes" } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init?.headers
    },
    cache: "no-store"
  });

  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: "请求失败" }));
    throw new Error(formatApiError(payload));
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

function formatApiError(payload: unknown): string {
  if (!payload || typeof payload !== "object" || !("detail" in payload)) return "请求失败，请稍后重试。";

  const detail = payload.detail;
  if (typeof detail === "string") return detail;
  if (!Array.isArray(detail)) return "请求失败，请检查输入内容。";

  const messages = detail
    .map((item) => {
      if (!item || typeof item !== "object") return null;
      const issue = item as { loc?: unknown[]; msg?: string };
      const field = issue.loc?.at(-1);
      if (field === "url") return "视频链接格式不正确，请粘贴完整的视频地址。";
      return issue.msg ?? null;
    })
    .filter((message): message is string => Boolean(message));

  return [...new Set(messages)].join("；") || "请求参数不正确，请检查后重试。";
}

export async function listVideos(params?: { search?: string; category?: string; limit?: number; offset?: number }, accessToken?: string) {
  const query = new URLSearchParams();
  if (params?.search) query.set("search", params.search);
  if (params?.category) query.set("category", params.category);
  if (params?.limit) query.set("limit", String(params.limit));
  if (params?.offset !== undefined) query.set("offset", String(params.offset));
  const suffix = query.toString() ? `?${query.toString()}` : "";
  return request<VideoListResponse>(`/videos${suffix}`, undefined, accessToken);
}

export async function listVideoCategories(accessToken?: string) {
  return request<string[]>("/videos/categories", undefined, accessToken);
}

export async function getVideo(id: string, accessToken?: string) {
  return request<Video>(`/videos/${id}`, undefined, accessToken);
}

export async function getVideoTask(id: string) {
  return request<VideoTask | null>(`/videos/${id}/task`);
}

export async function cancelVideoTask(id: string) {
  return request<VideoTask>(`/videos/${id}/task/cancel`, { method: "POST" });
}

export async function updateVideo(id: string, payload: { title: string; description: string; tags: string[]; category: string }) {
  return request<Video>(`/videos/${id}`, { method: "PATCH", body: JSON.stringify(payload) });
}

export async function updateVideoNote(id: string, markdown_note: string) {
  return request<Video>(`/videos/${id}/note`, { method: "PUT", body: JSON.stringify({ markdown_note }) });
}

export async function syncVideoIndex(id: string) {
  return request<Video>(`/videos/${id}/sync-index`, { method: "POST" });
}

export async function createVideo(payload: { url: string; title?: string; description?: string; tags: string[] }) {
  return request<Video>("/videos", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export type UploadPolicy = { max_bytes: number; max_user_storage_bytes: number; extensions: string[] };

export async function getUploadPolicy() {
  return request<UploadPolicy>("/videos/upload-policy");
}

export async function uploadVideo(file: File, title?: string) {
  const form = new FormData();
  form.append("file", file);
  if (title?.trim()) form.append("title", title.trim());
  return request<Video>("/videos/upload", { method: "POST", body: form });
}

export async function deleteVideo(id: string) {
  return request<void>(`/videos/${id}`, { method: "DELETE" });
}

export async function runVideo(id: string) {
  return request<{ id: string; status: string; message: string }>(`/videos/${id}/run`, {
    method: "POST"
  });
}

export async function processVideo(id: string) {
  return request<{ id: string; status: string; message: string }>(`/videos/${id}/process`, {
    method: "POST"
  });
}

export async function analyzeVideo(id: string) {
  return request<{ id: string; status: string; message: string; task_id: string }>(`/videos/${id}/analyze`, {
    method: "POST"
  });
}

export async function embedVideo(id: string) {
  return request<{ id: string; status: string; message: string; task_id: string }>(`/videos/${id}/embed`, {
    method: "POST"
  });
}

export async function chatWithVideos(payload: { question: string; limit: number; language: "zh" | "en" }) {
  return request<ChatResponse>("/chat", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getAiSettings() {
  return request<AiSettings>("/settings/ai");
}

export async function saveAiSettings(payload: AiSettingsWrite) {
  return request<AiSettings>("/settings/ai", { method: "PUT", body: JSON.stringify(payload) });
}

export async function deleteAiSettings() {
  return request<void>("/settings/ai", { method: "DELETE" });
}

export { BROWSER_API_BASE_URL as API_BASE_URL };
