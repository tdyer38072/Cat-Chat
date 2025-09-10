import React from 'react';

export default function WhisperConsentPopup({ onClose }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white p-5 rounded shadow-lg max-w-sm w-full">
        <h2 className="text-lg font-bold mb-2">Voice Assistant Enabled</h2>
        <p className="mb-4">Voice assistant is now listening for "Hey Cat". You can disable this at any time from the Settings panel.</p>
        <button onClick={onClose} className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 w-full">OK</button>
      </div>
    </div>
  );
}