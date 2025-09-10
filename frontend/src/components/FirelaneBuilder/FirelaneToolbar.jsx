import React, { useState } from 'react';
import './FirelaneToolbar.css';

const FirelaneToolbar = ({
  firelane,
  firelanes,
  templates,
  executionResults,
  isExecuting,
  onFirelaneChange,
  onSave,
  onLoad,
  onDelete,
  onNew,
  onExecute,
  onValidate,
  onCreateFromTemplate
}) => {
  const [showFirelanesList, setShowFirelanesList] = useState(false);
  const [showTemplatesList, setShowTemplatesList] = useState(false);
  const [showExecutionInputs, setShowExecutionInputs] = useState(false);
  const [executionInputs, setExecutionInputs] = useState('{}');

  const handleNameChange = (newName) => {
    onFirelaneChange({ ...firelane, name: newName });
  };

  const handleDescriptionChange = (newDescription) => {
    onFirelaneChange({ ...firelane, description: newDescription });
  };

  const handleExecuteWithInputs = () => {
    try {
      const inputs = JSON.parse(executionInputs);
      onExecute(inputs);
      setShowExecutionInputs(false);
    } catch (err) {
      alert('Invalid JSON in execution inputs');
    }
  };

  const handleExport = () => {
    if (!firelane?.id) {
      alert('Please save the Firelane before exporting');
      return;
    }

    const exportData = {
      ...firelane,
      exported_at: new Date().toISOString(),
      export_version: '1.0'
    };

    const dataStr = JSON.stringify(exportData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = `${firelane.name.replace(/[^a-z0-9]/gi, '_')}.json`;
    link.click();
    
    URL.revokeObjectURL(url);
  };

  const handleImport = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    
    input.onchange = (e) => {
      const file = e.target.files[0];
      if (!file) return;

      const reader = new FileReader();
      reader.onload = (event) => {
        try {
          const importedData = JSON.parse(event.target.result);
          
          // Create new firelane from imported data
          const newFirelane = {
            ...importedData,
            id: null, // Will be assigned when saved
            name: `${importedData.name} (Imported)`,
            created_at: Date.now(),
            updated_at: Date.now()
          };
          
          onFirelaneChange(newFirelane);
        } catch (err) {
          alert('Invalid Firelane file');
        }
      };
      reader.readAsText(file);
    };
    
    input.click();
  };

  return (
    <div className="firelane-toolbar">
      {/* Left Section - Firelane Info */}
      <div className="toolbar-section left">
        <div className="firelane-info">
          <input
            type="text"
            className="firelane-name-input"
            value={firelane?.name || ''}
            onChange={(e) => handleNameChange(e.target.value)}
            placeholder="Enter Firelane name..."
          />
          <input
            type="text"
            className="firelane-description-input"
            value={firelane?.description || ''}
            onChange={(e) => handleDescriptionChange(e.target.value)}
            placeholder="Description (optional)..."
          />
        </div>
      </div>

      {/* Center Section - Actions */}
      <div className="toolbar-section center">
        <div className="action-group">
          <button
            className="btn btn-primary"
            onClick={() => onSave()}
            disabled={!firelane?.name}
          >
            💾 Save
          </button>

          <div className="dropdown">
            <button
              className="btn btn-secondary dropdown-toggle"
              onClick={() => setShowFirelanesList(!showFirelanesList)}
            >
              📂 Load
            </button>
            {showFirelanesList && (
              <div className="dropdown-menu">
                <div className="dropdown-header">Recent Firelanes</div>
                {firelanes.length === 0 ? (
                  <div className="dropdown-item disabled">No Firelanes found</div>
                ) : (
                  firelanes.slice(0, 10).map(fl => (
                    <div
                      key={fl.id}
                      className="dropdown-item"
                      onClick={() => {
                        onLoad(fl.id);
                        setShowFirelanesList(false);
                      }}
                    >
                      <div className="firelane-item">
                        <div className="firelane-item-name">{fl.name}</div>
                        <div className="firelane-item-meta">
                          {fl.step_count} steps • {new Date(fl.updated_at * 1000).toLocaleDateString()}
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>

          <div className="dropdown">
            <button
              className="btn btn-success dropdown-toggle"
              onClick={() => setShowTemplatesList(!showTemplatesList)}
            >
              📋 Templates
            </button>
            {showTemplatesList && (
              <div className="dropdown-menu">
                <div className="dropdown-header">Firelane Templates</div>
                {templates.length === 0 ? (
                  <div className="dropdown-item disabled">No templates available</div>
                ) : (
                  templates.map(template => (
                    <div
                      key={template.name}
                      className="dropdown-item"
                      onClick={() => {
                        onCreateFromTemplate(template);
                        setShowTemplatesList(false);
                      }}
                    >
                      <div className="template-item">
                        <div className="template-item-name">{template.name}</div>
                        <div className="template-item-description">{template.description}</div>
                        <div className="template-item-category">{template.category}</div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>

          <button
            className="btn btn-secondary"
            onClick={onNew}
          >
            📄 New
          </button>
        </div>

        <div className="action-group">
          <button
            className="btn btn-warning"
            onClick={onValidate}
            disabled={!firelane?.id}
          >
            ✅ Validate
          </button>

          <div className="dropdown">
            <button
              className={`btn ${isExecuting ? 'btn-secondary' : 'btn-primary'} dropdown-toggle`}
              onClick={() => setShowExecutionInputs(!showExecutionInputs)}
              disabled={!firelane?.id || isExecuting}
            >
              {isExecuting ? '⏳ Running...' : '▶️ Execute'}
            </button>
            {showExecutionInputs && (
              <div className="dropdown-menu execution-inputs">
                <div className="dropdown-header">Execution Inputs</div>
                <textarea
                  className="execution-inputs-textarea"
                  value={executionInputs}
                  onChange={(e) => setExecutionInputs(e.target.value)}
                  placeholder='{"key": "value"}'
                  rows={4}
                />
                <div className="execution-actions">
                  <button
                    className="btn btn-sm btn-primary"
                    onClick={handleExecuteWithInputs}
                  >
                    Execute
                  </button>
                  <button
                    className="btn btn-sm btn-secondary"
                    onClick={() => onExecute({})}
                  >
                    Execute (No Inputs)
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Right Section - Status & Utils */}
      <div className="toolbar-section right">
        <div className="status-info">
          {firelane && (
            <>
              <span className="step-count">
                {firelane.steps?.length || 0} steps
              </span>
              <span className={`status-badge ${firelane.status || 'draft'}`}>
                {firelane.status || 'draft'}
              </span>
            </>
          )}
        </div>

        <div className="utility-buttons">
          <button
            className="btn btn-sm btn-secondary"
            onClick={handleExport}
            disabled={!firelane?.id}
            title="Export Firelane"
          >
            📤
          </button>

          <button
            className="btn btn-sm btn-secondary"
            onClick={handleImport}
            title="Import Firelane"
          >
            📥
          </button>

          {firelane?.id && (
            <button
              className="btn btn-sm btn-danger"
              onClick={() => onDelete(firelane.id)}
              title="Delete Firelane"
            >
              🗑️
            </button>
          )}
        </div>
      </div>

      {/* Execution Status */}
      {executionResults && (
        <div className={`execution-status ${executionResults.success ? 'success' : 'error'}`}>
          <span className="execution-icon">
            {executionResults.success ? '✅' : '❌'}
          </span>
          <span className="execution-text">
            {executionResults.success 
              ? `Execution completed successfully (${Object.keys(executionResults.step_results || {}).length} steps)`
              : `Execution failed: ${executionResults.error}`
            }
          </span>
        </div>
      )}
    </div>
  );
};

export default FirelaneToolbar;