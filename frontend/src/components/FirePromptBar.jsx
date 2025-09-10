import React, { useState } from 'react';
import FireButton from './FireButton';
import FireCatModal from './FireCatModal';

const FirePromptBar = () => {
  const [fireMode, setFireMode] = useState(null);

  return (
    <div className="relative flex items-center border-t p-3 bg-white">
      <button className="text-xl px-2">➕</button>
      <input type="text" placeholder="Ask FireCat..." className="flex-1 border mx-2 p-2 rounded" />
      <button className="text-xl px-2">🎤</button>
      <button className="text-xl px-2">➤</button>
      <FireButton onClick={() => setFireMode(true)} />
      {fireMode && <FireCatModal onSelect={(mode) => { console.log('Selected:', mode); setFireMode(false); }} />}
    </div>
  );
};

export default FirePromptBar;