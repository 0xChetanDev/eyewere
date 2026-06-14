import React, { useState, useEffect } from 'react';
import { AlertTriangle, Bell, Mail, MessageCircle } from 'lucide-react';
import { api } from '../App';

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);

  useEffect(() => {
    fetchAlerts();
  }, []);

  const fetchAlerts = () => {
    api.get('/dashboard/alerts').then(data => setAlerts(data));
  };

  const getIcon = (type) => {
    if (type === 'breach_risk') return <AlertTriangle className="w-5 h-5 text-red-500" />;
    if (type === 'qc_fail') return <Bell className="w-5 h-5 text-yellow-500" />;
    return <Bell className="w-5 h-5 text-blue-500" />;
  };

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">AI Alerts & Notifications</h2>
      <div className="bg-white rounded-lg overflow-hidden">
        {alerts.length === 0 ? (
          <div className="p-8 text-center text-gray-500">No active alerts</div>
        ) : (
          <div className="divide-y">
            {alerts.map(alert => (
              <div key={alert.id} className={`p-4 flex items-start gap-4 ${alert.severity === 'critical' ? 'bg-red-50' : alert.severity === 'warning' ? 'bg-yellow-50' : ''}`}>
                {getIcon(alert.type)}
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className={`badge ${alert.severity === 'critical' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800'}`}>
                      {alert.severity}
                    </span>
                    <span className="text-sm text-gray-500">{alert.type.replace('_', ' ')}</span>
                  </div>
                  <p className="mt-1 font-medium">{alert.message}</p>
                  <p className="text-sm text-gray-500 mt-1">
                    {new Date(alert.created_at).toLocaleString()}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button className="p-2 hover:bg-gray-100 rounded" title="Send Email">
                    <Mail className="w-4 h-4 text-gray-600" />
                  </button>
                  <button className="p-2 hover:bg-gray-100 rounded" title="Send WhatsApp">
                    <MessageCircle className="w-4 h-4 text-green-600" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
