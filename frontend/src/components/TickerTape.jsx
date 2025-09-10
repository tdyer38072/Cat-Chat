import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

// ----------------------
// TICKER TAPE
// ----------------------
export default function TickerTape() {
  const [items, setItems] = useState([]);

  useEffect(() => {
    async function fetchData() {
      try {
        const [affiliateRes, tipsRes] = await Promise.all([
          fetch('/backend/infra/affiliate_links.json'),
          fetch('/backend/infra/system_tips.json')
        ]);
        const affiliateData = await affiliateRes.json();
        const tipsData = await tipsRes.json();

        // Merge affiliate promos + system tips into one ticker list
        const merged = [
          ...Object.values(affiliateData).map(item => ({
            label: item.label,
            url: item.url
          })),
          ...tipsData.map(item => ({
            label: item.text,
            url: item.url || null
          }))
        ];

        setItems(merged);
      } catch (e) {
        console.error('Failed to load ticker data', e);
      }
    }
    fetchData();
  }, []);

  return (
    <div className="w-full bg-gray-800 text-white overflow-hidden h-10 flex items-center shadow-md">
      <motion.div
        className="flex gap-10 whitespace-nowrap px-4"
        animate={{ x: ['100%', '-100%'] }}
        transition={{ repeat: Infinity, duration: 20, ease: 'linear' }}
      >
        {items.map((item, i) => (
          <span
            key={i}
            className="cursor-pointer hover:underline"
            onClick={() => item.url && window.open(item.url, '_blank')}
          >
            {item.label}
          </span>
        ))}
      </motion.div>
    </div>
  );
}
