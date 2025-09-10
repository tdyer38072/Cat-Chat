import React from 'react';

export default function ClaudeConsentPopup({ onConfirm, onCancel }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-lg w-full max-w-md">
        <h2 className="text-lg font-bold mb-3">Claude Cloud Acceleration</h2>
        <p className="mb-4 text-sm">
          Do you want to allow CAT CHAT to temporarily decrypt your memory for summarization?
          No data will be stored. Session-only. Default: OFF.
        </p>
        <div className="flex justify-end gap-2">
          <button onClick={onCancel} className="px-4 py-2 bg-gray-300 rounded hover:bg-gray-400">Cancel</button>
          <button onClick={onConfirm} className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700">Allow</button>
        </div>
      </div>
    </div>
  );
}