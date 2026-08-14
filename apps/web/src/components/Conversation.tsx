"use client";

import { useState } from "react";
import type { ConversationMessage } from "@/types/incident";

interface ConversationProps {
  messages: ConversationMessage[];
  onSend: (message: string) => void;
  isLoading: boolean;
}

export default function Conversation({ messages, onSend, isLoading }: ConversationProps) {
  const [input, setInput] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSend(input.trim());
    setInput("");
  };

  return (
    <div className="bg-gray-800 border border-gray-700 rounded-lg p-4">
      <h2 className="text-sm font-semibold text-gray-300 uppercase tracking-wider mb-3">
        Incident Conversation
      </h2>

      {messages.length > 0 && (
        <div className="space-y-3 mb-4 max-h-80 overflow-y-auto">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`text-sm p-3 rounded ${
                msg.role === "user"
                  ? "bg-gray-700 text-gray-200"
                  : "bg-gray-900 text-gray-200 border border-gray-700"
              }`}
            >
              <div className="text-xs font-medium text-gray-400 mb-1">
                {msg.role === "user" ? "Operator" : "Incident Commander"}
              </div>
              <div className="whitespace-pre-wrap">{msg.content}</div>
            </div>
          ))}
        </div>
      )}

      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Provide additional information or ask a question..."
          disabled={isLoading}
          className="flex-1 px-3 py-2 bg-gray-900 border border-gray-700 rounded text-gray-100 text-sm focus:ring-blue-500 focus:border-blue-500 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-700 disabled:text-gray-500 text-white text-sm font-medium rounded transition-colors"
        >
          {isLoading ? "..." : "Send"}
        </button>
      </form>
    </div>
  );
}
