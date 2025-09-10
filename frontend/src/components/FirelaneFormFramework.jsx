import React, { useState } from 'react';

export default function FirelaneFormFramework({ fields = [], onSubmit, title = "Bot Helper Form", cta = "Catify" }) {
  const [formState, setFormState] = useState({});

  const handleChange = (field, value) => {
    setFormState({ ...formState, [field]: value });
  };

  const handleSubmit = () => {
    if (Object.keys(formState).length > 0) {
      onSubmit(formState);
    }
  };

  return (
    <div className="bg-orange-50 dark:bg-gray-800 border border-orange-300 dark:border-orange-500 p-4 rounded-md shadow-md w-full max-w-xl mx-auto my-6">
      <h3 className="text-lg font-semibold text-orange-800 dark:text-orange-200 mb-4">{title}</h3>
      <div className="flex flex-col gap-3">
        {fields.map(({ label, name, placeholder, type = "text" }) => (
          <div key={name} className="flex flex-col">
            <label htmlFor={name} className="text-sm text-gray-700 dark:text-gray-300 mb-1">{label}</label>
            <input
              type={type}
              id={name}
              placeholder={placeholder}
              value={formState[name] || ""}
              onChange={(e) => handleChange(name, e.target.value)}
              className="p-2 rounded border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900 text-sm"
            />
          </div>
        ))}
      </div>
      <div className="flex justify-end mt-4">
        <button
          onClick={handleSubmit}
          className="px-4 py-2 bg-orange-600 text-white rounded hover:bg-orange-700"
        >
          {cta}
        </button>
      </div>
    </div>
  );
}