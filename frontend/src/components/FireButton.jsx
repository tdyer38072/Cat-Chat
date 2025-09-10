import React from 'react';

const FireButton = ({ onClick }) => {
  return (
    <button
      onClick={onClick}
      className="text-red-500 hover:text-red-700 animate-pulse transition duration-200"
      title="Summon FireCat 🔥"
    >
      🔥
    </button>
  );
};

export default FireButton;