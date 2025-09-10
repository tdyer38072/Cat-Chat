import React, { useState, useEffect, useRef } from 'react';
import { EmojiSpan } from '../utils/emojiUtils';

const ScrollingTicker = ({ 
  speed = 50, 
  pauseOnHover = true, 
  autoUpdate = true, 
  updateInterval = 300000,
  apiEndpoint = '/api/ticker/content',
  fallbackContent = '🔥 Welcome to CAT CHAT - No monthly fees, pure automation power!',
  userId = null
}) => {
  const [tickerContent, setTickerContent] = useState(fallbackContent);
  const [isPlaying, setIsPlaying] = useState(true);
  const tickerRef = useRef(null);
  const contentRef = useRef(null);
  
  // Fetch ticker content
  const fetchTickerContent = async () => {
    try {
      const url = userId ? `${apiEndpoint}?user_id=${userId}` : apiEndpoint;
      const response = await fetch(url);
      
      if (response.ok) {
        const data = await response.json();
        if (data.ticker_content) {
          setTickerContent(data.ticker_content);
        }
      }
    } catch (error) {
      console.warn('Failed to fetch ticker content:', error);
      // Keep using current content
    }
  };
  
  // Initial fetch and auto-update
  useEffect(() => {
    fetchTickerContent();
    
    if (autoUpdate) {
      const interval = setInterval(fetchTickerContent, updateInterval);
      return () => clearInterval(interval);
    }
  }, [userId, autoUpdate, updateInterval]);
  
  // Animation effect
  useEffect(() => {
    const ticker = tickerRef.current;
    const content = contentRef.current;
    
    if (!ticker || !content || !isPlaying) return;
    
    const animate = () => {
      const contentWidth = content.scrollWidth;
      const containerWidth = ticker.clientWidth;
      
      // Reset position when content scrolls completely off screen
      let currentTransform = parseFloat(content.style.transform.replace('translateX(', '').replace('px)', '')) || 0;
      
      if (Math.abs(currentTransform) >= contentWidth) {
        currentTransform = containerWidth;
      }
      
      // Move left by speed
      currentTransform -= speed / 60; // 60fps
      content.style.transform = `translateX(${currentTransform}px)`;
    };
    
    const animationFrame = setInterval(animate, 1000 / 60); // 60fps
    
    return () => clearInterval(animationFrame);
  }, [tickerContent, isPlaying, speed]);
  
  const handleMouseEnter = () => {
    if (pauseOnHover) {
      setIsPlaying(false);
    }
  };
  
  const handleMouseLeave = () => {
    if (pauseOnHover) {
      setIsPlaying(true);
    }
  };
  
  const handleTickerClick = (event) => {
    // Extract link from ticker content if clicked
    const clickText = event.target.textContent;
    
    // Simple link detection - in real implementation, would be more sophisticated
    if (clickText.includes('CanvaInferno')) {
      window.open('/firelanes/canvainferno', '_blank');
    } else if (clickText.includes('AffiliateSparkle')) {
      window.open('/firelanes/affiliatesparkle', '_blank');
    } else if (clickText.includes('MoltenMacro')) {
      window.open('/firelanes/moltenmacro', '_blank');
    } else if (clickText.includes('Google Workspace')) {
      window.open('https://workspace.google.com/partner/catchat', '_blank');
    }
  };
  
  return (
    <div 
      ref={tickerRef}
      className="catchat-ticker"
      style={{
        position: 'fixed',
        top: '0',
        left: '0',
        right: '0',
        zIndex: '1000',
        background: 'linear-gradient(90deg, #FF6B35, #F59E0B)',
        color: 'white',
        padding: '8px 0',
        fontWeight: 'bold',
        fontSize: '14px',
        whiteSpace: 'nowrap',
        overflow: 'hidden',
        cursor: 'pointer',
        userSelect: 'none'
      }}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      onClick={handleTickerClick}
      title="Click for offers and promotions"
    >
      <div 
        ref={contentRef}
        style={{
          display: 'inline-block',
          transform: 'translateX(100%)',
          transition: isPlaying ? 'none' : 'transform 0.3s ease',
          paddingLeft: '20px',
          paddingRight: '20px'
        }}
      >
        {tickerContent}
      </div>
      
      {/* Gradient fade edges */}
      <div style={{
        position: 'absolute',
        top: '0',
        left: '0',
        width: '50px',
        height: '100%',
        background: 'linear-gradient(90deg, rgba(255,107,53,1), transparent)',
        pointerEvents: 'none'
      }} />
      
      <div style={{
        position: 'absolute',
        top: '0',
        right: '0',
        width: '50px',
        height: '100%',
        background: 'linear-gradient(270deg, rgba(245,158,11,1), transparent)',
        pointerEvents: 'none'
      }} />
    </div>
  );
};

export default ScrollingTicker;

// Default ticker content variations
export const TICKER_CONTENT = {
  default: "🔥 Welcome to CAT CHAT • 💎 No monthly fees EVER • 🚀 CanvaInferno Pro - Build template empires • 🛒 AffiliateSparkle - Legal affiliate automation • 🎬 MoltenMacro - Excel-style automation • ✨ Try FREE Lite versions",
  
  new_user: "🎉 Welcome to CAT CHAT! • ✨ Try FREE Lite FireLanes - No credit card required • 🚀 One-time purchases only - No subscription traps! • 🔥 Start building your automation empire today",
  
  lite_user: "💎 Ready to upgrade? • 🔥 CanvaInferno Pro unlocks unlimited designs + $1000+ monthly potential • 📈 Template empire awaits - Upgrade for resale rights • 🚀 From 10 designs to unlimited power",
  
  pro_user: "🏢 Try our Agency Bundle - All FireLanes + advanced features • 🛒 AffiliateSparkle perfect for your marketing automation • 🎬 MoltenMacro complements your workflow perfectly • 💼 Save $200 with bundles",
  
  agency: "🚀 Google Workspace Business required for advanced team automation • 💼 Agency Bundle includes priority support + team collaboration • 📊 Bulk licensing available for teams"
};

// Helper function to get appropriate ticker content
export const getTickerContentForUser = (userType = 'default') => {
  return TICKER_CONTENT[userType] || TICKER_CONTENT.default;
};
