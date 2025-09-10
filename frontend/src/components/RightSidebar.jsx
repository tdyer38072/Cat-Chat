// [CLAUDE ENHANCEMENT] - Right sidebar container with collapsible sections and Brain Dashboard
import React, { useState } from 'react';
import BrainDashboard from './BrainDashboard';

export default function RightSidebar({ children, onCollapse }) {
  const [isCollapsed, setIsCollapsed] = useState(false);
  
  return (
    <div style={{
      display: 'flex',
      flexDirection: 'column',
      height: '100%',
      position: 'relative'
    }}>
      {/* [CLAUDE ENHANCEMENT] - Toggle button */}
      <button
        onClick={() => {
          if (onCollapse) {
            onCollapse(true);
          } else {
            setIsCollapsed(!isCollapsed);
          }
        }}
        style={{
          position: 'absolute',
          left: '-1rem',
          top: '1rem',
          width: '2rem',
          height: '2rem',
          background: 'white',
          border: '1px solid #e5e7eb',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          cursor: 'pointer',
          zIndex: 10,
          boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
          transition: 'all 0.2s'
        }}
        onMouseEnter={(e) => {
          e.currentTarget.style.boxShadow = '0 4px 6px rgba(0,0,0,0.1)';
        }}
        onMouseLeave={(e) => {
          e.currentTarget.style.boxShadow = '0 1px 3px rgba(0,0,0,0.1)';
        }}
      >
        {isCollapsed ? '←' : '→'}
      </button>
      
      {/* [CLAUDE ENHANCEMENT] - Content area with Brain Dashboard */}
      <div style={{
        display: isCollapsed ? 'none' : 'flex',
        flexDirection: 'column',
        gap: '1rem',
        height: '100%',
        overflowY: 'auto'
      }}>
        {/* Brain Dashboard at the top */}
        <BrainDashboard />
        
        {/* Existing children (MemoryVault, etc.) */}
        {children}
      </div>
      
      {/* [CLAUDE ENHANCEMENT] - Collapsed state indicator */}
      {isCollapsed && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          height: '100%',
          color: '#9ca3af',
          fontSize: '0.875rem',
          writingMode: 'vertical-rl',
          textOrientation: 'mixed'
        }}>
          Sidebar Hidden
        </div>
      )}
    </div>
  );
}