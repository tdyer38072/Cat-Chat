import React from 'react';

export default function BrainDashboard() {
  return (
    <div className="p-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">🧠 Brain Dashboard</h3>
      
      <div className="space-y-4">
        {/* Memory Stats */}
        <div className="bg-gray-50 rounded-lg p-3">
          <h4 className="font-medium text-gray-800 mb-2">Memory Status</h4>
          <div className="space-y-2 text-sm text-gray-600">
            <div className="flex justify-between">
              <span>Total Memories:</span>
              <span className="font-medium">1,247</span>
            </div>
            <div className="flex justify-between">
              <span>Active Sessions:</span>
              <span className="font-medium">3</span>
            </div>
            <div className="flex justify-between">
              <span>Search Accuracy:</span>
              <span className="font-medium text-green-600">94%</span>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-gray-50 rounded-lg p-3">
          <h4 className="font-medium text-gray-800 mb-2">Quick Actions</h4>
          <div className="space-y-2">
            <button className="w-full btn btn-sm btn-outline text-left">
              🔍 Search Memories
            </button>
            <button className="w-full btn btn-sm btn-outline text-left">
              📊 View Analytics
            </button>
            <button className="w-full btn btn-sm btn-outline text-left">
              🧹 Optimize Memory
            </button>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-gray-50 rounded-lg p-3">
          <h4 className="font-medium text-gray-800 mb-2">Recent Activity</h4>
          <div className="space-y-2 text-sm text-gray-600">
            <div className="border-l-2 border-primary-200 pl-2">
              <div className="font-medium">Memory Consolidation</div>
              <div className="text-xs">2 minutes ago</div>
            </div>
            <div className="border-l-2 border-green-200 pl-2">
              <div className="font-medium">Context Prediction</div>
              <div className="text-xs">5 minutes ago</div>
            </div>
            <div className="border-l-2 border-blue-200 pl-2">
              <div className="font-medium">Pattern Recognition</div>
              <div className="text-xs">12 minutes ago</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}