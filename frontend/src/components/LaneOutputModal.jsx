
import React from 'react';

const LaneOutputModal = ({ lane }) => {
  if (!lane) return <div>No lane selected.</div>;

  const { name, description } = lane;

  return (
    <div className="lane-modal">
      <h2>{name}</h2>
      <p>{description}</p>
      {/* Add more rendering logic here */}
    </div>
  );
};

export default LaneOutputModal;
