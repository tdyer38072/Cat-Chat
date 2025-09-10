
import React from "react";

export default function GuiCommandPanel({ commands = [], run }) {
  if (!commands.length) return null;
  return (
    <div className="border-t pt-4 space-y-2">
      <h2 className="text-md font-semibold">🧩 GUI Commands</h2>
      <div className="grid grid-cols-2 gap-2">
        {Array.isArray(commands) && Array.isArray(commands) && commands.map(cmd => (
          <button
            key={cmd.id}
            onClick={() => run(cmd.prompt)}
            className="bg-gray-200 hover:bg-gray-300 px-3 py-1 rounded text-left text-sm"
            title={cmd.description}
          >
            {cmd.id.replace(/_/g, " ")}
          </button>
        ))}
      </div>
    </div>
  );
}
