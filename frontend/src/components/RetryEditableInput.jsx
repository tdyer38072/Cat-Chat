import React, { useState } from 'react';

export default function RetryEditableInput({ originalText = "", onRetry }) {
  const [input, setInput] = useState(originalText);
  const [isEditing, setIsEditing] = useState(false);

  const handleRetry = () => {
    if (input.trim()) {
      onRetry(input.trim());
      setIsEditing(false);
    }
  };

  return (
    <div className="w-full my-4">
      {!isEditing ? (
        <button
          onClick={() => setIsEditing(true)}
          className="text-blue-600 text-sm hover:underline"
        >
          🔁 Retry & Edit
        </button>
      ) : (
        <div className="flex flex-col gap-2">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            className="w-full p-2 rounded border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-sm"
            rows={3}
          />
          <div className="flex justify-end gap-2">
            <button
              onClick={() => setIsEditing(false)}
              className="px-3 py-1 text-sm bg-gray-300 dark:bg-gray-600 rounded hover:bg-gray-400"
            >
              Cancel
            </button>
            <button
              onClick={handleRetry}
              className="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700"
            >
              Send Again
            </button>
          </div>
        </div>
      )}
    </div>
  );
}