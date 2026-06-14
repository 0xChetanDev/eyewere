import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Clock, AlertTriangle, History } from 'lucide-react';
import { api } from '../App';

export default function OrderDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [order, setOrder] = useState(null);
  const [history, setHistory] = useState([]);
  const [prediction, setPrediction] = useState(null);

  useEffect(() => {
    fetchData();
  }, [id]);

  const fetchData = async () => {
    const [orderData, historyData, predData] = await Promise.all([
      api.get(`/orders/${id}`),
      api.get(`/orders/${id}/history`),
      api.get(`/ai/predict/${id}`)
    ]);
    setOrder(orderData);
    setHistory(historyData);
    setPrediction(predData.prediction);
  };

  const updateStatus = async (newStatus, reason) => {
    await api.put(`/orders/${id}`, { status: newStatus, delay_reason: reason });
    fetchData();
  };

  if (!order) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div>
      <button onClick={() => navigate('/')} className="flex items-center gap-2 text-gray-600 hover:text-gray-900 mb-4">
        <ArrowLeft className="w-4 h-4" /> Back to Dashboard
      </button>

      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2 space-y-6">
          <div className="bg-white rounded-lg p-6">
            <div className="flex justify-between items-start">
              <div>
                <h2 className="text-2xl font-bold">{order.order_number}</h2>
                <p className="text-gray-500">{order.customer_name} • {order.customer_email}</p>
              </div>
              <span className={`badge status-${order.status} text-sm`}>
                {order.status.replace('_', ' ')}
              </span>
            </div>

            <div className="grid grid-cols-3 gap-4 mt-6">
              <div>
                <span className="text-sm text-gray-500">Lens Type</span>
                <p className="font-medium">{order.lens_type.replace('_', ' ')}</p>
              </div>
              <div>
                <span className="text-sm text-gray-500">Index</span>
                <p className="font-medium">{order.lens_index}</p>
              </div>
              <div>
                <span className="text-sm text-gray-500">Coating</span>
                <p className="font-medium">{order.coating.replace('_', ' ')}</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg p-6">
            <h3 className="font-semibold mb-4">Prescription</h3>
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr><th className="px-4 py-2 text-left">Eye</th><th className="px-4 py-2">Sphere</th><th className="px-4 py-2">Cylinder</th><th className="px-4 py-2">Axis</th></tr>
              </thead>
              <tbody>
                <tr className="border-t">
                  <td className="px-4 py-3">Right</td>
                  <td className="px-4 py-3 text-center">{order.prescription.sphere_right}</td>
                  <td className="px-4 py-3 text-center">{order.prescription.cylinder_right}</td>
                  <td className="px-4 py-3 text-center">{order.prescription.axis_right}°</td>
                </tr>
                <tr className="border-t">
                  <td className="px-4 py-3">Left</td>
                  <td className="px-4 py-3 text-center">{order.prescription.sphere_left}</td>
                  <td className="px-4 py-3 text-center">{order.prescription.cylinder_left}</td>
                  <td className="px-4 py-3 text-center">{order.prescription.axis_left}°</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div className="bg-white rounded-lg p-6">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <History className="w-5 h-5" /> Status History
            </h3>
            <div className="space-y-3">
              {history.map(h => (
                <div key={h.id} className="flex items-center gap-4 text-sm">
                  <div className="w-32 text-gray-500">{new Date(h.created_at).toLocaleString()}</div>
                  <div className="flex items-center gap-2">
                    {h.from_status && <span className="text-gray-400">{h.from_status.replace('_', ' ')}</span>}
                    {h.from_status && <span>→</span>}
                    <span className="font-medium">{h.to_status.replace('_', ' ')}</span>
                  </div>
                  {h.reason && <span className="text-gray-500">({h.reason})</span>}
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-6">
          <div className="bg-white rounded-lg p-6">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <AlertTriangle className="w-5 h-5 text-purple-600" /> AI Prediction
            </h3>
            {prediction && (
              <div className="space-y-3">
                <div>
                  <span className="text-sm text-gray-500">Risk Score</span>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 h-3 bg-gray-200 rounded-full overflow-hidden">
                      <div className={`h-full ${prediction.risk_score >= 80 ? 'bg-red-500' : prediction.risk_score >= 50 ? 'bg-yellow-500' : 'bg-green-500'}`} 
                        style={{width: `${prediction.risk_score}%`}} />
                    </div>
                    <span className="font-bold">{prediction.risk_score}%</span>
                  </div>
                </div>
                <div>
                  <span className="text-sm text-gray-500">Predicted Total Time</span>
                  <p className="font-medium">{prediction.predicted_total_hours}h</p>
                </div>
                <div>
                  <span className="text-sm text-gray-500">Will Breach SLA?</span>
                  <p className={`font-medium ${prediction.will_breach ? 'text-red-600' : 'text-green-600'}`}>
                    {prediction.will_breach ? 'YES - Action needed!' : 'No - On track'}
                  </p>
                </div>
                <div>
                  <span className="text-sm text-gray-500">Stages Remaining</span>
                  <p className="font-medium">{prediction.stages_remaining}</p>
                </div>
              </div>
            )}
          </div>

          <div className="bg-white rounded-lg p-6">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <Clock className="w-5 h-5" /> SLA Status
            </h3>
            <div className="space-y-2">
              <div className="flex justify-between">
                <span className="text-gray-500">SLA Target</span>
                <span className="font-medium">{order.sla_hours}h</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Elapsed</span>
                <span className="font-medium">{order.elapsed_hours?.toFixed(1)}h</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Remaining</span>
                <span className={`font-medium ${order.time_remaining_hours < 0 ? 'text-red-600' : ''}`}>
                  {order.time_remaining_hours?.toFixed(1)}h
                </span>
              </div>
            </div>
            {order.is_breached && (
              <div className="mt-4 p-3 bg-red-50 text-red-700 rounded text-sm">
                SLA BREACHED! Immediate action required.
              </div>
            )}
          </div>

          <div className="bg-white rounded-lg p-6">
            <h3 className="font-semibold mb-4">Update Status</h3>
            <select 
              className="w-full border rounded-lg p-2 mb-3"
              value={order.status}
              onChange={e => updateStatus(e.target.value)}
            >
              <option value="intake">Intake</option>
              <option value="prescription_verified">Prescription Verified</option>
              <option value="lens_picked">Lens Picked</option>
              <option value="cutting">Cutting</option>
              <option value="coating">Coating</option>
              <option value="qc">QC</option>
              <option value="rework">Rework (QC Fail)</option>
              <option value="ready">Ready</option>
              <option value="dispatched">Dispatched</option>
              <option value="delivered">Delivered</option>
            </select>
            <button 
              onClick={() => updateStatus('rework', 'QC Failed - lens defect')}
              className="w-full py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 mb-2"
            >
              Mark QC Failed → Rework
            </button>
            <button 
              onClick={() => updateStatus(order.status, 'Customer requested delay')}
              className="w-full py-2 bg-yellow-100 text-yellow-700 rounded-lg hover:bg-yellow-200"
            >
              Log Delay Reason
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
