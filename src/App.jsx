import React, { useState, useEffect } from 'react';
import { io } from 'socket.io-client';
import axios from 'axios';
import Dashboard from './components/Dashboard';
import InventoryDisplay from './components/InventoryDisplay';
import ControlPanel from './components/ControlPanel';
import LogViewer from './components/LogViewer';
import Alerts from './components/Alerts';
import { Package, TrendingUp, TrendingDown, Activity } from 'lucide-react';

// In production Flask serves this app, so the API lives on the same origin ('').
// For local development `npm start` proxies /api and /socket.io to Flask (see package.json).
// Set REACT_APP_API_URL only if the backend is hosted on a different domain.
const API_URL = process.env.REACT_APP_API_URL || '';
const socket = io(API_URL || undefined);

function App() {
  const [warehouseStats, setWarehouseStats] = useState({
    current_stock: 0,
    capacity: 50,
    available_space: 50,
    utilization: 0
  });
  
  const [inventory, setInventory] = useState([]);
  const [logs, setLogs] = useState([]);
  const [threadStatus, setThreadStatus] = useState({
    producers: 0,
    consumers: 0,
    producer_ids: [],
    consumer_ids: []
  });
  
  const [simulationRunning, setSimulationRunning] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [statistics, setStatistics] = useState({
    total_added: 0,
    total_removed: 0,
    total_transactions: 0
  });

  useEffect(() => {
    fetchStatus();
    fetchInventory();
    fetchLogs();
    fetchStatistics();

    socket.on('connect', () => {
      console.log('Connected to warehouse system');
    });

    socket.on('item_added', (data) => {
      setInventory(prev => [...prev, data.item]);
      setWarehouseStats(data.stats);
      addAlert('success', `Item ${data.item.id} added by ${data.producer}`);
      fetchLogs();
      fetchStatistics();
      
      if (data.stats.current_stock >= data.stats.capacity * 0.9) {
        addAlert('warning', 'Warehouse is 90% full!');
      }
    });

    socket.on('item_removed', (data) => {
      setInventory(prev => prev.filter(item => item.id !== data.item.id));
      setWarehouseStats(data.stats);
      addAlert('info', `Item ${data.item.id} removed by ${data.consumer}`);
      fetchLogs();
      fetchStatistics();
      
      if (data.stats.current_stock <= data.stats.capacity * 0.1) {
        addAlert('warning', 'Warehouse is running low!');
      }
    });

    socket.on('simulation_started', () => {
      setSimulationRunning(true);
      addAlert('success', 'Simulation started');
      fetchStatus();
    });

    socket.on('simulation_stopped', () => {
      setSimulationRunning(false);
      addAlert('info', 'Simulation stopped');
      fetchStatus();
    });

    socket.on('simulation_paused', () => {
      addAlert('info', 'Simulation paused');
    });

    socket.on('simulation_resumed', () => {
      addAlert('success', 'Simulation resumed');
    });

    return () => {
      socket.off('connect');
      socket.off('item_added');
      socket.off('item_removed');
      socket.off('simulation_started');
      socket.off('simulation_stopped');
      socket.off('simulation_paused');
      socket.off('simulation_resumed');
    };
  }, []);

  const fetchStatus = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/status`);
      setWarehouseStats(response.data.warehouse);
      setThreadStatus(response.data.threads);
      setSimulationRunning(response.data.simulation_running);
    } catch (error) {
      console.error('Error fetching status:', error);
    }
  };

  const fetchInventory = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/inventory`);
      setInventory(response.data.items);
    } catch (error) {
      console.error('Error fetching inventory:', error);
    }
  };

  const fetchLogs = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/logs?limit=50`);
      setLogs(response.data.logs);
    } catch (error) {
      console.error('Error fetching logs:', error);
    }
  };

  const fetchStatistics = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/statistics`);
      setStatistics(response.data);
    } catch (error) {
      console.error('Error fetching statistics:', error);
    }
  };

  const addAlert = (type, message) => {
    const id = Date.now();
    setAlerts(prev => [...prev, { id, type, message }]);
    setTimeout(() => {
      setAlerts(prev => prev.filter(alert => alert.id !== id));
    }, 5000);
  };

  const startSimulation = async (config) => {
    try {
      await axios.post(`${API_URL}/api/simulation/start`, config);
    } catch (error) {
      addAlert('error', error.response?.data?.error || 'Failed to start simulation');
    }
  };

  const stopSimulation = async () => {
    try {
      await axios.post(`${API_URL}/api/simulation/stop`);
    } catch (error) {
      addAlert('error', 'Failed to stop simulation');
    }
  };

  const pauseSimulation = async () => {
    try {
      await axios.post(`${API_URL}/api/simulation/pause`);
    } catch (error) {
      addAlert('error', 'Failed to pause simulation');
    }
  };

  const resumeSimulation = async () => {
    try {
      await axios.post(`${API_URL}/api/simulation/resume`);
    } catch (error) {
      addAlert('error', 'Failed to resume simulation');
    }
  };

  const addProducer = async (rate) => {
    try {
      await axios.post(`${API_URL}/api/threads/add_producer`, { rate });
      fetchStatus();
    } catch (error) {
      addAlert('error', 'Failed to add producer');
    }
  };

  const addConsumer = async (rate) => {
    try {
      await axios.post(`${API_URL}/api/threads/add_consumer`, { rate });
      fetchStatus();
    } catch (error) {
      addAlert('error', 'Failed to add consumer');
    }
  };

  const removeProducer = async () => {
    try {
      await axios.post(`${API_URL}/api/threads/remove_producer`);
      fetchStatus();
    } catch (error) {
      addAlert('error', error.response?.data?.error || 'Failed to remove producer');
    }
  };

  const removeConsumer = async () => {
    try {
      await axios.post(`${API_URL}/api/threads/remove_consumer`);
      fetchStatus();
    } catch (error) {
      addAlert('error', error.response?.data?.error || 'Failed to remove consumer');
    }
  };

  const setThreadRate = async (type, rate) => {
    try {
      await axios.post(`${API_URL}/api/threads/set_rate`, { type, rate });
    } catch (error) {
      addAlert('error', 'Failed to update rate');
    }
  };

  const clearLogs = async () => {
    try {
      await axios.post(`${API_URL}/api/logs/clear`);
      fetchLogs();
      fetchStatistics();
      addAlert('success', 'Logs cleared successfully');
    } catch (error) {
      addAlert('error', 'Failed to clear logs');
    }
  };

  return (
    <div className="min-h-screen p-6">
      <div className="max-w-7xl mx-auto">
        <header className="mb-8">
          <div className="bg-white rounded-2xl shadow-2xl p-6">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="bg-gradient-to-br from-indigo-500 to-purple-600 p-4 rounded-xl">
                  <Package className="w-8 h-8 text-white" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-gray-800">SmartWarehouse</h1>
                  <p className="text-gray-600">Real-Time Inventory Management System</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <div className={`flex items-center gap-2 px-4 py-2 rounded-full ${
                  simulationRunning ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-700'
                }`}>
                  <Activity className={`w-5 h-5 ${simulationRunning ? 'animate-pulse' : ''}`} />
                  <span className="font-semibold">
                    {simulationRunning ? 'Running' : 'Stopped'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </header>

        <Dashboard 
          warehouseStats={warehouseStats}
          threadStatus={threadStatus}
          statistics={statistics}
        />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
          <div className="lg:col-span-2">
            <InventoryDisplay inventory={inventory} />
          </div>
          <div>
            <ControlPanel
              simulationRunning={simulationRunning}
              threadStatus={threadStatus}
              onStart={startSimulation}
              onStop={stopSimulation}
              onPause={pauseSimulation}
              onResume={resumeSimulation}
              onAddProducer={addProducer}
              onAddConsumer={addConsumer}
              onRemoveProducer={removeProducer}
              onRemoveConsumer={removeConsumer}
              onSetRate={setThreadRate}
            />
          </div>
        </div>

        <LogViewer logs={logs} onClearLogs={clearLogs} />

        <Alerts alerts={alerts} />
      </div>
    </div>
  );
}

export default App;