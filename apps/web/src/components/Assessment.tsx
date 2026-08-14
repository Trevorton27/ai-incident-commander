"use client";

import type { IncidentAssessment } from "@/types/incident";

interface AssessmentProps {
  assessment: IncidentAssessment;
}

export default function Assessment({ assessment }: AssessmentProps) {
  return (
    <div className="space-y-4">
      {/* Summary */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-2">
          Summary
        </h2>
        <p className="text-gray-100">{assessment.summary}</p>
        <div className="mt-2 text-xs text-gray-400">
          Overall confidence: {(assessment.confidence * 100).toFixed(0)}%
        </div>
      </div>

      {/* Observations */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-2">
          Observations
        </h2>
        <ul className="space-y-1">
          {assessment.observations.map((obs, i) => (
            <li key={i} className="text-sm text-gray-200 flex items-start gap-2">
              <span className="text-blue-400 mt-0.5">&#x2022;</span>
              {obs}
            </li>
          ))}
        </ul>
      </div>

      {/* Hypotheses */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
          Hypotheses
        </h2>
        <div className="space-y-4">
          {assessment.hypotheses.map((h, i) => (
            <div key={i} className="border border-gray-700 rounded p-3">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-100">
                  {h.description}
                </span>
                <span className="text-xs font-mono text-gray-400">
                  {(h.confidence * 100).toFixed(0)}% confidence
                </span>
              </div>

              {h.evidence_for.length > 0 && (
                <div className="mb-1">
                  <span className="text-xs text-green-400 font-medium">Evidence for:</span>
                  <ul className="mt-0.5">
                    {h.evidence_for.map((e, j) => (
                      <li key={j} className="text-xs text-gray-300 ml-3">
                        + {e}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {h.evidence_against.length > 0 && (
                <div>
                  <span className="text-xs text-red-400 font-medium">Evidence against:</span>
                  <ul className="mt-0.5">
                    {h.evidence_against.map((e, j) => (
                      <li key={j} className="text-xs text-gray-300 ml-3">
                        - {e}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Missing Information */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-2">
          Missing Information
        </h2>
        <ul className="space-y-1">
          {assessment.missing_information.map((item, i) => (
            <li key={i} className="text-sm text-yellow-300 flex items-start gap-2">
              <span className="mt-0.5">?</span>
              {item}
            </li>
          ))}
        </ul>
      </div>

      {/* Recommended Next Steps */}
      <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
        <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-2">
          Recommended Next Steps
        </h2>
        <ol className="space-y-1 list-decimal list-inside">
          {assessment.recommended_next_steps.map((step, i) => (
            <li key={i} className="text-sm text-gray-200">
              {step}
            </li>
          ))}
        </ol>
      </div>
    </div>
  );
}
