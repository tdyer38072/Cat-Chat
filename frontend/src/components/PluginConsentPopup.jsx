import React from 'react';

export default function PluginConsentPopup({ onConfirm, onCancel }) {
  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white p-6 rounded-lg shadow-lg w-full max-w-md">
        <h2 className="text-xl font-semibold mb-4">Plugin Consent</h2>
        <p className="mb-4">
          This plugin runs on your own API key and may connect to third-party systems.
          We do not store your keys or plugin output.
        </p>
        <div className="flex items-center mb-4">
          <input type="checkbox" id="consent" className="mr-2" />
          <label htmlFor="consent">I understand and want to proceed</label>
        </div>
        <div className="flex justify-end gap-2">
          <button onClick={onCancel} className="px-4 py-2 bg-gray-300 rounded hover:bg-gray-400">Cancel</button>
          <button onClick={onConfirm} className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">Continue</button>
        </div>
      </div>
    </div>
  );
}