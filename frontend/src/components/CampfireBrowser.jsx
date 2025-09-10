// [CLAUDE ENHANCEMENT] - Embedded Campfire Community Browser for CAT CHAT
import React, { useState, useEffect, useCallback } from 'react';
import { useI18n } from '../hooks/useI18n.jsx';
import { apiRequest, API_ENDPOINTS } from '../config.js';

export default function CampfireBrowser({ isOpen, onClose, initialView = 'dashboard' }) {
  const { t } = useI18n();
  const [currentView, setCurrentView] = useState(initialView);
  const [currentTarget, setCurrentTarget] = useState(null);
  const [browserData, setBrowserData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [navigationHistory, setNavigationHistory] = useState([]);

  // Load browser data when view changes
  useEffect(() => {
    if (isOpen) {
      loadBrowserData(currentView, currentTarget);
    }
  }, [isOpen, currentView, currentTarget]);

  const loadBrowserData = async (view, targetId = null) => {
    setIsLoading(true);
    try {
      const response = await apiRequest(API_ENDPOINTS.campfire.embedded, {
        method: 'POST',
        body: JSON.stringify({
          command: 'browse_embedded',
          view: view,
          target_id: targetId,
          user_id: 'current_user' // Replace with actual user ID
        })
      });

      if (response.embedded_browser) {
        setBrowserData(response.embedded_browser);
      }
    } catch (error) {
      console.error('Failed to load browser data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const navigate = (newView, targetId = null) => {
    // Add current view to history
    setNavigationHistory(prev => [...prev, { view: currentView, target: currentTarget }]);
    setCurrentView(newView);
    setCurrentTarget(targetId);
  };

  const goBack = () => {
    if (navigationHistory.length > 0) {
      const previous = navigationHistory[navigationHistory.length - 1];
      setNavigationHistory(prev => prev.slice(0, -1));
      setCurrentView(previous.view);
      setCurrentTarget(previous.target);
    }
  };

  const handleSearch = async (query) => {
    setSearchQuery(query);
    if (query.trim()) {
      try {
        const response = await apiRequest(API_ENDPOINTS.campfire.search, {
          method: 'POST',
          body: JSON.stringify({
            command: 'search_community',
            query: query,
            limit: 20
          })
        });

        if (response.search) {
          setBrowserData({
            view_type: 'search_results',
            content: {
              results: response.search.results,
              query: query,
              suggestions: response.suggestions
            },
            navigation: {
              breadcrumbs: [
                { label: 'Community', view: 'dashboard' },
                { label: `Search: "${query}"`, view: 'search' }
              ]
            }
          });
        }
      } catch (error) {
        console.error('Search error:', error);
      }
    }
  };

  const createThread = async (threadData) => {
    try {
      const response = await apiRequest(API_ENDPOINTS.campfire.create, {
        method: 'POST',
        body: JSON.stringify({
          command: 'create_thread',
          ...threadData,
          user_id: 'current_user'
        })
      });

      if (response.thread) {
        // Navigate to the new thread
        navigate('thread', response.thread.id);
      }
    } catch (error) {
      console.error('Thread creation error:', error);
    }
  };

  const replyToThread = async (threadId, content, replyToId = null) => {
    try {
      const response = await apiRequest(API_ENDPOINTS.campfire.reply, {
        method: 'POST',
        body: JSON.stringify({
          command: 'reply_to_thread',
          thread_id: threadId,
          content: content,
          reply_to_id: replyToId,
          user_id: 'current_user'
        })
      });

      if (response.reply) {
        // Refresh current thread view
        loadBrowserData('thread', threadId);
      }
    } catch (error) {
      console.error('Reply error:', error);
    }
  };

  if (!isOpen) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      right: 0,
      bottom: 0,
      background: 'rgba(0, 0, 0, 0.8)',
      zIndex: 9999,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center'
    }}>
      <div style={{
        width: '95vw',
        height: '90vh',
        background: 'white',
        borderRadius: '1rem',
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
        boxShadow: '0 25px 50px rgba(0, 0, 0, 0.25)'
      }}>
        {/* Header */}
        <CampfireHeader
          onClose={onClose}
          onSearch={handleSearch}
          searchQuery={searchQuery}
          canGoBack={navigationHistory.length > 0}
          onGoBack={goBack}
          breadcrumbs={browserData?.navigation?.breadcrumbs || []}
        />

        {/* Main Content Area */}
        <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
          {/* Sidebar */}
          {browserData?.sidebar && (
            <CampfireSidebar
              sidebar={browserData.sidebar}
              onNavigate={navigate}
              currentView={currentView}
            />
          )}

          {/* Content */}
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
            {isLoading ? (
              <div style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                height: '100%',
                color: '#6b7280'
              }}>
                <div>🔥 Loading Campfire community...</div>
              </div>
            ) : (
              <CampfireContent
                browserData={browserData}
                onNavigate={navigate}
                onCreateThread={createThread}
                onReply={replyToThread}
                currentView={currentView}
                currentTarget={currentTarget}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

// Header component with navigation and search
function CampfireHeader({ onClose, onSearch, searchQuery, canGoBack, onGoBack, breadcrumbs }) {
  const { t } = useI18n();
  const [searchInput, setSearchInput] = useState(searchQuery);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    onSearch(searchInput);
  };

  return (
    <header style={{
      display: 'flex',
      alignItems: 'center',
      padding: '1rem 1.5rem',
      borderBottom: '1px solid #e5e7eb',
      background: 'linear-gradient(135deg, #ff6b35 0%, #f7931e 100%)',
      color: 'white'
    }}>
      {/* Navigation Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <button
          onClick={onGoBack}
          disabled={!canGoBack}
          style={{
            background: 'rgba(255, 255, 255, 0.2)',
            border: 'none',
            color: 'white',
            padding: '0.5rem',
            borderRadius: '0.375rem',
            cursor: canGoBack ? 'pointer' : 'not-allowed',
            opacity: canGoBack ? 1 : 0.5
          }}
        >
          ←
        </button>
        
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span style={{ fontSize: '1.25rem' }}>🔥</span>
          <h1 style={{ fontSize: '1.25rem', fontWeight: '600', margin: 0 }}>
            Campfire Community
          </h1>
        </div>
      </div>

      {/* Breadcrumbs */}
      {breadcrumbs && breadcrumbs.length > 0 && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          marginLeft: '1rem',
          fontSize: '0.875rem',
          opacity: 0.9
        }}>
          {breadcrumbs.map((crumb, index) => (
            <React.Fragment key={index}>
              {index > 0 && <span>/</span>}
              <span>{crumb.label}</span>
            </React.Fragment>
          ))}
        </div>
      )}

      {/* Search */}
      <form onSubmit={handleSearchSubmit} style={{ flex: 1, marginLeft: '2rem', marginRight: '2rem' }}>
        <input
          type="text"
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          placeholder="Search community threads, posts, and discussions..."
          style={{
            width: '100%',
            padding: '0.5rem 1rem',
            borderRadius: '0.5rem',
            border: 'none',
            background: 'rgba(255, 255, 255, 0.9)',
            color: '#1f2937'
          }}
        />
      </form>

      {/* Close Button */}
      <button
        onClick={onClose}
        style={{
          background: 'rgba(255, 255, 255, 0.2)',
          border: 'none',
          color: 'white',
          padding: '0.5rem',
          borderRadius: '0.375rem',
          cursor: 'pointer',
          fontSize: '1.25rem'
        }}
      >
        ×
      </button>
    </header>
  );
}

// Sidebar component
function CampfireSidebar({ sidebar, onNavigate, currentView }) {
  return (
    <aside style={{
      width: '240px',
      background: '#f9fafb',
      borderRight: '1px solid #e5e7eb',
      padding: '1rem',
      overflowY: 'auto'
    }}>
      {/* Quick Actions */}
      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#6b7280', marginBottom: '0.5rem' }}>
          Quick Actions
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
          <button
            onClick={() => onNavigate('create_thread')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.5rem',
              background: '#3b82f6',
              color: 'white',
              border: 'none',
              borderRadius: '0.375rem',
              cursor: 'pointer',
              fontSize: '0.875rem'
            }}
          >
            <span>✏️</span> Create Thread
          </button>
          <button
            onClick={() => onNavigate('dashboard')}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.5rem',
              padding: '0.5rem',
              background: currentView === 'dashboard' ? '#e5e7eb' : 'transparent',
              color: currentView === 'dashboard' ? '#1f2937' : '#6b7280',
              border: 'none',
              borderRadius: '0.375rem',
              cursor: 'pointer',
              fontSize: '0.875rem'
            }}
          >
            <span>🏠</span> Dashboard
          </button>
        </div>
      </div>

      {/* Categories */}
      <div style={{ marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#6b7280', marginBottom: '0.5rem' }}>
          Categories
        </h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
          {[
            { id: 'ai_ml', label: 'AI & ML', icon: '🤖' },
            { id: 'programming', label: 'Programming', icon: '💻' },
            { id: 'startup', label: 'Startup', icon: '🚀' },
            { id: 'community', label: 'Community', icon: '👥' },
            { id: 'tutorials', label: 'Tutorials', icon: '📚' }
          ].map(category => (
            <button
              key={category.id}
              onClick={() => onNavigate('category', category.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                padding: '0.5rem',
                background: 'transparent',
                color: '#6b7280',
                border: 'none',
                borderRadius: '0.375rem',
                cursor: 'pointer',
                fontSize: '0.875rem',
                textAlign: 'left'
              }}
            >
              <span>{category.icon}</span> {category.label}
            </button>
          ))}
        </div>
      </div>

      {/* Trending Topics */}
      {sidebar?.trending && (
        <div>
          <h3 style={{ fontSize: '0.875rem', fontWeight: '600', color: '#6b7280', marginBottom: '0.5rem' }}>
            Trending Now
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
            {sidebar.trending.slice(0, 5).map((topic, index) => (
              <div
                key={index}
                style={{
                  padding: '0.25rem 0.5rem',
                  background: '#fef3c7',
                  color: '#92400e',
                  borderRadius: '0.25rem',
                  fontSize: '0.75rem',
                  fontWeight: '500'
                }}
              >
                #{topic}
              </div>
            ))}
          </div>
        </div>
      )}
    </aside>
  );
}

// Main content component
function CampfireContent({ browserData, onNavigate, onCreateThread, onReply, currentView, currentTarget }) {
  if (!browserData) {
    return (
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        height: '100%',
        color: '#6b7280'
      }}>
        Welcome to Campfire Community! 🔥
      </div>
    );
  }

  const { content } = browserData;

  if (currentView === 'dashboard') {
    return <DashboardView content={content} onNavigate={onNavigate} />;
  } else if (currentView === 'thread') {
    return <ThreadView content={content} onReply={onReply} threadId={currentTarget} />;
  } else if (currentView === 'category') {
    return <CategoryView content={content} onNavigate={onNavigate} categoryId={currentTarget} />;
  } else if (currentView === 'search_results') {
    return <SearchResultsView content={content} onNavigate={onNavigate} />;
  } else if (currentView === 'create_thread') {
    return <CreateThreadView onCreateThread={onCreateThread} onNavigate={onNavigate} />;
  }

  return <div>Unknown view: {currentView}</div>;
}

// Dashboard view
function DashboardView({ content, onNavigate }) {
  return (
    <div style={{ padding: '1.5rem', overflowY: 'auto' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '1rem' }}>
        Community Dashboard
      </h2>

      {/* Recent Threads */}
      <div style={{ marginBottom: '2rem' }}>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '500', marginBottom: '1rem' }}>
          Recent Threads
        </h3>
        <div style={{ display: 'grid', gap: '1rem' }}>
          {content?.recent_threads?.map(thread => (
            <ThreadCard
              key={thread.id}
              thread={thread}
              onClick={() => onNavigate('thread', thread.id)}
            />
          ))}
        </div>
      </div>

      {/* Trending Discussions */}
      <div>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '500', marginBottom: '1rem' }}>
          Trending Discussions
        </h3>
        <div style={{ display: 'grid', gap: '1rem' }}>
          {content?.trending?.map(thread => (
            <ThreadCard
              key={thread.id}
              thread={thread}
              onClick={() => onNavigate('thread', thread.id)}
              showTrending={true}
            />
          ))}
        </div>
      </div>
    </div>
  );
}

// Thread card component
function ThreadCard({ thread, onClick, showTrending = false }) {
  return (
    <div
      onClick={onClick}
      style={{
        padding: '1rem',
        background: 'white',
        border: '1px solid #e5e7eb',
        borderRadius: '0.5rem',
        cursor: 'pointer',
        transition: 'all 0.2s',
        position: 'relative'
      }}
      onMouseEnter={(e) => {
        e.target.style.borderColor = '#3b82f6';
        e.target.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
      }}
      onMouseLeave={(e) => {
        e.target.style.borderColor = '#e5e7eb';
        e.target.style.boxShadow = 'none';
      }}
    >
      {showTrending && (
        <div style={{
          position: 'absolute',
          top: '0.5rem',
          right: '0.5rem',
          background: '#f59e0b',
          color: 'white',
          padding: '0.25rem 0.5rem',
          borderRadius: '0.25rem',
          fontSize: '0.75rem',
          fontWeight: '500'
        }}>
          🔥 Trending
        </div>
      )}

      <h4 style={{
        fontSize: '1rem',
        fontWeight: '500',
        marginBottom: '0.5rem',
        color: '#1f2937'
      }}>
        {thread.title}
      </h4>

      <p style={{
        fontSize: '0.875rem',
        color: '#6b7280',
        marginBottom: '0.75rem',
        lineHeight: '1.5'
      }}>
        {thread.summary || thread.preview}
      </p>

      <div style={{
        display: 'flex',
        alignItems: 'center',
        gap: '1rem',
        fontSize: '0.75rem',
        color: '#9ca3af'
      }}>
        <span>👤 {thread.author}</span>
        <span>💬 {thread.replies_count} replies</span>
        <span>📅 {new Date(thread.created_at).toLocaleDateString()}</span>
        {thread.category && (
          <span style={{
            background: '#e5e7eb',
            color: '#374151',
            padding: '0.125rem 0.5rem',
            borderRadius: '0.25rem'
          }}>
            {thread.category}
          </span>
        )}
      </div>
    </div>
  );
}

// Thread view (detailed view of a single thread)
function ThreadView({ content, onReply, threadId }) {
  const [replyContent, setReplyContent] = useState('');
  const [isReplying, setIsReplying] = useState(false);

  const handleReply = async () => {
    if (replyContent.trim()) {
      setIsReplying(true);
      try {
        await onReply(threadId, replyContent);
        setReplyContent('');
      } catch (error) {
        console.error('Reply failed:', error);
      } finally {
        setIsReplying(false);
      }
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      {/* Thread Content */}
      <div style={{ flex: 1, padding: '1.5rem', overflowY: 'auto' }}>
        {/* Thread Header */}
        <div style={{ marginBottom: '1.5rem' }}>
          <h1 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '0.5rem' }}>
            {content?.title}
          </h1>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '1rem',
            fontSize: '0.875rem',
            color: '#6b7280'
          }}>
            <span>👤 {content?.author}</span>
            <span>📅 {content?.created_at && new Date(content.created_at).toLocaleDateString()}</span>
            <span>💬 {content?.replies_count} replies</span>
          </div>
        </div>

        {/* Thread Content */}
        <div style={{
          background: '#f9fafb',
          padding: '1rem',
          borderRadius: '0.5rem',
          marginBottom: '1.5rem'
        }}>
          <p style={{ lineHeight: '1.6', color: '#374151' }}>
            {content?.content}
          </p>
        </div>

        {/* Replies */}
        <div>
          <h3 style={{ fontSize: '1.125rem', fontWeight: '500', marginBottom: '1rem' }}>
            Replies ({content?.replies_count || 0})
          </h3>
          {content?.replies?.map(reply => (
            <div
              key={reply.id}
              style={{
                padding: '1rem',
                background: 'white',
                border: '1px solid #e5e7eb',
                borderRadius: '0.5rem',
                marginBottom: '1rem'
              }}
            >
              <div style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                marginBottom: '0.5rem',
                fontSize: '0.875rem',
                color: '#6b7280'
              }}>
                <span>👤 {reply.author}</span>
                <span>📅 {new Date(reply.created_at).toLocaleDateString()}</span>
              </div>
              <p style={{ lineHeight: '1.5', color: '#374151' }}>
                {reply.content}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Reply Input */}
      <div style={{
        padding: '1rem 1.5rem',
        borderTop: '1px solid #e5e7eb',
        background: '#f9fafb'
      }}>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <textarea
            value={replyContent}
            onChange={(e) => setReplyContent(e.target.value)}
            placeholder="Write your reply..."
            style={{
              flex: 1,
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              resize: 'vertical',
              minHeight: '80px'
            }}
          />
          <button
            onClick={handleReply}
            disabled={!replyContent.trim() || isReplying}
            style={{
              padding: '0.75rem 1.5rem',
              background: replyContent.trim() ? '#3b82f6' : '#9ca3af',
              color: 'white',
              border: 'none',
              borderRadius: '0.5rem',
              cursor: replyContent.trim() ? 'pointer' : 'not-allowed',
              fontWeight: '500'
            }}
          >
            {isReplying ? '...' : 'Reply'}
          </button>
        </div>
      </div>
    </div>
  );
}

// Create thread view
function CreateThreadView({ onCreateThread, onNavigate }) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [category, setCategory] = useState('general');
  const [tags, setTags] = useState('');
  const [isCreating, setIsCreating] = useState(false);

  const handleCreate = async () => {
    if (title.trim() && content.trim()) {
      setIsCreating(true);
      try {
        await onCreateThread({
          title: title.trim(),
          content: content.trim(),
          category,
          tags: tags.split(',').map(tag => tag.trim()).filter(Boolean)
        });
        onNavigate('dashboard');
      } catch (error) {
        console.error('Thread creation failed:', error);
      } finally {
        setIsCreating(false);
      }
    }
  };

  return (
    <div style={{ padding: '1.5rem', height: '100%', overflowY: 'auto' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '1.5rem' }}>
        Create New Thread
      </h2>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '600px' }}>
        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.5rem' }}>
            Title
          </label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Enter thread title..."
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem'
            }}
          />
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.5rem' }}>
            Category
          </label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem'
            }}
          >
            <option value="general">General</option>
            <option value="ai_ml">AI & ML</option>
            <option value="programming">Programming</option>
            <option value="startup">Startup</option>
            <option value="tutorials">Tutorials</option>
            <option value="feedback">Feedback</option>
          </select>
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.5rem' }}>
            Tags (comma-separated)
          </label>
          <input
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            placeholder="react, javascript, tutorial..."
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem'
            }}
          />
        </div>

        <div>
          <label style={{ display: 'block', fontSize: '0.875rem', fontWeight: '500', marginBottom: '0.5rem' }}>
            Content
          </label>
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="Write your thread content..."
            style={{
              width: '100%',
              padding: '0.75rem',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              minHeight: '200px',
              resize: 'vertical'
            }}
          />
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button
            onClick={handleCreate}
            disabled={!title.trim() || !content.trim() || isCreating}
            style={{
              padding: '0.75rem 1.5rem',
              background: (title.trim() && content.trim()) ? '#3b82f6' : '#9ca3af',
              color: 'white',
              border: 'none',
              borderRadius: '0.5rem',
              cursor: (title.trim() && content.trim()) ? 'pointer' : 'not-allowed',
              fontWeight: '500'
            }}
          >
            {isCreating ? 'Creating...' : 'Create Thread'}
          </button>
          <button
            onClick={() => onNavigate('dashboard')}
            style={{
              padding: '0.75rem 1.5rem',
              background: 'transparent',
              color: '#6b7280',
              border: '1px solid #d1d5db',
              borderRadius: '0.5rem',
              cursor: 'pointer'
            }}
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  );
}

// Search results view
function SearchResultsView({ content, onNavigate }) {
  return (
    <div style={{ padding: '1.5rem', overflowY: 'auto' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '1rem' }}>
        Search Results for "{content?.query}"
      </h2>

      {content?.results?.length > 0 ? (
        <div style={{ display: 'grid', gap: '1rem' }}>
          {content.results.map(result => (
            <ThreadCard
              key={result.id}
              thread={result}
              onClick={() => onNavigate(result.type, result.id)}
            />
          ))}
        </div>
      ) : (
        <div style={{
          textAlign: 'center',
          padding: '3rem',
          color: '#6b7280'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🔍</div>
          <p>No results found for "{content?.query}"</p>
          <p style={{ fontSize: '0.875rem' }}>Try different keywords or browse categories</p>
        </div>
      )}

      {/* Search Suggestions */}
      {content?.suggestions?.related_searches && (
        <div style={{ marginTop: '2rem' }}>
          <h3 style={{ fontSize: '1.125rem', fontWeight: '500', marginBottom: '1rem' }}>
            Related Searches
          </h3>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {content.suggestions.related_searches.map((suggestion, index) => (
              <button
                key={index}
                onClick={() => onNavigate('search', null, suggestion)}
                style={{
                  padding: '0.5rem 1rem',
                  background: '#f3f4f6',
                  color: '#374151',
                  border: 'none',
                  borderRadius: '0.25rem',
                  cursor: 'pointer',
                  fontSize: '0.875rem'
                }}
              >
                {suggestion}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// Category view
function CategoryView({ content, onNavigate, categoryId }) {
  return (
    <div style={{ padding: '1.5rem', overflowY: 'auto' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: '600', marginBottom: '1rem' }}>
        {content?.category_name || categoryId} Category
      </h2>

      {content?.description && (
        <p style={{ color: '#6b7280', marginBottom: '1.5rem' }}>
          {content.description}
        </p>
      )}

      {content?.threads?.length > 0 ? (
        <div style={{ display: 'grid', gap: '1rem' }}>
          {content.threads.map(thread => (
            <ThreadCard
              key={thread.id}
              thread={thread}
              onClick={() => onNavigate('thread', thread.id)}
            />
          ))}
        </div>
      ) : (
        <div style={{
          textAlign: 'center',
          padding: '3rem',
          color: '#6b7280'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>📂</div>
          <p>No threads in this category yet</p>
          <button
            onClick={() => onNavigate('create_thread')}
            style={{
              marginTop: '1rem',
              padding: '0.75rem 1.5rem',
              background: '#3b82f6',
              color: 'white',
              border: 'none',
              borderRadius: '0.5rem',
              cursor: 'pointer'
            }}
          >
            Create the first thread
          </button>
        </div>
      )}
    </div>
  );
}
