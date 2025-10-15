import React, { useState } from 'react';
import { Play, Square, Pause, PlayCircle, UserPlus, UserMinus, Settings } from 'lucide-react';

function ControlPanel({
  simulationRunning,
  threadStatus,
  onStart,
  onStop,
  onPause,
  onResume,
  onAddProducer,
  onAddConsumer,
  onRemoveProducer,
  onRemoveConsumer,
  onSetRate
}) {
  const [config, setConfig] = useState({
    producers: 2,
    consumers: 2,
    producer_rate: 2,
    consumer_rate: 3
  });

  const [paused, setPaused] = useState(false);

  const handleStart = () => {
    onStart(config);
  };

  const handlePauseResume = () => {
    if (paused) {
      onResume();
    } else {
      onPause();
    }
    setPaused(!paused);
  };

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-purple-100 rounded-lg">
          <Settings className="w-6 h-6 text-purple-600" />
        </div>
        <h2 className="text-xl font-bold text-gray-800">Control Panel</h2>
      </div>

      {!simulationRunning ? (
        <div className="space-y-4 mb-6">
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Number of Producers
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={config.producers}
              onChange={(e) => setConfig({ ...config, producers: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-purple-500 transition-colors"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Number of Consumers
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={config.consumers}
              onChange={(e) => setConfig({ ...config, consumers: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-purple-500 transition-colors"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Producer Rate (seconds)
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={config.producer_rate}
              onChange={(e) => setConfig({ ...config, producer_rate: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-purple-500 transition-colors"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Consumer Rate (seconds)
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={config.consumer_rate}
              onChange={(e) => setConfig({ ...config, consumer_rate: parseInt(e.target.value) })}
              className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:outline-none focus:border-purple-500 transition-colors"
            />
          </div>

          <button
            onClick={handleStart}
            className="w-full bg-gradient-to-r from-green-500 to-green-600 text-white font-semibold py-3 rounded-lg hover:from-green-600 hover:to-green-700 transition-all duration-300 flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
          >
            <Play className="w-5 h-5" />
            Start Simulation
          </button>
        </div>
      ) : (
        <div className="space-y-4 mb-6">
          <div className="grid grid-cols-2 gap-3">
            <button
              onClick={handlePauseResume}
              className="bg-gradient-to-r from-yellow-500 to-yellow-600 text-white font-semibold py-3 rounded-lg hover:from-yellow-600 hover:to-yellow-700 transition-all duration-300 flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
            >
              {paused ? <PlayCircle className="w-5 h-5" /> : <Pause className="w-5 h-5" />}
              {paused ? 'Resume' : 'Pause'}
            </button>

            <button
              onClick={onStop}
              className="bg-gradient-to-r from-red-500 to-red-600 text-white font-semibold py-3 rounded-lg hover:from-red-600 hover:to-red-700 transition-all duration-300 flex items-center justify-center gap-2 shadow-lg hover:shadow-xl"
            >
              <Square className="w-5 h-5" />
              Stop
            </button>
          </div>

          <div className="border-t-2 border-gray-200 pt-4">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Thread Management</h3>
            
            <div className="space-y-3">
              <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
                <span className="text-sm font-medium text-gray-700">Producers: {threadStatus.producers}</span>
                <div className="flex gap-2">
                  <button
                    onClick={() => onAddProducer(config.producer_rate)}
                    className="p-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
                  >
                    <UserPlus className="w-4 h-4" />
                  </button>
                  <button
                    onClick={onRemoveProducer}
                    disabled={threadStatus.producers === 0}
                    className="p-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <UserMinus className="w-4 h-4" />
                  </button>
                </div>
              </div>

              <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                <span className="text-sm font-medium text-gray-700">Consumers: {threadStatus.consumers}</span>
                <div className="flex gap-2">
                  <button
                    onClick={() => onAddConsumer(config.consumer_rate)}
                    className="p-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
                  >
                    <UserPlus className="w-4 h-4" />
                  </button>
                  <button
                    onClick={onRemoveConsumer}
                    disabled={threadStatus.consumers === 0}
                    className="p-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    <UserMinus className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ControlPanel;