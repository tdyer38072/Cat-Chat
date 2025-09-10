import React, { useState } from 'react';

const categories = {
  AI: ['Claude', 'OpenAI', 'GPT Tools'],
  Media: ['Whisper', 'ElevenLabs', 'Video Tools'],
  Productivity: ['Drive', 'Notion', 'Make.com'],
  Connectors: ['File Access', 'Filesystem', 'Calendar']
};

export default function PluginLauncherModal({ onClose, onSelect }) {
  const [activeTab, setActiveTab] = useState(Object.keys(categories)[0]);

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-lg w-full max-w-2xl">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold">Enable a Plugin</h2>
          <button onClick={onClose} className="text-gray-600 dark:text-gray-300 hover:text-red-500">✖</button>
        </div>
        <div className="flex mb-4 border-b dark:border-gray-700">
          {Object.keys(categories).map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveTab(cat)}
              className={`px-4 py-2 text-sm font-medium border-b-2 ${
                activeTab === cat
                  ? 'border-blue-600 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-blue-600'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
        <div className="grid grid-cols-2 gap-3">
          {categories[activeTab].map((plugin) => (
            <button
              key={plugin}
              onClick={() => onSelect(plugin)}
              className="px-4 py-2 bg-gray-100 dark:bg-gray-800 hover:bg-blue-100 dark:hover:bg-blue-900 text-sm rounded shadow-sm"
            >
              {plugin}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}