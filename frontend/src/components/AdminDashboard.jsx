import React, { useState, useEffect } from 'react';
import { Button } from './Button';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Bar, Line, Pie } from 'react-chartjs-2';

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

const AdminDashboard = () => {
  const [usage, setUsage] = useState(null);
  const [plugins, setPlugins] = useState(null);
  const [logs, setLogs] = useState([]);
  const [health, setHealth] = useState(null);
  const [containerHealth, setContainerHealth] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('usage');
  const [alerts, setAlerts] = useState([]);

  // Monitor container health
  const checkContainerHealth = async () => {
    try {
      const response = await fetch('/api/admin/container-health');
      const data = await response.json();
      setContainerHealth(data);
      
      // Check for alerts
      const newAlerts = [];
      if (data.cpu_percent > 80) {
        newAlerts.push({
          type: 'warning',
          message: `⚠️ High CPU usage: ${data.cpu_percent}%`,
          suggestion: 'Consider using Fly plugin for heavy workloads'
        });
      }
      if (data.memory_percent > 85) {
        newAlerts.push({
          type: 'critical',
          message: `🔴 Critical memory usage: ${data.memory_percent}%`,
          suggestion: 'Container may crash. Launch additional container or use cloud plugins (Fly, AWS)'
        });
      }
      if (data.firelane_queue > 10) {
        newAlerts.push({
          type: 'warning',
          message: `📦 Firelane queue backing up: ${data.firelane_queue} tasks`,
          suggestion: 'Consider distributing tasks across multiple containers'
        });
      }
      setAlerts(newAlerts);
    } catch (error) {
      console.error('Failed to check container health:', error);
    }
  };

  // Fetch usage stats
  const fetchUsage = async () => {
    try {
      const response = await fetch('/api/admin/usage');
      const data = await response.json();
      setUsage(data);
    } catch (error) {
      console.error('Failed to fetch usage:', error);
    }
  };

  // Fetch plugin debug info
  const fetchPlugins = async () => {
    try {
      const response = await fetch('/api/debug/plugins');
      const data = await response.json();
      setPlugins(data);
    } catch (error) {
      console.error('Failed to fetch plugins:', error);
    }
  };

  // Fetch logs
  const fetchLogs = async (type = 'all') => {
    try {
      const token = localStorage.getItem('admin_token');
      const response = await fetch(`/api/logs?type=${type}`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      const data = await response.json();
      setLogs(data.logs || []);
    } catch (error) {
      console.error('Failed to fetch logs:', error);
    }
  };

  // Fetch health status
  const fetchHealth = async () => {
    try {
      const response = await fetch('/health');
      const data = await response.json();
      setHealth(data);
    } catch (error) {
      console.error('Failed to fetch health:', error);
    }
  };

  // Export data to CSV
  const exportToCSV = () => {
    if (!usage) return;
    
    const csvData = [
      ['Metric', 'Value'],
      ['Total Sessions', usage.total_sessions],
      ['Firelane Activations', usage.firelane_activations],
      ['Memory Size (KB)', Math.round(usage.memory_usage?.memory_size_kb || 0)],
      ...Object.entries(usage.plugins_used || {}).map(([plugin, count]) => [`Plugin: ${plugin}`, count]),
      ...Object.entries(usage.tier_breakdown || {}).map(([tier, count]) => [`Tier: ${tier}`, count])
    ];
    
    const csv = csvData.map(row => row.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `cat-chat-stats-${Date.now()}.csv`;
    a.click();
  };

  // Export data to JSON
  const exportToJSON = () => {
    const exportData = {
      usage,
      plugins,
      health,
      containerHealth,
      timestamp: new Date().toISOString()
    };
    
    const json = JSON.stringify(exportData, null, 2);
    const blob = new Blob([json], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `cat-chat-stats-${Date.now()}.json`;
    a.click();
  };

  useEffect(() => {
    if (activeTab === 'usage') fetchUsage();
    if (activeTab === 'plugins') fetchPlugins();
    if (activeTab === 'logs') fetchLogs();
    if (activeTab === 'health') fetchHealth();
    
    // Start container health monitoring
    checkContainerHealth();
    const healthInterval = setInterval(checkContainerHealth, 10000); // Check every 10 seconds
    
    return () => clearInterval(healthInterval);
  }, [activeTab]);

  // Prepare chart data for plugin usage
  const pluginChartData = usage ? {
    labels: Object.keys(usage.plugins_used || {}),
    datasets: [{
      label: 'Plugin Usage',
      data: Object.values(usage.plugins_used || {}),
      backgroundColor: [
        'rgba(255, 99, 132, 0.6)',
        'rgba(54, 162, 235, 0.6)',
        'rgba(255, 206, 86, 0.6)',
        'rgba(75, 192, 192, 0.6)',
        'rgba(153, 102, 255, 0.6)',
      ],
      borderColor: [
        'rgba(255, 99, 132, 1)',
        'rgba(54, 162, 235, 1)',
        'rgba(255, 206, 86, 1)',
        'rgba(75, 192, 192, 1)',
        'rgba(153, 102, 255, 1)',
      ],
      borderWidth: 1
    }]
  } : null;

  // Prepare chart data for tier breakdown
  const tierChartData = usage ? {
    labels: Object.keys(usage.tier_breakdown || {}),
    datasets: [{
      label: 'Users by Tier',
      data: Object.values(usage.tier_breakdown || {}),
      backgroundColor: [
        'rgba(255, 159, 64, 0.6)',
        'rgba(75, 192, 192, 0.6)',
        'rgba(54, 162, 235, 0.6)',
        'rgba(153, 102, 255, 0.6)'
      ],
      borderWidth: 1
    }]
  } : null;

  // Container health chart
  const containerChartData = containerHealth ? {
    labels: ['CPU %', 'Memory %', 'Disk %'],
    datasets: [{
      label: 'Resource Usage',
      data: [
        containerHealth.cpu_percent || 0,
        containerHealth.memory_percent || 0,
        containerHealth.disk_percent || 0
      ],
      backgroundColor: [
        containerHealth.cpu_percent > 80 ? 'rgba(255, 99, 132, 0.6)' : 'rgba(75, 192, 192, 0.6)',
        containerHealth.memory_percent > 85 ? 'rgba(255, 99, 132, 0.6)' : 'rgba(75, 192, 192, 0.6)',
        containerHealth.disk_percent > 90 ? 'rgba(255, 99, 132, 0.6)' : 'rgba(75, 192, 192, 0.6)'
      ],
      borderWidth: 1
    }]
  } : null;

  return (
    <div className="admin-dashboard p-4 bg-gray-900 text-white">
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-2xl font-bold">🔧 Admin Dashboard</h2>
        <div className="flex space-x-2">
          <Button onClick={exportToCSV} className="bg-green-600">
            📊 Export CSV
          </Button>
          <Button onClick={exportToJSON} className="bg-blue-600">
            📋 Export JSON
          </Button>
        </div>
      </div>

      {/* Alert Banner */}
      {alerts.length > 0 && (
        <div className="mb-4 space-y-2">
          {alerts.map((alert, idx) => (
            <div key={idx} className={`p-3 rounded ${
              alert.type === 'critical' ? 'bg-red-800' : 'bg-yellow-800'
            }`}>
              <div className="font-bold">{alert.message}</div>
              <div className="text-sm mt-1">{alert.suggestion}</div>
            </div>
          ))}
        </div>
      )}

      {/* Container Health Monitor */}
      {containerHealth && (
        <div className="mb-4 p-4 bg-gray-800 rounded">
          <h3 className="text-lg font-semibold mb-2">🖥️ Container Health</h3>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-sm">CPU</div>
              <div className={`text-2xl font-bold ${
                containerHealth.cpu_percent > 80 ? 'text-red-400' : 'text-green-400'
              }`}>
                {containerHealth.cpu_percent}%
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm">Memory</div>
              <div className={`text-2xl font-bold ${
                containerHealth.memory_percent > 85 ? 'text-red-400' : 'text-green-400'
              }`}>
                {containerHealth.memory_percent}%
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm">Firelane Queue</div>
              <div className={`text-2xl font-bold ${
                containerHealth.firelane_queue > 10 ? 'text-yellow-400' : 'text-green-400'
              }`}>
                {containerHealth.firelane_queue}
              </div>
            </div>
          </div>
          {containerChartData && (
            <div className="mt-4" style={{ height: '200px' }}>
              <Bar data={containerChartData} options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { display: false }
                }
              }} />
            </div>
          )}
        </div>
      )}
      
      {/* Tab Navigation */}
      <div className="flex space-x-2 mb-6">
        <Button 
          onClick={() => setActiveTab('usage')}
          className={activeTab === 'usage' ? 'bg-blue-600' : 'bg-gray-700'}
        >
          📊 Usage Stats
        </Button>
        <Button 
          onClick={() => setActiveTab('plugins')}
          className={activeTab === 'plugins' ? 'bg-blue-600' : 'bg-gray-700'}
        >
          🔌 Plugins
        </Button>
        <Button 
          onClick={() => setActiveTab('logs')}
          className={activeTab === 'logs' ? 'bg-blue-600' : 'bg-gray-700'}
        >
          📝 Logs
        </Button>
        <Button 
          onClick={() => setActiveTab('health')}
          className={activeTab === 'health' ? 'bg-blue-600' : 'bg-gray-700'}
        >
          💚 Health
        </Button>
      </div>

      {/* Usage Stats Tab with Charts */}
      {activeTab === 'usage' && usage && (
        <div className="space-y-4">
          <div className="grid grid-cols-3 gap-4">
            <div className="bg-gray-800 p-4 rounded">
              <h3 className="text-lg font-semibold mb-2">Total Sessions</h3>
              <p className="text-3xl">{usage.total_sessions}</p>
            </div>
            <div className="bg-gray-800 p-4 rounded">
              <h3 className="text-lg font-semibold mb-2">Firelane Activations</h3>
              <p className="text-3xl">{usage.firelane_activations}</p>
            </div>
            <div className="bg-gray-800 p-4 rounded">
              <h3 className="text-lg font-semibold mb-2">Memory Usage</h3>
              <p className="text-xl">{Math.round(usage.memory_usage?.memory_size_kb || 0)} KB</p>
            </div>
          </div>

          {/* Plugin Usage Chart */}
          {pluginChartData && (
            <div className="bg-gray-800 p-4 rounded">
              <h3 className="text-lg font-semibold mb-2">Plugin Usage</h3>
              <div style={{ height: '300px' }}>
                <Bar data={pluginChartData} options={{
                  responsive: true,
                  maintainAspectRatio: false
                }} />
              </div>
            </div>
          )}

          {/* Tier Breakdown Chart */}
          {tierChartData && (
            <div className="bg-gray-800 p-4 rounded">
              <h3 className="text-lg font-semibold mb-2">Tier Distribution</h3>
              <div style={{ height: '300px' }}>
                <Pie data={tierChartData} options={{
                  responsive: true,
                  maintainAspectRatio: false
                }} />
              </div>
            </div>
          )}
        </div>
      )}

      {/* Other tabs remain the same... */}
      {/* Plugins Tab */}
      {activeTab === 'plugins' && plugins && (
        <div className="space-y-4">
          <div className="bg-gray-800 p-4 rounded">
            <h3 className="text-lg font-semibold mb-2">Loaded Plugins ({plugins.loaded_plugins?.length || 0})</h3>
            <div className="grid grid-cols-3 gap-2 max-h-96 overflow-y-auto">
              {plugins.loaded_plugins?.map((plugin) => (
                <div key={plugin.name} className="bg-gray-700 p-2 rounded">
                  <div className="font-semibold">{plugin.name}</div>
                  <div className="text-xs">
                    {plugin.enabled ? '✅ Enabled' : '❌ Disabled'}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Logs Tab */}
      {activeTab === 'logs' && (
        <div className="space-y-4">
          <div className="flex space-x-2 mb-4">
            <Button onClick={() => fetchLogs('all')} className="bg-gray-700">
              All Logs
            </Button>
            <Button onClick={() => fetchLogs('plugin_crashes')} className="bg-gray-700">
              Plugin Crashes
            </Button>
            <Button onClick={() => fetchLogs('memory_fallback')} className="bg-gray-700">
              Memory Fallback
            </Button>
            <Button onClick={() => fetchLogs('tier_enforcement')} className="bg-gray-700">
              Tier Enforcement
            </Button>
          </div>
          <div className="bg-gray-800 p-4 rounded max-h-96 overflow-y-auto">
            <div className="space-y-1 text-xs font-mono">
              {logs.map((log, idx) => (
                <div key={idx} className="border-b border-gray-700 pb-1">
                  {log}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Health Tab */}
      {activeTab === 'health' && health && (
        <div className="space-y-4">
          <div className="bg-gray-800 p-4 rounded">
            <h3 className="text-lg font-semibold mb-2">System Health</h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="flex justify-between py-2 border-b border-gray-700">
                  <span>Flask:</span>
                  <span className={health.flask === 'running' ? 'text-green-400' : 'text-red-400'}>
                    {health.flask}
                  </span>
                </div>
                <div className="flex justify-between py-2 border-b border-gray-700">
                  <span>Memory Loaded:</span>
                  <span className={health.memory_loaded ? 'text-green-400' : 'text-red-400'}>
                    {health.memory_loaded ? 'Yes' : 'No'}
                  </span>
                </div>
                <div className="flex justify-between py-2 border-b border-gray-700">
                  <span>Plugin Count:</span>
                  <span>{health.plugin_count}</span>
                </div>
                <div className="flex justify-between py-2">
                  <span>Active Tier:</span>
                  <span className="font-bold uppercase">{health.active_tier}</span>
                </div>
              </div>
              <div>
                <h4 className="font-semibold mb-2">Components</h4>
                {Object.entries(health.components || {}).map(([component, status]) => (
                  <div key={component} className="flex justify-between py-1">
                    <span className="text-sm">{component}:</span>
                    <span className={status ? 'text-green-400' : 'text-red-400'}>
                      {status ? '✅' : '❌'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default AdminDashboard;
