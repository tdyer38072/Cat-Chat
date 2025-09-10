import React, { useState } from 'react';

export default function CollapsibleCodeBlock({ title = "Code", language = "javascript", code = "" }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="my-4 rounded-md border border-gray-300 dark:border-gray-600 bg-gray-100 dark:bg-gray-800">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full text-left px-4 py-2 text-sm font-medium bg-gray-200 dark:bg-gray-700 hover:bg-gray-300 dark:hover:bg-gray-600 rounded-t-md focus:outline-none"
      >
        {isOpen ? "▼" : "▶"} {title}
      </button>
      {isOpen && (
        <pre className={`overflow-x-auto p-4 text-sm font-mono bg-white dark:bg-gray-900 text-${language}`}>
          <code>
            {code}
          </code>
        </pre>
      )}
    </div>
  );
}