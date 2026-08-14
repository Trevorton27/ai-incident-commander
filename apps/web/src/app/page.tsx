"use client";

import { useState } from "react";
import type { Incident, IncidentAssessment, ConversationMessage } from "@/types/incident";
import { createIncident, sendMessage, streamIncidentAnalysis } from "@/lib/api";
import IncidentForm from "@/components/IncidentForm";
import IncidentHeader from "@/components/IncidentHeader";
import Timeline from "@/components/Timeline";
import Assessment from "@/components/Assessment";
import Conversation from "@/components/Conversation";

export default function Home() {
  const [incident, setIncident] = useState<Incident | null>(null);
  const [assessment, setAssessment] = useState<IncidentAssessment | null>(null);
  const [timelineEvents, setTimelineEvents] = useState<string[]>([]);
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [useStreaming, setUseStreaming] = useState(true);

  const handleSubmit = async (data: Parameters<typeof createIncident>[0]) => {
    setIsAnalyzing(true);
    setError(null);
    setTimelineEvents([]);
    setAssessment(null);
    setMessages([]);

    try {
      if (useStreaming) {
        await streamIncidentAnalysis(data, {
          onStatus: (status) => {
            setTimelineEvents((prev) => [...prev, status]);
          },
          onDelta: () => {
            // Deltas are streamed text fragments — the final
            // validated assessment arrives in onAssessment
          },
          onAssessment: (assessmentJson) => {
            const parsed = JSON.parse(assessmentJson) as IncidentAssessment;
            setAssessment(parsed);
          },
          onIncident: async (id) => {
            // Fetch the full incident record after streaming completes
            const { getIncident } = await import("@/lib/api");
            const full = await getIncident(id);
            setIncident(full);
          },
          onError: (err) => {
            setError(err);
          },
        });
      } else {
        const result = await createIncident(data);
        setIncident(result);
        setAssessment(result.assessment);
        setTimelineEvents([
          "Incident received",
          "Analyzing symptoms...",
          "Assessment complete",
        ]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "An unexpected error occurred");
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleSendMessage = async (message: string) => {
    if (!incident) return;

    setIsSending(true);
    setMessages((prev) => [...prev, { role: "user", content: message }]);

    try {
      const response = await sendMessage(incident.id, message);
      setMessages((prev) => [...prev, { role: "assistant", content: response.content }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to send message");
    } finally {
      setIsSending(false);
    }
  };

  const handleReset = () => {
    setIncident(null);
    setAssessment(null);
    setTimelineEvents([]);
    setMessages([]);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-3 h-3 bg-red-500 rounded-full" />
            <h1 className="text-lg font-bold text-gray-100">Incident Commander</h1>
          </div>
          <div className="flex items-center gap-4">
            <label className="flex items-center gap-2 text-xs text-gray-400">
              <input
                type="checkbox"
                checked={useStreaming}
                onChange={(e) => setUseStreaming(e.target.checked)}
                className="rounded border-gray-600 bg-gray-800"
              />
              Stream responses
            </label>
            {incident && (
              <button
                onClick={handleReset}
                className="text-xs text-gray-400 hover:text-gray-200 underline"
              >
                New incident
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-4 py-6">
        {error && (
          <div className="mb-4 p-3 bg-red-900/50 border border-red-700 rounded text-sm text-red-200">
            {error}
            <button
              onClick={() => setError(null)}
              className="ml-2 text-red-400 hover:text-red-300 underline"
            >
              dismiss
            </button>
          </div>
        )}

        {!incident && !isAnalyzing ? (
          <div className="max-w-2xl mx-auto">
            <IncidentForm onSubmit={handleSubmit} isLoading={isAnalyzing} />
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* Left column: Header + Timeline + Conversation */}
            <div className="lg:col-span-1 space-y-4">
              {incident && <IncidentHeader incident={incident} />}

              <Timeline events={timelineEvents} />

              {incident && (
                <Conversation
                  messages={messages}
                  onSend={handleSendMessage}
                  isLoading={isSending}
                />
              )}
            </div>

            {/* Right column: Assessment */}
            <div className="lg:col-span-2">
              {isAnalyzing && !assessment && (
                <div className="bg-gray-800 border border-gray-700 rounded-lg p-8 text-center">
                  <div className="animate-pulse text-gray-400">
                    Analyzing incident...
                  </div>
                </div>
              )}
              {assessment && <Assessment assessment={assessment} />}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
