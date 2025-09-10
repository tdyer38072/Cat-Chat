import { useState, useCallback } from 'react';

/**
 * Code Execution Hook for CAT CHAT
 * Provides secure code execution capabilities for development assistant features
 */
export default function useCodeExecution(user_id = 'default', persona_id = 'default') {
  const [isExecuting, setIsExecuting] = useState(false);
  const [executionHistory, setExecutionHistory] = useState([]);
  const [supportedLanguages, setSupportedLanguages] = useState([]);
  const [codeSettings, setCodeSettings] = useState({
    allow_unsafe: false,
    timeout: 30,
    validate_before_execute: true
  });

  // Execute code
  const executeCode = useCallback(async (code, language, options = {}) => {
    if (!code.trim()) {
      throw new Error('Code cannot be empty');
    }

    setIsExecuting(true);

    try {
      const response = await fetch('/api/code/execute', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code: code,
          language: language.toLowerCase(),
          user_id: user_id,
          persona_id: persona_id,
          session_id: options.session_id || `code_session_${Date.now()}`,
          allow_unsafe: codeSettings.allow_unsafe || options.allow_unsafe || false,
          ...options
        })
      });

      const result = await response.json();

      if (result.success) {
        // Add to execution history
        const executionRecord = {
          id: result.execution_id,
          timestamp: result.timestamp,
          language: result.language,
          code: code,
          output: result.output,
          error: result.error,
          return_code: result.return_code,
          execution_time: result.execution_time,
          success: result.success
        };

        setExecutionHistory(prev => [executionRecord, ...prev].slice(0, 50)); // Keep last 50
        return result;
      } else {
        throw new Error(result.error || 'Code execution failed');
      }
    } catch (err) {
      console.error('Code execution error:', err);
      throw err;
    } finally {
      setIsExecuting(false);
    }
  }, [user_id, persona_id, codeSettings.allow_unsafe]);

  // Validate code without executing
  const validateCode = useCallback(async (code, language) => {
    try {
      const response = await fetch('/api/code/validate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          code: code,
          language: language.toLowerCase()
        })
      });

      const result = await response.json();
      return result;
    } catch (err) {
      console.error('Code validation error:', err);
      return { success: false, error: err.message };
    }
  }, []);

  // Get supported languages
  const getSupportedLanguages = useCallback(async () => {
    try {
      const response = await fetch('/api/code/languages');
      const data = await response.json();
      
      if (data.success) {
        setSupportedLanguages(Object.values(data.languages));
        return data.languages;
      }
      return {};
    } catch (err) {
      console.error('Failed to get supported languages:', err);
      return {};
    }
  }, []);

  // Check code execution system health
  const checkCodeHealth = useCallback(async () => {
    try {
      const response = await fetch('/api/code/health');
      const data = await response.json();
      return data;
    } catch (err) {
      console.error('Code health check failed:', err);
      return { status: 'error', error: err.message };
    }
  }, []);

  // Execute Python code (convenience method)
  const executePython = useCallback(async (code, options = {}) => {
    return executeCode(code, 'python', options);
  }, [executeCode]);

  // Execute JavaScript code (convenience method)
  const executeJavaScript = useCallback(async (code, options = {}) => {
    return executeCode(code, 'javascript', options);
  }, [executeCode]);

  // Execute Bash script (convenience method)
  const executeBash = useCallback(async (code, options = {}) => {
    return executeCode(code, 'bash', options);
  }, [executeCode]);

  // Execute PowerShell script (convenience method)
  const executePowerShell = useCallback(async (code, options = {}) => {
    return executeCode(code, 'powershell', options);
  }, [executeCode]);

  // Clear execution history
  const clearHistory = useCallback(() => {
    setExecutionHistory([]);
  }, []);

  // Get execution statistics
  const getExecutionStats = useCallback(() => {
    if (executionHistory.length === 0) {
      return {
        totalExecutions: 0,
        successRate: 0,
        averageExecutionTime: 0,
        languageDistribution: {}
      };
    }

    const successCount = executionHistory.filter(exec => exec.success).length;
    const totalTime = executionHistory.reduce((sum, exec) => sum + exec.execution_time, 0);
    const languageDistribution = {};

    executionHistory.forEach(exec => {
      languageDistribution[exec.language] = (languageDistribution[exec.language] || 0) + 1;
    });

    return {
      totalExecutions: executionHistory.length,
      successRate: successCount / executionHistory.length,
      averageExecutionTime: totalTime / executionHistory.length,
      languageDistribution: languageDistribution
    };
  }, [executionHistory]);

  // Format execution result for display
  const formatExecutionResult = useCallback((result) => {
    if (!result) return null;

    return {
      success: result.success,
      output: result.output?.trim() || '',
      error: result.error?.trim() || '',
      executionTime: `${(result.execution_time || 0).toFixed(3)}s`,
      language: result.language,
      returnCode: result.return_code,
      timestamp: new Date(result.timestamp).toLocaleString()
    };
  }, []);

  // Detect code language from content (basic heuristics)
  const detectLanguage = useCallback((code) => {
    const trimmedCode = code.trim().toLowerCase();
    
    // Python patterns
    if (trimmedCode.includes('def ') || 
        trimmedCode.includes('import ') || 
        trimmedCode.includes('print(') ||
        trimmedCode.includes('if __name__')) {
      return 'python';
    }
    
    // JavaScript patterns
    if (trimmedCode.includes('function ') ||
        trimmedCode.includes('const ') ||
        trimmedCode.includes('console.log') ||
        trimmedCode.includes('=>')) {
      return 'javascript';
    }
    
    // Bash patterns
    if (trimmedCode.startsWith('#!/bin/bash') ||
        trimmedCode.includes('echo ') ||
        trimmedCode.includes('$')) {
      return 'bash';
    }
    
    // PowerShell patterns
    if (trimmedCode.includes('Write-Output') ||
        trimmedCode.includes('Get-') ||
        trimmedCode.includes('Set-')) {
      return 'powershell';
    }
    
    return 'python'; // Default to Python
  }, []);

  return {
    // State
    isExecuting,
    executionHistory,
    supportedLanguages,
    codeSettings,
    
    // Core methods
    executeCode,
    validateCode,
    
    // Convenience methods
    executePython,
    executeJavaScript,
    executeBash,
    executePowerShell,
    
    // Utilities
    getSupportedLanguages,
    checkCodeHealth,
    clearHistory,
    getExecutionStats,
    formatExecutionResult,
    detectLanguage,
    setCodeSettings,
    
    // Computed properties
    stats: getExecutionStats()
  };
}
