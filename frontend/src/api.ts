import type { ChatResponse, Conversation, Message } from "./types";

const API_BASE = (import.meta.env.VITE_API_URL || "").trim();

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export function sendMessage(
  message: string,
  conversationId?: string
): Promise<ChatResponse> {
  return request("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message, conversation_id: conversationId || null }),
  });
}

export function listConversations(): Promise<Conversation[]> {
  return request("/api/conversations");
}

export function getConversation(id: string): Promise<{
  id: string;
  title: string;
  messages: Message[];
}> {
  return request(`/api/conversations/${id}`);
}

export function deleteConversation(id: string): Promise<void> {
  return request(`/api/conversations/${id}`, { method: "DELETE" });
}

export function checkHealth(): Promise<Record<string, unknown>> {
  return request("/health");
}
