import React from 'react';
import { CheckCircle, AlertCircle, Info, XCircle, X } from 'lucide-react';

function Alerts({ alerts }) {
  const getAlertIcon = (type) => {
    switch (type) {
      case 'success':
        return <CheckCircle className="w-5 h-5" />;
      case 'error':
        return <XCircle className="w-5 h-5" />;
      case 'warning':
        return <AlertCircle className="w-5 h-5" />;
      case 'info':
        return <Info className="w-5 h-5" />;
      default:
        return <Info className="w-5 h-5" />;
    }
  };

  const getAlertClass = (type) => {
    const baseClass = "flex items-center gap-3 p-4 rounded-lg shadow-lg animate-slide-in";
    switch (type) {
      case 'success':
        return `${baseClass} bg-green-500 text-white`;
      case 'error':
        return `${baseClass} bg-red-500 text-white`;
      case 'warning':
        return `${baseClass} bg-yellow-500 text-white`;
      case 'info':
        return `${baseClass} bg-blue-500 text-white`;
      default:
        return `${baseClass} bg-gray-500 text-white`;
    }
  };

  if (alerts.length === 0) return null;

  return (
    <div className="fixed bottom-6 right-6 z-50 space-y-3 max-w-md">
      {alerts.map((alert) => (
        <div key={alert.id} className={getAlertClass(alert.type)}>
          {getAlertIcon(alert.type)}
          <span className="flex-1 font-medium">{alert.message}</span>
        </div>
      ))}
    </div>
  );
}

export default Alerts;