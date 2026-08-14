import type { Incident, IncidentCreate } from "@/types/incident";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function createIncident(data: IncidentCreate): Promise<Incident> {
  const response = await fetch(`${API_URL}/api/incidents`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

export async function getIncident(id: string): Promise<Incident> {
  const response = await fetch(`${API_URL}/api/incidents/${id}`);

  if (!response.ok) {
    throw new Error(`Failed to fetch incident: HTTP ${response.status}`);
  }

  return response.json();
}

export async function sendMessage(
  incidentId: string,
  message: string
): Promise<{ role: "assistant"; content: string }> {
  const response = await fetch(`${API_URL}/api/incidents/${incidentId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
}

export interface StreamCallbacks {
  onStatus: (status: string) => void;
  onDelta: (delta: string) => void;
  onAssessment: (assessment: string) => void;
  onIncident: (id: string) => void;
  onError: (error: string) => void;
}

/**
 * Stream an incident analysis using Server-Sent Events.
 *
 * The backend sends events as the Claude API streams its response:
 * - "status" events update the investigation timeline
 * - "delta" events contain text fragments from Claude's stream
 * - "assessment" contains the final validated JSON assessment
 * - "incident" contains the created incident ID
 */
export async function streamIncidentAnalysis(
  data: IncidentCreate,
  callbacks: StreamCallbacks
): Promise<void> {
  const response = await fetch(`${API_URL}/api/incidents/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  const reader = response.body?.getReader();
  if (!reader) throw new Error("No response body");

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    let currentEvent = "";
    for (const line of lines) {
      if (line.startsWith("event:")) {
        currentEvent = line.slice(6).trim();
      } else if (line.startsWith("data:")) {
        const data = line.slice(5).trim();
        switch (currentEvent) {
          case "status":
            callbacks.onStatus(data);
            break;
          case "delta":
            callbacks.onDelta(data);
            break;
          case "assessment":
            callbacks.onAssessment(data);
            break;
          case "incident": {
            const parsed = JSON.parse(data);
            callbacks.onIncident(parsed.id);
            break;
          }
          case "error":
            callbacks.onError(data);
            break;
        }
      }
    }
  }
}

export async function checkHealth(): Promise<{ status: string; model: string }> {
  const response = await fetch(`${API_URL}/health`);
  if (!response.ok) throw new Error("Backend unavailable");
  return response.json();
}
