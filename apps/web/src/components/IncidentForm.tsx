"use client";

import { useState } from "react";
import type { IncidentCreate } from "@/types/incident";

interface IncidentFormProps {
  onSubmit: (data: IncidentCreate) => void;
  isLoading: boolean;
}

export default function IncidentForm({ onSubmit, isLoading }: IncidentFormProps) {
  const [title, setTitle] = useState("");
  const [affectedService, setAffectedService] = useState("");
  const [description, setDescription] = useState("");
  const [symptomsText, setSymptomsText] = useState("");
  const [environment, setEnvironment] = useState("production");
  const [severity, setSeverity] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const symptoms = symptomsText
      .split("\n")
      .map((s) => s.replace(/^[-*]\s*/, "").trim())
      .filter(Boolean);

    onSubmit({
      title,
      affected_service: affectedService,
      description,
      symptoms,
      environment,
      reported_severity: severity || null,
    });
  };

  const loadSample = () => {
    setTitle("Checkout latency spike");
    setAffectedService("payments-api");
    setDescription(
      "Checkout API latency increased approximately 400% within minutes of deploying payments-v2.31."
    );
    setSymptomsText(
      "- checkout requests timing out\n- error rate increased\n- customers unable to complete purchases"
    );
    setEnvironment("production");
    setSeverity("");
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-100">Open Incident</h2>
        <button
          type="button"
          onClick={loadSample}
          className="text-xs text-blue-400 hover:text-blue-300 underline"
        >
          Load sample incident
        </button>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">Title</label>
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          required
          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
          placeholder="Brief incident title"
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">
            Affected Service
          </label>
          <input
            type="text"
            value={affectedService}
            onChange={(e) => setAffectedService(e.target.value)}
            required
            className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
            placeholder="e.g., payments-api"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-300 mb-1">
            Environment
          </label>
          <select
            value={environment}
            onChange={(e) => setEnvironment(e.target.value)}
            className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="production">Production</option>
            <option value="staging">Staging</option>
            <option value="development">Development</option>
          </select>
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Description
        </label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          required
          rows={3}
          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
          placeholder="Describe the incident..."
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Observed Symptoms (one per line)
        </label>
        <textarea
          value={symptomsText}
          onChange={(e) => setSymptomsText(e.target.value)}
          required
          rows={3}
          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
          placeholder="- symptom 1&#10;- symptom 2"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-300 mb-1">
          Severity (optional, your estimate)
        </label>
        <select
          value={severity}
          onChange={(e) => setSeverity(e.target.value)}
          className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500"
        >
          <option value="">Not specified</option>
          <option value="SEV-1">SEV-1 — Critical</option>
          <option value="SEV-2">SEV-2 — Major</option>
          <option value="SEV-3">SEV-3 — Moderate</option>
          <option value="SEV-4">SEV-4 — Minor</option>
        </select>
      </div>

      <button
        type="submit"
        disabled={isLoading}
        className="w-full py-2 px-4 bg-red-600 hover:bg-red-700 disabled:bg-gray-700 disabled:text-gray-500 text-white font-medium rounded text-sm transition-colors"
      >
        {isLoading ? "Analyzing..." : "Open Incident"}
      </button>
    </form>
  );
}
