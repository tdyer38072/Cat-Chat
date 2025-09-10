import React from 'react';

export default function AffiliateDisclosureTooltip() {
  return (
    <div className="relative group inline-block">
      <span className="text-xs text-gray-500 dark:text-gray-300 cursor-pointer underline">
        ℹ Affiliate Info
      </span>
      <div className="absolute left-0 bottom-full mb-2 hidden group-hover:block bg-gray-800 text-white text-xs rounded px-3 py-2 w-56 shadow-lg">
        This listing may contain affiliate links. We may receive compensation if you choose to buy.
      </div>
    </div>
  );
}