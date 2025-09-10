import React, { useState } from 'react';

export default function FileAccessModal({ onClose, onGrant }) {
  const [folderPath, setFolderPath] = useState("");

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-lg w-full max-w-lg">
        <h2 className="text-lg font-bold mb-3">File Access Permission</h2>
        <p className="text-sm mb-4">
          Allow CAT CHAT to access a local folder. This will grant read/write privileges to bots for automation purposes.
        </p>
        <input
          type="text"
          placeholder="Enter folder path or browse..."
          value={folderPath}
          onChange={(e) => setFolderPath(e.target.value)}
          className="w-full p-2 border rounded mb-4 text-sm"
        />
        <div className="flex justify-end gap-2">
          <button onClick={onClose} className="px-4 py-2 bg-gray-300 rounded hover:bg-gray-400">Cancel</button>
          <button
            onClick={() => onGrant(folderPath)}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
          >
            Grant Access
          </button>
        </div>
      </div>
    </div>
  );
}