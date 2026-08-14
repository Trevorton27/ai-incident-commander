"use client";

import type { Incident } from "@/types/incident";

const severityColors: Record<string, string> = {
  "SEV-1": "bg-red-600",
  "SEV-2": "bg-orange-500",
  "SEV-3": "bg-yellow-500",
  "SEV-4": "bg-blue-500",
};

const statusColors: Record<string, string> = {
  open: "bg-red-500",
  investigating: "bg-yellow-500",
  resolved: "bg-green-500",
};

interface IncidentHeaderProps {
  incident: Incident;
}

export default function IncidentHeader({ incident }: IncidentHeaderProps) {
  const severity = incident.assessment?.severity || "SEV-4";
  const sevColor = severityColors[severity] || "bg-gray-500";
  const statusColor = statusColors[incident.status] || "bg-gray-500";

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-xl font-bold text-gray-100">{incident.title}</h1>
          <p className="text-sm text-gray-400 mt-1">
            {incident.affected_service} &middot; {incident.environment}
          </p>
        </div>
        <div className="flex gap-2">
          <span
            className={`${sevColor} text-white text-xs font-bold px-2.5 py-1 rounded`}
          >
            {severity}
          </span>
          <span
            className={`${statusColor} text-white text-xs font-bold px-2.5 py-1 rounded capitalize`}
          >
            {incident.status}
          </span>
        </div>
      </div>
    </div>
  );
}
