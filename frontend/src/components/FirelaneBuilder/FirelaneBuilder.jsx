import React, { useState, useEffect } from 'react';
import FirelaneCanvas from './FirelaneCanvas';
import FirelaneSidebar from './FirelaneSidebar';
import FirelaneToolbar from './FirelaneToolbar';
import './FirelaneBuilder.css';

const FirelaneBuilder = () => {
  const [firelane, setFirelane] = useState(null);
  const [availablePlugins, setAvailablePlugins] = useState({});
  const [pluginCategories, setPluginCategories] = useState({});
  const [searchQuery, setSearchQuery] = useState('');
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [firelanes, setFirelanes] = useState([]);
  const [templates, setTemplates] = useState([]);
  const [executionResults, setExecutionResults] = useState(null);
  const [isExecuting, setIsExecuting] = useState(false);

  // Initialize Firelane Builder
  useEffect(() => {
    initializeBuilder();
  }, []);

  const initializeBuilder = async () => {
    try {
      setIsLoading(true);
      
      // Load plugins and categories
      const pluginsResponse = await fetch('/api/firelane/plugins');
      if (!pluginsResponse.ok) throw new Error('Failed to load plugins');
      const pluginsData = await pluginsResponse.json();
      
      setAvailablePlugins(pluginsData.plugins || {});
      setPluginCategories(pluginsData.categories || {});
      
      // Load existing firelanes
      await loadFirelanes();
      
      // Load templates
      await loadTemplates();
      
      // Create default empty firelane
      createNewFirelane();
      
    } catch (err) {
      console.error('Failed to initialize Firelane Builder:', err);
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const loadFirelanes = async () => {
    try {
      const response = await fetch('/api/firelane/firelanes');
      if (response.ok) {
        const data = await response.json();
        setFirelanes(data.firelanes || []);
      }
    } catch (err) {
      console.error('Failed to load firelanes:', err);
    }
  };

  const loadTemplates = async () => {
    try {
      const response = await fetch('/api/firelane/templates');
      if (response.ok) {
        const data = await response.json();
        setTemplates(data.templates || []);
      }
    } catch (err) {
      console.error('Failed to load templates:', err);
    }
  };

  const createNewFirelane = () => {
    const newFirelane = {
      id: null, // Will be assigned when saved
      name: 'Untitled Firelane',
      description: '',
      steps: [],
      triggers: [],
      metadata: {},
      status: 'draft'
    };
    setFirelane(newFirelane);
    setExecutionResults(null);
  };

  const saveFirelane = async (firelaneToSave = firelane) => {
    try {
      if (!firelaneToSave.name.trim()) {
        alert('Please enter a name for your Firelane');
        return false;
      }

      const url = firelaneToSave.id 
        ? `/api/firelane/firelanes/${firelaneToSave.id}`
        : '/api/firelane/firelanes';
      
      const method = firelaneToSave.id ? 'PUT' : 'POST';
      
      const response = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(firelaneToSave)
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.error || 'Failed to save Firelane');
      }

      const data = await response.json();
      
      if (!firelaneToSave.id) {
        // New firelane - update with returned ID
        const updatedFirelane = { ...firelaneToSave, id: data.firelane_id };
        setFirelane(updatedFirelane);
      }

      // Refresh firelanes list
      await loadFirelanes();
      
      return true;
    } catch (err) {
      console.error('Failed to save Firelane:', err);
      alert(`Error saving Firelane: ${err.message}`);
      return false;
    }
  };

  const loadFirelane = async (firelaneId) => {
    try {
      const response = await fetch(`/api/firelane/firelanes/${firelaneId}`);
      if (!response.ok) throw new Error('Failed to load Firelane');
      
      const data = await response.json();
      setFirelane(data.firelane);
      setExecutionResults(null);
    } catch (err) {
      console.error('Failed to load Firelane:', err);
      alert(`Error loading Firelane: ${err.message}`);
    }
  };

  const deleteFirelane = async (firelaneId) => {
    if (!confirm('Are you sure you want to delete this Firelane?')) return;

    try {
      const response = await fetch(`/api/firelane/firelanes/${firelaneId}`, {
        method: 'DELETE'
      });

      if (!response.ok) throw new Error('Failed to delete Firelane');

      // If we're deleting the current firelane, create a new one
      if (firelane?.id === firelaneId) {
        createNewFirelane();
      }

      await loadFirelanes();
    } catch (err) {
      console.error('Failed to delete Firelane:', err);
      alert(`Error deleting Firelane: ${err.message}`);
    }
  };

  const executeFirelane = async (inputs = {}) => {
    if (!firelane?.id) {
      alert('Please save the Firelane before executing');
      return;
    }

    try {
      setIsExecuting(true);
      setExecutionResults(null);

      const response = await fetch(`/api/firelane/firelanes/${firelane.id}/execute`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ inputs })
      });

      const data = await response.json();
      setExecutionResults(data);

      if (!data.success) {
        alert(`Execution failed: ${data.error}`);
      }
    } catch (err) {
      console.error('Execution failed:', err);
      alert(`Execution error: ${err.message}`);
      setExecutionResults({
        success: false,
        error: err.message
      });
    } finally {
      setIsExecuting(false);
    }
  };

  const validateFirelane = async () => {
    if (!firelane?.id) {
      alert('Please save the Firelane before validating');
      return;
    }

    try {
      const response = await fetch(`/api/firelane/firelanes/${firelane.id}/validate`, {
        method: 'POST'
      });

      const data = await response.json();
      
      if (data.success) {
        const validation = data.validation;
        let message = validation.valid 
          ? '✅ Firelane is valid!' 
          : '❌ Firelane has validation errors';

        if (validation.errors?.length > 0) {
          message += '\n\nErrors:\n' + validation.errors.join('\n');
        }

        if (validation.warnings?.length > 0) {
          message += '\n\nWarnings:\n' + validation.warnings.join('\n');
        }

        alert(message);
      }
    } catch (err) {
      console.error('Validation failed:', err);
      alert(`Validation error: ${err.message}`);
    }
  };

  const createFromTemplate = async (template) => {
    try {
      const templateName = template.name.toLowerCase().replace(' ', '_');
      const response = await fetch(`/api/firelane/templates/${templateName}/create`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          name: `${template.name} - ${new Date().toLocaleDateString()}`,
          description: template.description
        })
      });

      if (!response.ok) throw new Error('Failed to create from template');

      const data = await response.json();
      setFirelane(data.firelane);
      await loadFirelanes();
    } catch (err) {
      console.error('Failed to create from template:', err);
      alert(`Error creating from template: ${err.message}`);
    }
  };

  const handlePluginDrag = (plugin) => {
    // Plugin drag started - could show preview or hints
  };

  if (isLoading) {
    return (
      <div className="firelane-builder-loading">
        <div className="loading-spinner">🔄</div>
        <p>Loading Firelane Builder...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="firelane-builder-error">
        <h3>❌ Failed to load Firelane Builder</h3>
        <p>{error}</p>
        <button 
          className="btn btn-primary"
          onClick={initializeBuilder}
        >
          🔄 Retry
        </button>
      </div>
    );
  }

  return (
    <div className="firelane-builder">
      {/* Main Toolbar */}
      <FirelaneToolbar
        firelane={firelane}
        firelanes={firelanes}
        templates={templates}
        executionResults={executionResults}
        isExecuting={isExecuting}
        onFirelaneChange={setFirelane}
        onSave={saveFirelane}
        onLoad={loadFirelane}
        onDelete={deleteFirelane}
        onNew={createNewFirelane}
        onExecute={executeFirelane}
        onValidate={validateFirelane}
        onCreateFromTemplate={createFromTemplate}
      />

      {/* Main Content */}
      <div className="firelane-content">
        {/* Plugin Sidebar */}
        <FirelaneSidebar
          availablePlugins={availablePlugins}
          categories={pluginCategories}
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          onPluginDrag={handlePluginDrag}
        />

        {/* Canvas */}
        <FirelaneCanvas
          firelane={firelane}
          availablePlugins={availablePlugins}
          onFirelaneChange={setFirelane}
        />
      </div>

      {/* Execution Results Panel */}
      {executionResults && (
        <ExecutionResultsPanel
          results={executionResults}
          onClose={() => setExecutionResults(null)}
        />
      )}
    </div>
  );
};

// Execution Results Panel
const ExecutionResultsPanel = ({ results, onClose }) => {
  const [selectedStep, setSelectedStep] = useState(null);

  const stepResults = results.step_results || {};
  const stepIds = Object.keys(stepResults);

  return (
    <div className="execution-results-panel">
      <div className="panel-header">
        <h3>
          {results.success ? '✅' : '❌'} Execution Results
        </h3>
        <button className="btn-close" onClick={onClose}>✕</button>
      </div>

      <div className="panel-content">
        <div className="execution-summary">
          <div className="summary-item">
            <strong>Firelane:</strong> {results.firelane_name}
          </div>
          <div className="summary-item">
            <strong>Execution ID:</strong> {results.execution_id}
          </div>
          <div className="summary-item">
            <strong>Status:</strong> 
            <span className={`status ${results.success ? 'success' : 'error'}`}>
              {results.success ? 'Success' : 'Failed'}
            </span>
          </div>
          <div className="summary-item">
            <strong>Steps:</strong> {stepIds.length}
          </div>
        </div>

        {results.error && (
          <div className="error-section">
            <h4>❌ Error</h4>
            <pre className="error-text">{results.error}</pre>
          </div>
        )}

        <div className="steps-results">
          <h4>Step Results</h4>
          
          {stepIds.length === 0 ? (
            <p className="no-results">No step results available</p>
          ) : (
            <div className="steps-list">
              {stepIds.map(stepId => {
                const stepResult = stepResults[stepId];
                const isSelected = selectedStep === stepId;
                
                return (
                  <div key={stepId} className="step-result">
                    <div 
                      className={`step-result-header ${stepResult.success ? 'success' : 'error'}`}
                      onClick={() => setSelectedStep(isSelected ? null : stepId)}
                    >
                      <div className="step-info">
                        <span className="step-status">
                          {stepResult.success ? '✅' : '❌'}
                        </span>
                        <span className="step-id">{stepId}</span>
                        {stepResult.plugin && (
                          <span className="step-plugin">({stepResult.plugin})</span>
                        )}
                      </div>
                      <span className="expand-icon">
                        {isSelected ? '▼' : '▶'}
                      </span>
                    </div>
                    
                    {isSelected && (
                      <div className="step-result-details">
                        {stepResult.error ? (
                          <div className="error-details">
                            <strong>Error:</strong>
                            <pre>{stepResult.error}</pre>
                          </div>
                        ) : (
                          <div className="success-details">
                            <strong>Result:</strong>
                            <pre className="result-data">
                              {JSON.stringify(stepResult, null, 2)}
                            </pre>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default FirelaneBuilder;