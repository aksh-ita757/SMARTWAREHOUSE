import React from 'react';
import { Package, TrendingUp, TrendingDown, Activity, Users, UserPlus } from 'lucide-react';

function Dashboard({ warehouseStats, threadStatus, statistics }) {
  const utilizationColor = () => {
    if (warehouseStats.utilization >= 90) return 'text-red-600';
    if (warehouseStats.utilization >= 70) return 'text-yellow-600';
    return 'text-green-600';
  };

  const StatCard = ({ icon: Icon, title, value, subtitle, color }) => (
    <div className="bg-white rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow duration-300">
      <div className="flex items-center justify-between mb-4">
        <div className={`p-3 rounded-lg ${color}`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
      <h3 className="text-gray-600 text-sm font-medium mb-1">{title}</h3>
      <p className="text-3xl font-bold text-gray-800 mb-1">{value}</p>
      {subtitle && <p className="text-sm text-gray-500">{subtitle}</p>}
    </div>
  );

  return (
    <div className="mb-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <StatCard
          icon={Package}
          title="Current Stock"
          value={warehouseStats.current_stock}
          subtitle={`Capacity: ${warehouseStats.capacity}`}
          color="bg-gradient-to-br from-blue-500 to-blue-600"
        />
        
        <StatCard
          icon={Activity}
          title="Utilization"
          value={`${warehouseStats.utilization.toFixed(1)}%`}
          subtitle={`${warehouseStats.available_space} slots available`}
          color="bg-gradient-to-br from-purple-500 to-purple-600"
        />
        
        <StatCard
          icon={TrendingUp}
          title="Total Added"
          value={statistics.total_added || 0}
          subtitle="Items received"
          color="bg-gradient-to-br from-green-500 to-green-600"
        />
        
        <StatCard
          icon={TrendingDown}
          title="Total Removed"
          value={statistics.total_removed || 0}
          subtitle="Items dispatched"
          color="bg-gradient-to-br from-red-500 to-red-600"
        />
      </div>

      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Warehouse Capacity</h3>
        <div className="relative">
          <div className="w-full bg-gray-200 rounded-full h-8 overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                warehouseStats.utilization >= 90
                  ? 'bg-gradient-to-r from-red-500 to-red-600'
                  : warehouseStats.utilization >= 70
                  ? 'bg-gradient-to-r from-yellow-500 to-yellow-600'
                  : 'bg-gradient-to-r from-green-500 to-green-600'
              }`}
              style={{ width: `${warehouseStats.utilization}%` }}
            >
              <div className="h-full w-full bg-white opacity-20 animate-pulse"></div>
            </div>
          </div>
          <div className="flex justify-between mt-2 text-sm font-medium text-gray-600">
            <span>0</span>
            <span className={utilizationColor()}>
              {warehouseStats.current_stock} / {warehouseStats.capacity}
            </span>
            <span>{warehouseStats.capacity}</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 bg-green-100 rounded-lg">
              <Users className="w-5 h-5 text-green-600" />
            </div>
            <h3 className="text-lg font-bold text-gray-800">Active Producers</h3>
          </div>
          <p className="text-4xl font-bold text-gray-800 mb-2">{threadStatus.producers}</p>
          <p className="text-sm text-gray-500">
            Suppliers adding inventory
          </p>
        </div>

        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex items-center gap-3 mb-4">
            <div className="p-2 bg-blue-100 rounded-lg">
              <UserPlus className="w-5 h-5 text-blue-600" />
            </div>
            <h3 className="text-lg font-bold text-gray-800">Active Consumers</h3>
          </div>
          <p className="text-4xl font-bold text-gray-800 mb-2">{threadStatus.consumers}</p>
          <p className="text-sm text-gray-500">
            Customers placing orders
          </p>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;