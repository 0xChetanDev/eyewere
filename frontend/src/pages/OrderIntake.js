import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Check, X, Loader } from 'lucide-react';
import { api } from '../App';

export default function OrderIntake() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [checking, setChecking] = useState(false);
  const [inventoryResult, setInventoryResult] = useState(null);
  const [form, setForm] = useState({
    customer_name: '',
    customer_email: '',
    customer_phone: '',
    prescription: { sphere_right: '', sphere_left: '', cylinder_right: 0, cylinder_left: 0, axis_right: 0, axis_left: 0, pd: '' },
    lens_type: 'single_vision',
    lens_index: '1.60',
    coating: 'anti_reflective',
    frame_id: '',
    frame_name: '',
    source: 'store',
    store_location: ''
  });

  const checkInventory = async () => {
    setChecking(true);
    const result = await api.post('/inventory/check', {
      prescription: {
        sphere_right: parseFloat(form.prescription.sphere_right) || 0,
        sphere_left: parseFloat(form.prescription.sphere_left) || 0,
        cylinder_right: parseFloat(form.prescription.cylinder_right) || 0,
        cylinder_left: parseFloat(form.prescription.cylinder_left) || 0,
      },
      lens_type: form.lens_type,
      lens_index: form.lens_index,
      coating: form.coating
    });
    setInventoryResult(result);
    setChecking(false);
    setStep(2);
  };

  const submitOrder = async () => {
    const orderData = {
      ...form,
      prescription: {
        sphere_right: parseFloat(form.prescription.sphere_right),
        sphere_left: parseFloat(form.prescription.sphere_left),
        cylinder_right: parseFloat(form.prescription.cylinder_right) || 0,
        cylinder_left: parseFloat(form.prescription.cylinder_left) || 0,
        axis_right: parseInt(form.prescription.axis_right) || 0,
        axis_left: parseInt(form.prescription.axis_left) || 0,
        pd: parseFloat(form.prescription.pd) || null
      }
    };
    const result = await api.post('/orders/', orderData);
    navigate(`/orders/${result.id}`);
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h2 className="text-2xl font-bold mb-6">New Order Intake</h2>

      <div className="flex mb-6">
        <div className={`flex-1 py-2 text-center rounded-l-lg ${step >= 1 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
          1. Prescription
        </div>
        <div className={`flex-1 py-2 text-center ${step >= 2 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
          2. AI Check
        </div>
        <div className={`flex-1 py-2 text-center rounded-r-lg ${step >= 3 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
          3. Confirm
        </div>
      </div>

      {step === 1 && (
        <div className="bg-white rounded-lg p-6 space-y-4">
          <h3 className="font-semibold text-lg">Customer Information</h3>
          <input placeholder="Customer Name *" className="w-full border rounded-lg p-3" 
            value={form.customer_name} onChange={e => setForm({...form, customer_name: e.target.value})} required />
          <div className="grid grid-cols-2 gap-4">
            <input placeholder="Email" type="email" className="border rounded-lg p-3" 
              value={form.customer_email} onChange={e => setForm({...form, customer_email: e.target.value})} />
            <input placeholder="Phone" className="border rounded-lg p-3" 
              value={form.customer_phone} onChange={e => setForm({...form, customer_phone: e.target.value})} />
          </div>

          <h3 className="font-semibold text-lg pt-4">Prescription</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="text-sm text-gray-600">Right Eye (Sphere) *</label>
              <input type="number" step="0.25" className="w-full border rounded-lg p-3" 
                value={form.prescription.sphere_right} 
                onChange={e => setForm({...form, prescription: {...form.prescription, sphere_right: e.target.value}})} />
            </div>
            <div>
              <label className="text-sm text-gray-600">Left Eye (Sphere) *</label>
              <input type="number" step="0.25" className="w-full border rounded-lg p-3" 
                value={form.prescription.sphere_left} 
                onChange={e => setForm({...form, prescription: {...form.prescription, sphere_left: e.target.value}})} />
            </div>
          </div>

          <h3 className="font-semibold text-lg pt-4">Lens Selection</h3>
          <div className="grid grid-cols-3 gap-4">
            <select className="border rounded-lg p-3" value={form.lens_type} onChange={e => setForm({...form, lens_type: e.target.value})}>
              <option value="single_vision">Single Vision</option>
              <option value="bifocal">Bifocal</option>
              <option value="progressive">Progressive</option>
            </select>
            <select className="border rounded-lg p-3" value={form.lens_index} onChange={e => setForm({...form, lens_index: e.target.value})}>
              <option value="1.50">1.50</option>
              <option value="1.60">1.60</option>
              <option value="1.67">1.67</option>
              <option value="1.74">1.74</option>
            </select>
            <select className="border rounded-lg p-3" value={form.coating} onChange={e => setForm({...form, coating: e.target.value})}>
              <option value="anti_reflective">Anti-Reflective</option>
              <option value="blue_light">Blue Light</option>
              <option value="photochromic">Photochromic</option>
              <option value="transitions">Transitions</option>
            </select>
          </div>

          <h3 className="font-semibold text-lg pt-4">Frame & Source</h3>
          <div className="grid grid-cols-2 gap-4">
            <input placeholder="Frame ID *" className="border rounded-lg p-3" 
              value={form.frame_id} onChange={e => setForm({...form, frame_id: e.target.value})} />
            <input placeholder="Frame Name" className="border rounded-lg p-3" 
              value={form.frame_name} onChange={e => setForm({...form, frame_name: e.target.value})} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <select className="border rounded-lg p-3" value={form.source} onChange={e => setForm({...form, source: e.target.value})}>
              <option value="store">Store</option>
              <option value="online">Online</option>
              <option value="optician_partner">Optician Partner</option>
            </select>
            <input placeholder="Store Location" className="border rounded-lg p-3" 
              value={form.store_location} onChange={e => setForm({...form, store_location: e.target.value})} />
          </div>

          <button 
            onClick={checkInventory}
            disabled={!form.customer_name || !form.prescription.sphere_right || !form.prescription.sphere_left || !form.frame_id}
            className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
          >
            {checking ? <Loader className="w-5 h-5 animate-spin mx-auto" /> : 'Check Inventory & SLA'}
          </button>
        </div>
      )}

      {step === 2 && inventoryResult && (
        <div className="bg-white rounded-lg p-6">
          <div className={`p-4 rounded-lg mb-4 ${inventoryResult.in_stock ? 'bg-green-50 border border-green-200' : 'bg-yellow-50 border border-yellow-200'}`}>
            <div className="flex items-center gap-3 mb-2">
              {inventoryResult.in_stock ? <Check className="w-6 h-6 text-green-600" /> : <X className="w-6 h-6 text-yellow-600" />}
              <h3 className="font-semibold text-lg">{inventoryResult.in_stock ? 'In Stock' : 'Not In Stock'}</h3>
            </div>
            <p className="text-gray-600">{inventoryResult.message}</p>
            <div className="mt-3 grid grid-cols-2 gap-4">
              <div>
                <span className="text-sm text-gray-500">SLA</span>
                <p className="text-xl font-bold">{inventoryResult.sla_hours} hours</p>
              </div>
              <div>
                <span className="text-sm text-gray-500">Available Qty</span>
                <p className="text-xl font-bold">{inventoryResult.available_quantity}</p>
              </div>
            </div>
          </div>

          <div className="flex gap-4">
            <button onClick={() => setStep(1)} className="flex-1 py-3 border rounded-lg hover:bg-gray-50">
              Back
            </button>
            <button onClick={submitOrder} className="flex-1 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700">
              Create Order
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
