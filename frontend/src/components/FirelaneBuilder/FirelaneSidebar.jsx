import React, { useState, useEffect } from 'react';
import './FirelaneSidebar.css';

const FirelaneSidebar = ({ 
  availablePlugins = {}, 
  categories = {}, 
  onPluginDrag, 
  searchQuery, 
  onSearchChange 
}) => {
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [expandedCategories, setExpandedCategories] = useState(new Set(['AI & ML', 'Utilities']));
  const [filteredPlugins, setFilteredPlugins] = useState({});

  useEffect(() => {
    // Filter plugins based on search query and category
    let filtered = { ...availablePlugins };
    
    // Apply search filter
    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      const searchFiltered = {};
      
      Object.entries(filtered).forEach(([pluginName, pluginInfo]) => {
        if (
          pluginName.toLowerCase().includes(query) ||
          pluginInfo.description?.toLowerCase().includes(query) ||
          pluginInfo.preferred_tasks?.some(task => task.toLowerCase().includes(query)) ||
          pluginInfo.category?.toLowerCase().includes(query)
        ) {
          searchFiltered[pluginName] = pluginInfo;
        }
      });
      
      filtered = searchFiltered;
    }

    // Apply category filter
    if (selectedCategory !== 'all') {
      const categoryFiltered = {};
      Object.entries(filtered).forEach(([pluginName, pluginInfo]) => {
        if (pluginInfo.category === selectedCategory) {
          categoryFiltered[pluginName] = pluginInfo;
        }
      });
      filtered = categoryFiltered;
    }

    setFilteredPlugins(filtered);
  }, [availablePlugins, searchQuery, selectedCategory]);

  const handleDragStart = (e, plugin) => {
    const pluginData = {
      name: plugin.name,
      ...plugin
    };
    
    e.dataTransfer.setData('application/json', JSON.stringify(pluginData));
    onPluginDrag?.(pluginData);
  };

  const toggleCategory = (category) => {
    const newExpanded = new Set(expandedCategories);
    if (newExpanded.has(category)) {
      newExpanded.delete(category);
    } else {
      newExpanded.add(category);
    }
    setExpandedCategories(newExpanded);
  };

  const getCategoryPlugins = (category) => {
    if (selectedCategory !== 'all') {
      return Object.entries(filteredPlugins);
    }
    
    const categoryPlugins = categories[category] || [];
    return categoryPlugins
      .map(pluginName => [pluginName, availablePlugins[pluginName]])
      .filter(([name, plugin]) => 
        Object.keys(filteredPlugins).includes(name)
      );
  };

  const getPluginStatusBadge = (plugin) => {
    if (!plugin.enabled) {
      return <span className="status-badge disabled">Disabled</span>;
    }
    
    if (plugin.tier_required === 'purchase') {
      return <span className="status-badge premium">Premium</span>;
    }
    
    if (plugin.tier_required === 'pro') {
      return <span className="status-badge pro">Pro</span>;
    }
    
    return <span className="status-badge enabled">Enabled</span>;
  };

  const sortedCategories = Object.keys(categories).sort();
  const totalPlugins = Object.keys(availablePlugins).length;
  const enabledPlugins = Object.values(availablePlugins).filter(p => p.enabled).length;

  return (
    <div className="firelane-sidebar">
      {/* Header */}
      <div className="sidebar-header">
        <h3>🧩 Plugin Library</h3>
        <div className="plugin-stats">
          <span className="stat-item">
            {enabledPlugins}/{totalPlugins} enabled
          </span>
        </div>
      </div>

      {/* Search */}
      <div className="search-section">
        <div className="search-input-wrapper">
          <input
            type="text"
            placeholder="Search plugins..."
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            className="search-input"
          />
          <span className="search-icon">🔍</span>
        </div>
      </div>

      {/* Category Filter */}
      <div className="category-filter">
        <select
          value={selectedCategory}
          onChange={(e) => setSelectedCategory(e.target.value)}
          className="category-select"
        >
          <option value="all">All Categories</option>
          {sortedCategories.map(category => (
            <option key={category} value={category}>
              {category} ({categories[category]?.length || 0})
            </option>
          ))}
        </select>
      </div>

      {/* Plugin List */}
      <div className="plugins-container">
        {selectedCategory === 'all' ? (
          // Grouped by category
          sortedCategories.map(category => {
            const categoryPlugins = getCategoryPlugins(category);
            if (categoryPlugins.length === 0) return null;

            return (
              <div key={category} className="category-group">
                <div 
                  className="category-header"
                  onClick={() => toggleCategory(category)}
                >
                  <span className="category-name">
                    {expandedCategories.has(category) ? '📂' : '📁'} {category}
                  </span>
                  <span className="category-count">
                    {categoryPlugins.length}
                  </span>
                </div>
                
                {expandedCategories.has(category) && (
                  <div className="category-plugins">
                    {categoryPlugins.map(([pluginName, plugin]) => (
                      <PluginCard
                        key={pluginName}
                        plugin={{ ...plugin, name: pluginName }}
                        onDragStart={handleDragStart}
                        statusBadge={getPluginStatusBadge(plugin)}
                      />
                    ))}
                  </div>
                )}
              </div>
            );
          })
        ) : (
          // Flat list for specific category
          <div className="plugins-list">
            {Object.entries(filteredPlugins).map(([pluginName, plugin]) => (
              <PluginCard
                key={pluginName}
                plugin={{ ...plugin, name: pluginName }}
                onDragStart={handleDragStart}
                statusBadge={getPluginStatusBadge(plugin)}
              />
            ))}
          </div>
        )}

        {Object.keys(filteredPlugins).length === 0 && (
          <div className="no-plugins">
            <p>No plugins found</p>
            {searchQuery && (
              <button
                className="btn btn-sm btn-secondary"
                onClick={() => onSearchChange('')}
              >
                Clear search
              </button>
            )}
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="sidebar-footer">
        <div className="quick-actions">
          <button className="btn btn-sm btn-secondary" title="Refresh plugins">
            🔄 Refresh
          </button>
          <button className="btn btn-sm btn-secondary" title="Plugin settings">
            ⚙️ Settings
          </button>
        </div>
      </div>
    </div>
  );
};

// Individual plugin card component
const PluginCard = ({ plugin, onDragStart, statusBadge }) => {
  const [isDragging, setIsDragging] = useState(false);

  const handleDragStart = (e) => {
    setIsDragging(true);
    onDragStart(e, plugin);
  };

  const handleDragEnd = () => {
    setIsDragging(false);
  };

  const getTasksPreview = (tasks) => {
    if (!tasks || tasks.length === 0) return '';
    return tasks.slice(0, 3).join(', ') + (tasks.length > 3 ? '...' : '');
  };

  return (
    <div
      className={`plugin-card ${!plugin.enabled ? 'disabled' : ''} ${isDragging ? 'dragging' : ''}`}
      draggable={plugin.enabled}
      onDragStart={handleDragStart}
      onDragEnd={handleDragEnd}
      title={plugin.description}
    >
      <div className="plugin-icon">
        {plugin.icon}
      </div>
      
      <div className="plugin-info">
        <div className="plugin-name">
          {plugin.name}
        </div>
        
        {plugin.preferred_tasks && plugin.preferred_tasks.length > 0 && (
          <div className="plugin-tasks">
            {getTasksPreview(plugin.preferred_tasks)}
          </div>
        )}
        
        <div className="plugin-bundle">
          {plugin.bundle?.replace('_pack', '') || 'core'}
        </div>
      </div>

      <div className="plugin-status">
        {statusBadge}
      </div>

      {!plugin.enabled && (
        <div className="plugin-overlay">
          <span className="overlay-text">
            {plugin.tier_required === 'purchase' ? 'Purchase Required' : 'Disabled'}
          </span>
        </div>
      )}
    </div>
  );
};

export default FirelaneSidebar;