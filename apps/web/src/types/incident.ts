export type Severity = "SEV-1" | "SEV-2" | "SEV-3" | "SEV-4";

export type IncidentStatus = "open" | "investigating" | "resolved";

export interface Hypothesis {
  description: string;
  evidence_for: string[];
  evidence_against: string[];
  confidence: number;
}

export interface IncidentAssessment {
  summary: string;
  severity: Severity;
  affected_service: string;
  observations: string[];
  hypotheses: Hypothesis[];
  missing_information: string[];
  recommended_next_steps: string[];
  confidence: number;
}

export interface IncidentCreate {
  title: string;
  affected_service: string;
  description: string;
  symptoms: string[];
  environment: string;
  reported_severity?: string | null;
}

export interface Incident {
  id: string;
  title: string;
  affected_service: string;
  description: string;
  symptoms: string[];
  environment: string;
  reported_severity: string | null;
  status: IncidentStatus;
  assessment: IncidentAssessment | null;
  created_at: string;
}

export interface ConversationMessage {
  role: "user" | "assistant";
  content: string;
}

export interface StreamEvent {
  event: string;
  data: string;
}
