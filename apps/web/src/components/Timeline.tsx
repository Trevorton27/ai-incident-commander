"use client";

interface TimelineProps {
  events: string[];
}

export default function Timeline({ events }: TimelineProps) {
  if (events.length === 0) return null;

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
      <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
        Investigation Timeline
      </h2>
      <div className="space-y-2">
        {events.map((event, i) => (
          <div key={i} className="flex items-center gap-2">
            <div
              className={`w-2 h-2 rounded-full ${
                i === events.length - 1 ? "bg-blue-400 animate-pulse" : "bg-green-400"
              }`}
            />
            <span className="text-sm text-gray-300">{event}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
