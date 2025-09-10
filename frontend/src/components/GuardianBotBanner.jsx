import React from 'react';

export default function GuardianBotBanner({ status = "active", threats = 0 }) {
  const isLockdown = status === "lockdown";

  return (
    <div className={`${isLockdown ? 'bg-red-600' : 'bg-green-600'} text-white px-4 py-2 rounded-md shadow-md mb-3`}>
      <div className="flex justify-between items-center">
        <span className="text-sm font-medium">
          🛡 GuardianBot Status: {isLockdown ? '🔒 LOCKDOWN MODE' : '✅ Active Protection'}
        </span>
        {threats > 0 && (
          <span className="text-sm">{threats} threats blocked today</span>
        )}
      </div>
    </div>
  );
}