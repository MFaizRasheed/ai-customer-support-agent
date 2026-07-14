export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface ChatResponse {
  response: string;
  session_id: string;
  message_id: string;
  timestamp: string;
  sources: string[];
  escalated: boolean;
  processing_time_ms: number;
}

export interface Ticket {
  id: number;
  session_id: string;
  issue: string;
  status: 'OPEN' | 'IN_PROGRESS' | 'RESOLVED' | 'CLOSED';
  created_at: string;
}

export interface HealthStatus {
  status: 'ok' | 'not_ready';
  service: string;
}

export interface ReadyStatus {
  status: 'ready' | 'not_ready';
  checks: {
    database: boolean;
    rag_index: boolean;
  };
}

const API_BASE = '';

export async function sendMessage(sessionId: string, message: string): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ session_id: sessionId, message }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to send message');
  }

  return response.json();
}

export async function getChatHistory(sessionId: string, limit = 50, offset = 0) {
  const response = await fetch(`${API_BASE}/chat/${sessionId}?limit=${limit}&offset=${offset}`);
  if (!response.ok) throw new Error('Failed to get history');
  return response.json();
}

export async function deleteChatSession(sessionId: string) {
  const response = await fetch(`${API_BASE}/chat/${sessionId}`, { method: 'DELETE' });
  if (!response.ok) throw new Error('Failed to delete session');
  return response.json();
}

export async function getHealth(): Promise<HealthStatus> {
  const response = await fetch(`${API_BASE}/health`);
  return response.json();
}

export async function getReady(): Promise<ReadyStatus> {
  const response = await fetch(`${API_BASE}/ready`);
  return response.json();
}

export async function getTickets(): Promise<Ticket[]> {
  const response = await fetch(`${API_BASE}/tickets`);
  if (!response.ok) throw new Error('Failed to get tickets');
  return response.json();
}

export async function updateTicketStatus(ticketId: number, status: string): Promise<Ticket> {
  const response = await fetch(`${API_BASE}/tickets/${ticketId}?status=${status}`, {
    method: 'PATCH',
  });
  if (!response.ok) throw new Error('Failed to update ticket');
  return response.json();
}

export async function getStats() {
  const response = await fetch(`${API_BASE}/stats`);
  if (!response.ok) throw new Error('Failed to get stats');
  return response.json();
}