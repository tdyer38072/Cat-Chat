import React from 'react';

const FireCatModal = ({ onSelect }) => {
  return (
    <div className="fixed bottom-20 right-4 bg-white shadow-xl border rounded-md p-4 z-50 w-64">
      <h3 className="text-lg font-bold mb-2">🔥 What are we doing?</h3>
      <button onClick={() => onSelect('fireplace')} className="block w-full py-2 mb-2 bg-red-100 hover:bg-red-200 rounded">List on FirePlace</button>
      <button onClick={() => onSelect('firelane')} className="block w-full py-2 mb-2 bg-orange-100 hover:bg-orange-200 rounded">Run a Firelane</button>
      <button onClick={() => onSelect('plugin')} className="block w-full py-2 bg-yellow-100 hover:bg-yellow-200 rounded">Launch a Plugin</button>
    </div>
  );
};

export default FireCatModal;