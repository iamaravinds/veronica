const API_BASE = '/api';

export type ToolCategory = Record<string, string[]>;
export type ToolDef = { type: string; function: { name: string; description: string; parameters?: object } };

export async function getHealth(): Promise<{ status: string }> {
  const r = await fetch(`${API_BASE}/health`);
  if (!r.ok) throw new Error('API not reachable');
  return r.json();
}

export async function getContext(sessionId: string | null): Promise<{
  current_date: string;
  current_year: number;
  custom_context: string | null;
}> {
  const url = sessionId ? `${API_BASE}/context?session_id=${encodeURIComponent(sessionId)}` : `${API_BASE}/context`;
  const r = await fetch(url);
  if (!r.ok) throw new Error('Failed to get context');
  return r.json();
}

export async function setContext(sessionId: string, customContext: string): Promise<void> {
  const r = await fetch(`${API_BASE}/context`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, custom_context: customContext }),
  });
  if (!r.ok) throw new Error('Failed to set context');
}

export async function getTools(): Promise<{ tools: ToolDef[]; categories: ToolCategory }> {
  const r = await fetch(`${API_BASE}/tools`);
  if (!r.ok) throw new Error('Failed to get tools');
  return r.json();
}

export async function executeTool(name: string, args: Record<string, unknown>): Promise<unknown> {
  const r = await fetch(`${API_BASE}/tools/execute`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, arguments: args }),
  });
  if (!r.ok) throw new Error('Tool execution failed');
  return r.json();
}

export type ChatResponse = {
  response: string;
  session_id: string;
  tool_calls?: string[];
  tool_results?: { tool: string; result: unknown }[];
};

export async function getModel(): Promise<{ model: string }> {
  const r = await fetch(`${API_BASE}/model`);
  if (!r.ok) throw new Error('Failed to get model');
  return r.json();
}

export async function summarizeChat(message: string, response?: string): Promise<{ title: string; topic: string }> {
  const res = await fetch(`${API_BASE}/chat/summarize`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, response: response || '' }),
  });
  if (!res.ok) return { title: message.slice(0, 40) || 'New Chat', topic: '' };
  return res.json();
}

export type ChatSession = {
  id: string
  name: string
  topic: string
  model: string
  updatedAt: string
}

export type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  content: string
  toolCalls?: string[]
  toolResults?: { tool: string; result: unknown }[]
}

/** Returns chats in backend order (by updated_at DESC). Do not sort on frontend. */
export async function getChats(): Promise<ChatSession[]> {
  const r = await fetch(`${API_BASE}/chats`)
  if (!r.ok) throw new Error('Failed to get chats')
  const data = await r.json()
  return data.chats || []
}

export async function deleteChat(chatId: string): Promise<void> {
  const r = await fetch(`${API_BASE}/chats/${encodeURIComponent(chatId)}`, { method: 'DELETE' })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    const msg = Array.isArray(err.detail) ? err.detail[0] : err.detail
    throw new Error((msg as string) || 'Failed to delete chat')
  }
}

/** Update chat name/topic only. Does not change sort order (no updated_at bump). */
export async function updateChatMeta(chatId: string, updates: { name?: string; topic?: string }): Promise<void> {
  const r = await fetch(`${API_BASE}/chats/${encodeURIComponent(chatId)}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(updates),
  })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    const msg = Array.isArray(err.detail) ? err.detail[0] : err.detail
    throw new Error((msg as string) || 'Failed to update chat')
  }
}

export async function upsertChat(session: ChatSession): Promise<void> {
  const r = await fetch(`${API_BASE}/chats`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      id: session.id,
      name: session.name,
      topic: session.topic,
      model: session.model,
    }),
  })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    const msg = Array.isArray(err.detail) ? err.detail[0] : err.detail
    throw new Error((msg as string) || 'Failed to save chat')
  }
}

export async function getChatMessages(chatId: string): Promise<ChatMessage[]> {
  const r = await fetch(`${API_BASE}/chats/${encodeURIComponent(chatId)}/messages`)
  if (!r.ok) throw new Error('Failed to get messages')
  const data = await r.json()
  return data.messages || []
}

export async function saveChatMessages(chatId: string, messages: ChatMessage[]): Promise<void> {
  const r = await fetch(`${API_BASE}/chats/${encodeURIComponent(chatId)}/messages`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      messages: messages.map((m) => ({
        id: m.id,
        role: m.role,
        content: m.content,
        toolCalls: m.toolCalls,
        toolResults: m.toolResults,
      })),
    }),
  })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    const msg = Array.isArray(err.detail) ? err.detail[0] : err.detail
    throw new Error((msg as string) || 'Failed to save messages')
  }
}

export async function chat(
  message: string,
  sessionId: string | null,
  customContext?: string,
  history?: { role: string; content: string }[]
): Promise<ChatResponse> {
  const r = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      message,
      session_id: sessionId || undefined,
      custom_context: customContext || undefined,
      history: history?.map((h) => ({ role: h.role, content: h.content })) || undefined,
    }),
  });
  if (!r.ok) {
    const err = await r.json().catch(() => ({}));
    throw new Error(err.detail || 'Chat request failed');
  }
  return r.json();
}
