import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Clock, AlertTriangle, CheckCircle, TrendingUp, Filter, RefreshCw, PlusCircle } from 'lucide-react';
import { api } from '../App';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [orders, setOrders] = useState([]);
  const [filters, setFilters] = useState({ status: '', lens_type: '', store: '' });
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    setLoading(true);
    const [statsData, ordersData] = await Promise.all([
      api.get('/dashboard/stats'),
      api.get('/dashboard/active-orders')
    ]);
    setStats(statsData);
    setOrders(ordersData);
    setLoading(false);
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const filteredOrders = orders.filter(o => {
    if (filters.status && o.status !== filters.status) return false;
    if (filters.lens_type && o.lens_type !== filters.lens_type) return false;
    if (filters.store && o.store_location !== filters.store) return true;
    return true;
  });

  const getRiskColor = (score, isBreached) => {
    if (isBreached) return 'bg-red-600 text-white';
    if (score >= 80) return 'bg-red-100 border-red-300';
    if (score >= 50) return 'bg-yellow-100 border-yellow-300';
    return 'bg-green-100 border-green-300';
  };

  const getRiskBar = (score) => {
    if (score >= 80) return 'risk-critical';
    if (score >= 50) return 'risk-high';
    if (score >= 25) return 'risk-medium';
    return 'risk-low';
  };

  const updateStatus = async (id, newStatus) => {
    await api.put(`/orders/${id}`, { status: newStatus });
    fetchData();
  };

  const runPrediction = async () => {
    await api.post('/ai/predict', {});
    fetchData();
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <div>
          <h2 className="text-2xl font-bold">Dashboard</h2>
          <p className="text-gray-500">Real-time order management</p>
        </div>
        <div className="flex gap-3">
          <button onClick={runPrediction} className="flex items-center gap-2 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700">
            <RefreshCw className="w-4 h-4" />
            Run AI Prediction
          </button>
          <Link to="/intake" className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
            <PlusCircle className="w-4 h-4" />
            New Order
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-4 mb-6">
        <StatCard icon={CheckCircle} label="Total Orders" value={stats?.total_orders} color="text-blue-600" bg="bg-blue-50" />
        <StatCard icon={Clock} label="Active Orders" value={stats?.active_orders} color="text-purple-600" bg="bg-purple-50" />
        <StatCard icon={AlertTriangle} label="Breached" value={stats?.breached_orders} color="text-red-600" bg="bg-red-50" />
        <StatCard icon={TrendingUp} label="High Risk" value={stats?.high_risk_orders} color="text-orange-600" bg="bg-orange-50" />
      </div>

      <div className="bg-white rounded-lg p-4 mb-4 flex gap-4 items-center">
        <Filter className="w-5 h-5 text-gray-400" />
        <select className="border rounded-lg px-3 py-2" value={filters.status} onChange={e => setFilters({...filters, status: e.target.value})}>
          <option value="">All Statuses</option>
          <option value="intake">Intake</option>
          <option value="prescription_verified">Prescription Verified</option>
          <option value="lens_picked">Lens Picked</option>
          <option value="cutting">Cutting</option>
          <option value="coating">Coating</option>
          <option value="qc">QC</option>
          <option value="rework">Rework</option>
          <option value="ready">Ready</option>
          <option value="dispatched">Dispatched</option>
        </select>
        <select className="border rounded-lg px-3 py-2" value={filters.lens_type} onChange={e => setFilters({...filters, lens_type: e.target.value})}>
          <option value="">All Lens Types</option>
          <option value="single_vision">Single Vision</option>
          <option value="bifocal">Bifocal</option>
          <option value="progressive">Progressive</option>
        </select>
        <button onClick={() => setFilters({ status: '', lens_type: '', store: '' })} className="text-blue-600 hover:underline">
          Clear
        </button>
      </div>

      <div className="bg-white rounded-lg overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">Order #</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">Customer</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">Status</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">Lens</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">SLA Status</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">AI Risk</th>
              <th className="px-4 py-3 text-left text-sm font-medium text-gray-600">Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredOrders.map(order => (
              <tr key={order.id} className={`border-t ${getRiskColor(order.ai_risk_score, order.is_breached)}`}>
                <td className="px-4 py-3">
                  <Link to={`/orders/${order.id}`} className="font-mono text-blue-600 hover:underline">
                    {order.order_number}
                  </Link>
                </td>
                <td className="px-4 py-3">
                  <div className="font-medium">{order.customer_name}</div>
                  <div className="text-sm text-gray-500">{order.source} {order.store_location && `• ${order.store_location}`}</div>
                </td>
                <td className="px-4 py-3">
                  <span className={`badge status-${order.status}`}>
                    {order.status.replace('_', ' ')}
                  </span>
                </td>
                <td className="px-4 py-3 text-sm">
                  {order.lens_type.replace('_', ' ')}<br/>
                  <span className="text-gray-500">{order.lens_index} • {order.coating.replace('_', ' ')}</span>
                </td>
                <td className="px-4 py-3">
                  {order.is_breached ? (
                    <span className="text-red-600 font-bold flex items-center gap-1">
                      <AlertTriangle className="w-4 h-4" />
                      BREACHED {Math.abs(order.time_remaining_hours)}h ago
                    </span>
                  ) : (
                    <span className={order.time_remaining_hours < 4 ? 'text-orange-600 font-medium' : 'text-green-600'}>
                      <Clock className="w-4 h-4 inline mr-1" />
                      {order.time_remaining_hours}h left
                    </span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div className={`h-full ${getRiskBar(order.ai_risk_score)}`} style={{width: `${order.ai_risk_score}%`}} />
                    </div>
                    <span className="text-sm font-medium">{order.ai_risk_score}%</span>
                  </div>
                </td>
                <td className="px-4 py-3">
                  <select 
                    className="text-sm border rounded px-2 py-1"
                    value={order.status}
                    onChange={e => updateStatus(order.id, e.target.value)}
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
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {filteredOrders.length === 0 && (
          <div className="p-8 text-center text-gray-500">No orders match your filters</div>
        )}
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, color, bg }) {
  return (
    <div className={`${bg} rounded-lg p-4`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm text-gray-600">{label}</p>
          <p className="text-2xl font-bold">{value || 0}</p>
        </div>
        <Icon className={`w-8 h-8 ${color}`} />
      </div>
    </div>
  );
}
