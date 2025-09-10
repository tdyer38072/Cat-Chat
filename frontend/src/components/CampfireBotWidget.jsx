// [CLAUDE ENHANCEMENT] - CampfireBot Widget for CAT CHAT Interface
import React, { useState, useEffect } from 'react';
import { useI18n } from '../hooks/useI18n.jsx';
import { apiRequest, API_ENDPOINTS } from '../config.js';
import CampfireBrowser from './CampfireBrowser.jsx';

export default function CampfireBotWidget() {
  const { t } = useI18n();
  const [isExpanded, setIsExpanded] = useState(false);
  const [isBrowserOpen, setIsBrowserOpen] = useState(false);
  const [recentThreads, setRecentThreads] = useState([]);
  const [trendingTopics, setTrendingTopics] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [notifications, setNotifications] = useState([]);

  // Load initial data when widget mounts
  useEffect(() => {
    loadCampfireData();
    // Set up periodic updates
    const interval = setInterval(loadCampfireData, 300000); // 5 minutes
    return () => clearInterval(interval);
  }, []);

  const loadCampfireData = async () => {
    setIsLoading(true);
    try {
      // Get personalized feed
      const feedResponse = await apiRequest(API_ENDPOINTS.campfire.feed, {
        method: 'POST',
        body: JSON.stringify({
          command: 'get_user_feed',
          type: 'mixed',
          limit: 5,
          user_id: 'current_user'
        })
      });

      if (feedResponse.feed) {
        setRecentThreads(feedResponse.feed.items || []);
      }

      // Get trending topics
      const trendingResponse = await apiRequest(API_ENDPOINTS.campfire.trending, {
        method: 'POST',
        body: JSON.stringify({
          command: 'get_trending',
          limit: 10
        })
      });

      if (trendingResponse.trending) {
        setTrendingTopics(trendingResponse.trending.topics || []);
      }

      // Check for notifications
      const notificationsResponse = await apiRequest(API_ENDPOINTS.campfire.notifications, {
        method: 'POST',
        body: JSON.stringify({
          command: 'get_notifications',
          user_id: 'current_user'
        })
      });

      if (notificationsResponse.notifications) {
        setNotifications(notificationsResponse.notifications || []);
      }

    } catch (error) {
      console.error('Failed to load Campfire data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickAction = async (action, data = {}) => {
    try {
      switch (action) {
        case 'scan_community':
          await apiRequest(API_ENDPOINTS.campfire.scan, {
            method: 'POST',
            body: JSON.stringify({
              command: 'scan_community'
            })
          });
          loadCampfireData(); // Refresh data
          break;
        
        case 'schedule_engagement':
          await apiRequest(API_ENDPOINTS.campfire.schedule, {
            method: 'POST',
            body: JSON.stringify({
              command: 'schedule_engagement',
              ...data
            })
          });
          break;
        
        case 'open_browser':
          setIsBrowserOpen(true);
          break;
      }
    } catch (error) {
      console.error('Quick action failed:', error);
    }
  };

  if (!isExpanded) {
    // Collapsed state - floating button with notification badge
    return (
      <>
        <div
          onClick={() => setIsExpanded(true)}
          style={{
            position: 'fixed',
            bottom: '2rem',
            right: '2rem',
            width: '60px',
            height: '60px',
            background: 'linear-gradient(135deg, #ff6b35 0%, #f7931e 100%)',
            borderRadius: '50%',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            cursor: 'pointer',
            boxShadow: '0 4px 12px rgba(255, 107, 53, 0.3)',
            transition: 'all 0.3s ease',
            zIndex: 1000,
            position: 'relative'
          }}
          onMouseEnter={(e) => {
            e.target.style.transform = 'scale(1.1)';
            e.target.style.boxShadow = '0 6px 20px rgba(255, 107, 53, 0.4)';
          }}
          onMouseLeave={(e) => {
            e.target.style.transform = 'scale(1)';
            e.target.style.boxShadow = '0 4px 12px rgba(255, 107, 53, 0.3)';
          }}
        >
          <span style={{ fontSize: '2rem' }}>🔥</span>
          
          {/* Notification Badge */}
          {notifications.length > 0 && (
            <div style={{
              position: 'absolute',
              top: '-2px',
              right: '-2px',
              background: '#ef4444',
              color: 'white',
              borderRadius: '50%',
              width: '20px',
              height: '20px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '0.75rem',
              fontWeight: 'bold'
            }}>
              {notifications.length > 9 ? '9+' : notifications.length}
            </div>
          )}
        </div>

        {/* Campfire Browser Modal */}
        <CampfireBrowser
          isOpen={isBrowserOpen}
          onClose={() => setIsBrowserOpen(false)}
        />
      </>
    );
  }

  // Expanded state - full widget panel
  return (
    <>
      <div style={{
        position: 'fixed',
        bottom: '2rem',
        right: '2rem',
        width: '380px',
        maxHeight: '600px',
        background: 'white',
        borderRadius: '1rem',
        boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        zIndex: 1000,
        border: '1px solid #e5e7eb'
      }}>
        {/* Header */}
        <div style={{
          background: 'linear-gradient(135deg, #ff6b35 0%, #f7931e 100%)',
          color: 'white',
          padding: '1rem',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ fontSize: '1.5rem' }}>🔥</span>
            <div>
              <h3 style={{ margin: 0, fontSize: '1rem', fontWeight: '600' }}>CampfireBot</h3>
              <p style={{ margin: 0, fontSize: '0.75rem', opacity: 0.9 }}>Community Bridge</p>
            </div>
          </div>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            {/* Open Browser Button */}
            <button
              onClick={() => handleQuickAction('open_browser')}
              style={{
                background: 'rgba(255, 255, 255, 0.2)',
                border: 'none',
                color: 'white',
                padding: '0.5rem',
                borderRadius: '0.375rem',
                cursor: 'pointer',
                fontSize: '1rem'
              }}
              title="Open Community Browser"
            >
              🌐
            </button>
            
            {/* Collapse Button */}
            <button
              onClick={() => setIsExpanded(false)}
              style={{
                background: 'rgba(255, 255, 255, 0.2)',
                border: 'none',
                color: 'white',
                padding: '0.5rem',
                borderRadius: '0.375rem',
                cursor: 'pointer'
              }}
            >
              ✕
            </button>
          </div>
        </div>

        {/* Content */}
        <div style={{
          flex: 1,
          overflowY: 'auto',
          padding: '1rem'
        }}>
          {/* Quick Actions */}
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#374151', marginBottom: '0.75rem' }}>
              Quick Actions
            </h4>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              <QuickActionButton
                onClick={() => handleQuickAction('scan_community')}
                icon="🔍"
                label="Scan Community"
                loading={isLoading}
              />
              <QuickActionButton
                onClick={() => handleQuickAction('open_browser')}
                icon="🌐"
                label="Browse"
              />
              <QuickActionButton
                onClick={() => handleQuickAction('schedule_engagement')}
                icon="⏰"
                label="Schedule"
              />
            </div>
          </div>

          {/* Notifications */}
          {notifications.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#374151', marginBottom: '0.75rem' }}>
                🔔 Notifications ({notifications.length})
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {notifications.slice(0, 3).map((notification, index) => (
                  <NotificationItem
                    key={index}
                    notification={notification}
                    onClick={() => handleQuickAction('open_browser')}
                  />
                ))}
                {notifications.length > 3 && (
                  <button
                    onClick={() => handleQuickAction('open_browser')}
                    style={{
                      padding: '0.5rem',
                      background: '#f3f4f6',
                      border: 'none',
                      borderRadius: '0.375rem',
                      cursor: 'pointer',
                      fontSize: '0.75rem',
                      color: '#6b7280'
                    }}
                  >
                    View all {notifications.length} notifications
                  </button>
                )}
              </div>
            </div>
          )}

          {/* Recent Threads */}
          <div style={{ marginBottom: '1.5rem' }}>
            <h4 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#374151', marginBottom: '0.75rem' }}>
              🧵 Recent Threads
            </h4>
            {recentThreads.length > 0 ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {recentThreads.slice(0, 3).map((thread, index) => (
                  <ThreadPreview
                    key={index}
                    thread={thread}
                    onClick={() => handleQuickAction('open_browser')}
                  />
                ))}
              </div>
            ) : (
              <p style={{ fontSize: '0.75rem', color: '#9ca3af', fontStyle: 'italic' }}>
                No recent threads found
              </p>
            )}
          </div>

          {/* Trending Topics */}
          <div>
            <h4 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#374151', marginBottom: '0.75rem' }}>
              📈 Trending Now
            </h4>
            {trendingTopics.length > 0 ? (
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.25rem' }}>
                {trendingTopics.slice(0, 6).map((topic, index) => (
                  <TrendingTag
                    key={index}
                    topic={topic}
                    onClick={() => handleQuickAction('open_browser')}
                  />
                ))}
              </div>
            ) : (
              <p style={{ fontSize: '0.75rem', color: '#9ca3af', fontStyle: 'italic' }}>
                Loading trending topics...
              </p>
            )}
          </div>
        </div>

        {/* Footer Status */}
        <div style={{
          padding: '0.75rem 1rem',
          background: '#f9fafb',
          borderTop: '1px solid #e5e7eb',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <div style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              background: isLoading ? '#f59e0b' : '#10b981'
            }} />
            <span style={{ fontSize: '0.75rem', color: '#6b7280' }}>
              {isLoading ? 'Syncing...' : 'Connected'}
            </span>
          </div>
          <span style={{ fontSize: '0.75rem', color: '#9ca3af' }}>
            CampfireBot v1.0
          </span>
        </div>
      </div>

      {/* Campfire Browser Modal */}
      <CampfireBrowser
        isOpen={isBrowserOpen}
        onClose={() => setIsBrowserOpen(false)}
      />
    </>
  );
}

// Quick Action Button Component
function QuickActionButton({ onClick, icon, label, loading = false }) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      style={{
        display: 'flex',
        alignItems: 'center',
        gap: '0.25rem',
        padding: '0.5rem 0.75rem',
        background: '#f3f4f6',
        border: 'none',
        borderRadius: '0.375rem',
        cursor: loading ? 'not-allowed' : 'pointer',
        fontSize: '0.75rem',
        color: '#374151',
        transition: 'all 0.2s'
      }}
      onMouseEnter={(e) => !loading && (e.target.style.background = '#e5e7eb')}
      onMouseLeave={(e) => !loading && (e.target.style.background = '#f3f4f6')}
    >
      <span>{loading ? '⏳' : icon}</span>
      <span>{label}</span>
    </button>
  );
}

// Notification Item Component
function NotificationItem({ notification, onClick }) {
  return (
    <div
      onClick={onClick}
      style={{
        padding: '0.5rem',
        background: '#fef3c7',
        border: '1px solid #fbbf24',
        borderRadius: '0.375rem',
        cursor: 'pointer',
        fontSize: '0.75rem',
        transition: 'all 0.2s'
      }}
      onMouseEnter={(e) => {
        e.target.style.background = '#fde68a';
      }}
      onMouseLeave={(e) => {
        e.target.style.background = '#fef3c7';
      }}
    >
      <div style={{ fontWeight: '500', color: '#92400e', marginBottom: '0.25rem' }}>
        {notification.type === 'reply' ? '💬' : notification.type === 'mention' ? '@' : '🔔'} {notification.title}
      </div>
      <div style={{ color: '#b45309' }}>
        {notification.preview}
      </div>
    </div>
  );
}

// Thread Preview Component
function ThreadPreview({ thread, onClick }) {
  return (
    <div
      onClick={onClick}
      style={{
        padding: '0.5rem',
        background: '#f9fafb',
        border: '1px solid #e5e7eb',
        borderRadius: '0.375rem',
        cursor: 'pointer',
        transition: 'all 0.2s'
      }}
      onMouseEnter={(e) => {
        e.target.style.background = '#f3f4f6';
        e.target.style.borderColor = '#d1d5db';
      }}
      onMouseLeave={(e) => {
        e.target.style.background = '#f9fafb';
        e.target.style.borderColor = '#e5e7eb';
      }}
    >
      <div style={{ fontWeight: '500', fontSize: '0.75rem', color: '#374151', marginBottom: '0.25rem' }}>
        {thread.title}
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.625rem', color: '#9ca3af' }}>
        <span>👤 {thread.author}</span>
        <span>💬 {thread.replies_count}</span>
        {thread.engagement_level === 'high' && <span>🔥</span>}
      </div>
    </div>
  );
}

// Trending Tag Component
function TrendingTag({ topic, onClick }) {
  return (
    <button
      onClick={onClick}
      style={{
        padding: '0.25rem 0.5rem',
        background: '#dbeafe',
        color: '#1e40af',
        border: 'none',
        borderRadius: '0.25rem',
        cursor: 'pointer',
        fontSize: '0.625rem',
        fontWeight: '500',
        transition: 'all 0.2s'
      }}
      onMouseEnter={(e) => {
        e.target.style.background = '#bfdbfe';
      }}
      onMouseLeave={(e) => {
        e.target.style.background = '#dbeafe';
      }}
    >
      #{typeof topic === 'string' ? topic : topic.name}
    </button>
  );
}
