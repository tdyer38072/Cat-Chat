import React, { useState } from 'react';

export default function TaskStackPanel({ tasks = [] }) {
  const [expandedIndex, setExpandedIndex] = useState(null);

  const toggleExpand = (index) => {
    setExpandedIndex(expandedIndex === index ? null : index);
  };

  return (
    <div className="bg-gray-100 dark:bg-gray-800 border border-gray-300 dark:border-gray-700 rounded-md shadow-md p-4 w-full max-w-xl mx-auto my-4">
      <h3 className="text-lg font-semibold mb-3">🧠 Task Stack</h3>
      {tasks.length === 0 ? (
        <p className="text-sm text-gray-500">No active tasks</p>
      ) : (
        <ul className="flex flex-col gap-2">
          {tasks.map((task, index) => (
            <li key={index} className="border border-gray-300 dark:border-gray-600 rounded bg-white dark:bg-gray-900">
              <button
                onClick={() => toggleExpand(index)}
                className="w-full flex justify-between items-center px-3 py-2 text-sm font-medium text-left hover:bg-gray-200 dark:hover:bg-gray-700 rounded-t"
              >
                <span>{expandedIndex === index ? "▼" : "▶"} {task.title}</span>
                <span className="text-xs">{task.status}</span>
              </button>
              {expandedIndex === index && (
                <div className="p-3 text-xs border-t border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800">
                  <pre className="whitespace-pre-wrap">{task.details}</pre>
                </div>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}