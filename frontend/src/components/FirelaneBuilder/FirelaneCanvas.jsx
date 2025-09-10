import React, { useState, useEffect, useRef } from 'react';
import './FirelaneCanvas.css';

const FirelaneCanvas = ({ firelane, onFirelaneChange, availablePlugins = {} }) => {
  const canvasRef = useRef(null);
  const [draggedPlugin, setDraggedPlugin] = useState(null);
  const [selectedStep, setSelectedStep] = useState(null);
  const [connectionMode, setConnectionMode] = useState(false);
  const [connectionStart, setConnectionStart] = useState(null);
  const [zoom, setZoom] = useState(1);
  const [panOffset, setPanOffset] = useState({ x: 0, y: 0 });

  const steps = firelane?.steps || [];

  // Handle dropping plugin onto canvas
  const handleDrop = (e) => {
    e.preventDefault();
    
    if (!draggedPlugin) return;

    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    
    // Calculate position relative to canvas with zoom and pan
    const x = (e.clientX - rect.left - panOffset.x) / zoom;
    const y = (e.clientY - rect.top - panOffset.y) / zoom;

    const newStep = {
      id: `step_${Date.now()}`,
      plugin: draggedPlugin.name,
      name: `${draggedPlugin.name} Step`,
      inputs: {},
      outputs: {},
      position: { x: Math.max(0, x - 75), y: Math.max(0, y - 40) }, // Center on cursor
      connections: [],
      condition: null
    };

    const updatedFirelane = {
      ...firelane,
      steps: [...steps, newStep]
    };

    onFirelaneChange(updatedFirelane);
    setDraggedPlugin(null);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  // Handle step selection
  const handleStepClick = (step, e) => {
    e.stopPropagation();
    
    if (connectionMode) {
      if (!connectionStart) {
        setConnectionStart(step.id);
      } else if (connectionStart !== step.id) {
        // Create connection
        const updatedSteps = steps.map(s => {
          if (s.id === step.id) {
            return {
              ...s,
              connections: [...(s.connections || []), connectionStart]
            };
          }
          return s;
        });

        onFirelaneChange({
          ...firelane,
          steps: updatedSteps
        });

        setConnectionStart(null);
        setConnectionMode(false);
      }
    } else {
      setSelectedStep(step);
    }
  };

  // Handle step dragging
  const handleStepDrag = (stepId, newPosition) => {
    const updatedSteps = steps.map(step => 
      step.id === stepId 
        ? { ...step, position: newPosition }
        : step
    );

    onFirelaneChange({
      ...firelane,
      steps: updatedSteps
    });
  };

  // Delete step
  const deleteStep = (stepId) => {
    const updatedSteps = steps.filter(step => step.id !== stepId);
    // Remove connections to deleted step
    const cleanedSteps = updatedSteps.map(step => ({
      ...step,
      connections: (step.connections || []).filter(conn => conn !== stepId)
    }));

    onFirelaneChange({
      ...firelane,
      steps: cleanedSteps
    });

    if (selectedStep?.id === stepId) {
      setSelectedStep(null);
    }
  };

  // Get plugin info
  const getPluginInfo = (pluginName) => {
    return availablePlugins[pluginName] || {
      icon: '🔧',
      category: 'Unknown',
      tier_required: 'lite'
    };
  };

  // Calculate connection paths
  const getConnectionPath = (fromStep, toStep) => {
    const from = fromStep.position;
    const to = toStep.position;
    
    const fromX = from.x + 75; // Half of step width
    const fromY = from.y + 40; // Half of step height
    const toX = to.x + 75;
    const toY = to.y + 40;

    // Simple curved connection
    const midX = (fromX + toX) / 2;
    const midY1 = fromY + 30;
    const midY2 = toY - 30;

    return `M ${fromX} ${fromY} C ${midX} ${midY1}, ${midX} ${midY2}, ${toX} ${toY}`;
  };

  // Render connections
  const renderConnections = () => {
    const connections = [];
    
    steps.forEach(step => {
      (step.connections || []).forEach(connectionId => {
        const connectedStep = steps.find(s => s.id === connectionId);
        if (connectedStep) {
          connections.push(
            <path
              key={`${connectionId}-${step.id}`}
              d={getConnectionPath(connectedStep, step)}
              stroke="#3B82F6"
              strokeWidth="2"
              fill="none"
              markerEnd="url(#arrowhead)"
              className="connection-path"
            />
          );
        }
      });
    });

    return connections;
  };

  // Handle canvas click (deselect step)
  const handleCanvasClick = () => {
    setSelectedStep(null);
    if (connectionMode) {
      setConnectionMode(false);
      setConnectionStart(null);
    }
  };

  return (
    <div className="firelane-canvas-container">
      {/* Toolbar */}
      <div className="canvas-toolbar">
        <button
          className={`btn ${connectionMode ? 'btn-primary' : 'btn-secondary'}`}
          onClick={() => {
            setConnectionMode(!connectionMode);
            setConnectionStart(null);
          }}
        >
          🔗 {connectionMode ? 'Cancel Connection' : 'Connect Steps'}
        </button>
        
        <div className="zoom-controls">
          <button 
            className="btn btn-sm"
            onClick={() => setZoom(Math.max(0.5, zoom - 0.1))}
          >
            🔍−
          </button>
          <span className="zoom-level">{Math.round(zoom * 100)}%</span>
          <button 
            className="btn btn-sm"
            onClick={() => setZoom(Math.min(2, zoom + 0.1))}
          >
            🔍+
          </button>
        </div>

        <button
          className="btn btn-success"
          onClick={() => {
            // Auto-arrange steps
            const arrangedSteps = steps.map((step, index) => ({
              ...step,
              position: { 
                x: 50 + (index % 4) * 200, 
                y: 50 + Math.floor(index / 4) * 150 
              }
            }));
            onFirelaneChange({ ...firelane, steps: arrangedSteps });
          }}
        >
          📐 Auto Arrange
        </button>
      </div>

      {/* Canvas */}
      <div 
        className="firelane-canvas"
        ref={canvasRef}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onClick={handleCanvasClick}
        style={{
          transform: `scale(${zoom}) translate(${panOffset.x}px, ${panOffset.y}px)`
        }}
      >
        {/* SVG for connections */}
        <svg className="connections-svg">
          <defs>
            <marker
              id="arrowhead"
              markerWidth="10"
              markerHeight="7"
              refX="9"
              refY="3.5"
              orient="auto"
            >
              <polygon
                points="0 0, 10 3.5, 0 7"
                fill="#3B82F6"
              />
            </marker>
          </defs>
          {renderConnections()}
        </svg>

        {/* Steps */}
        {steps.map(step => (
          <FirelaneStep
            key={step.id}
            step={step}
            pluginInfo={getPluginInfo(step.plugin)}
            isSelected={selectedStep?.id === step.id}
            isConnectionStart={connectionStart === step.id}
            onClick={(e) => handleStepClick(step, e)}
            onDrag={(newPosition) => handleStepDrag(step.id, newPosition)}
            onDelete={() => deleteStep(step.id)}
          />
        ))}

        {/* Drop zone hint */}
        {draggedPlugin && (
          <div className="drop-zone-hint">
            Drop {draggedPlugin.name} here to add to workflow
          </div>
        )}
      </div>

      {/* Step Properties Panel */}
      {selectedStep && (
        <StepPropertiesPanel
          step={selectedStep}
          pluginInfo={getPluginInfo(selectedStep.plugin)}
          onStepUpdate={(updatedStep) => {
            const updatedSteps = steps.map(s => 
              s.id === selectedStep.id ? updatedStep : s
            );
            onFirelaneChange({ ...firelane, steps: updatedSteps });
            setSelectedStep(updatedStep);
          }}
          onClose={() => setSelectedStep(null)}
        />
      )}
    </div>
  );
};

// Individual step component
const FirelaneStep = ({ 
  step, 
  pluginInfo, 
  isSelected, 
  isConnectionStart,
  onClick, 
  onDrag, 
  onDelete 
}) => {
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });

  const handleMouseDown = (e) => {
    setIsDragging(true);
    setDragStart({
      x: e.clientX - step.position.x,
      y: e.clientY - step.position.y
    });
  };

  const handleMouseMove = (e) => {
    if (isDragging) {
      const newPosition = {
        x: e.clientX - dragStart.x,
        y: e.clientY - dragStart.y
      };
      onDrag(newPosition);
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  useEffect(() => {
    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging]);

  return (
    <div
      className={`firelane-step ${isSelected ? 'selected' : ''} ${isConnectionStart ? 'connection-start' : ''}`}
      style={{
        left: step.position.x,
        top: step.position.y,
        cursor: isDragging ? 'grabbing' : 'grab'
      }}
      onClick={onClick}
      onMouseDown={handleMouseDown}
    >
      <div className="step-header">
        <span className="step-icon">{pluginInfo.icon}</span>
        <span className="step-name">{step.name}</span>
        <button
          className="step-delete"
          onClick={(e) => {
            e.stopPropagation();
            onDelete();
          }}
        >
          ✕
        </button>
      </div>
      
      <div className="step-plugin">
        {step.plugin}
      </div>

      {pluginInfo.tier_required !== 'lite' && (
        <div className="step-tier-badge">
          {pluginInfo.tier_required}
        </div>
      )}

      {/* Connection points */}
      <div className="connection-point input" />
      <div className="connection-point output" />
    </div>
  );
};

// Step properties panel
const StepPropertiesPanel = ({ step, pluginInfo, onStepUpdate, onClose }) => {
  const [stepData, setStepData] = useState(step);

  const handleInputChange = (field, value) => {
    const updatedStep = { ...stepData, [field]: value };
    setStepData(updatedStep);
    onStepUpdate(updatedStep);
  };

  const handleInputsChange = (inputName, value) => {
    const updatedInputs = { ...stepData.inputs, [inputName]: value };
    const updatedStep = { ...stepData, inputs: updatedInputs };
    setStepData(updatedStep);
    onStepUpdate(updatedStep);
  };

  return (
    <div className="step-properties-panel">
      <div className="panel-header">
        <h3>
          {pluginInfo.icon} Step Properties
        </h3>
        <button className="btn-close" onClick={onClose}>✕</button>
      </div>

      <div className="panel-content">
        <div className="form-group">
          <label>Step Name</label>
          <input
            type="text"
            value={stepData.name}
            onChange={(e) => handleInputChange('name', e.target.value)}
            className="form-control"
          />
        </div>

        <div className="form-group">
          <label>Plugin</label>
          <div className="plugin-info">
            {pluginInfo.icon} {stepData.plugin}
            <span className="plugin-category">({pluginInfo.category})</span>
          </div>
        </div>

        <div className="form-group">
          <label>Description</label>
          <p className="plugin-description">
            {pluginInfo.description}
          </p>
        </div>

        {/* Plugin Inputs */}
        <div className="form-section">
          <h4>Inputs</h4>
          {pluginInfo.inputs?.map(input => (
            <div key={input.name} className="form-group">
              <label>
                {input.name}
                {input.required && <span className="required">*</span>}
              </label>
              
              {input.type === 'select' ? (
                <select
                  value={stepData.inputs[input.name] || input.default || ''}
                  onChange={(e) => handleInputsChange(input.name, e.target.value)}
                  className="form-control"
                  required={input.required}
                >
                  <option value="">Select {input.name}</option>
                  {input.options?.map(option => (
                    <option key={option} value={option}>{option}</option>
                  ))}
                </select>
              ) : input.type === 'textarea' ? (
                <textarea
                  value={stepData.inputs[input.name] || input.default || ''}
                  onChange={(e) => handleInputsChange(input.name, e.target.value)}
                  className="form-control"
                  rows={3}
                  required={input.required}
                />
              ) : (
                <input
                  type={input.type}
                  value={stepData.inputs[input.name] || input.default || ''}
                  onChange={(e) => handleInputsChange(input.name, e.target.value)}
                  className="form-control"
                  required={input.required}
                />
              )}
            </div>
          ))}
          
          {(!pluginInfo.inputs || pluginInfo.inputs.length === 0) && (
            <p className="text-muted">No configuration required for this plugin.</p>
          )}
        </div>

        {/* Position */}
        <div className="form-section">
          <h4>Position</h4>
          <div className="position-inputs">
            <div className="form-group">
              <label>X</label>
              <input
                type="number"
                value={stepData.position.x}
                onChange={(e) => handleInputChange('position', { 
                  ...stepData.position, 
                  x: parseInt(e.target.value) 
                })}
                className="form-control"
              />
            </div>
            <div className="form-group">
              <label>Y</label>
              <input
                type="number"
                value={stepData.position.y}
                onChange={(e) => handleInputChange('position', { 
                  ...stepData.position, 
                  y: parseInt(e.target.value) 
                })}
                className="form-control"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FirelaneCanvas;