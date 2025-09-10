import React, { useState } from 'react';

const FireCatForm = ({ schema }) => {
  const [form, setForm] = useState({});

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
  };

  return (
    <form className="p-4 space-y-4">
      {schema.fields.map(field => (
        <div key={field.name}>
          <label className="block font-medium mb-1">{field.label}</label>
          {field.type === 'textarea' ? (
            <textarea className="w-full border p-2 rounded" onChange={e => handleChange(field.name, e.target.value)} />
          ) : field.type === 'file' ? (
            <input type="file" onChange={e => handleChange(field.name, e.target.files[0])} />
          ) : (
            <input type={field.type} className="w-full border p-2 rounded" onChange={e => handleChange(field.name, e.target.value)} />
          )}
        </div>
      ))}
      <button type="submit" className="bg-red-500 text-white px-4 py-2 rounded">🔥 Submit</button>
    </form>
  );
};

export default FireCatForm;