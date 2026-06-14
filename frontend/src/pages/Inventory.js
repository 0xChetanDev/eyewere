import React, { useState, useEffect } from 'react';
import { Package } from 'lucide-react';
import { api } from '../App';

export default function Inventory() {
  const [inventory, setInventory] = useState([]);

  useEffect(() => {
    api.get('/inventory/').then(data => setInventory(data));
  }, []);

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">Lens Inventory</h2>
      <div className="bg-white rounded-lg overflow-hidden">
        <table className="w-full">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left">Lens Type</th>
              <th className="px-4 py-3 text-left">Index</th>
              <th className="px-4 py-3 text-left">Coating</th>
              <th className="px-4 py-3 text-left">Power Range</th>
              <th className="px-4 py-3 text-left">Quantity</th>
              <th className="px-4 py-3 text-left">Status</th>
            </tr>
          </thead>
          <tbody>
            {inventory.map(item => (
              <tr key={item.id} className="border-t">
                <td className="px-4 py-3">{item.lens_type.replace('_', ' ')}</td>
                <td className="px-4 py-3">{item.lens_index}</td>
                <td className="px-4 py-3">{item.coating.replace('_', ' ')}</td>
                <td className="px-4 py-3 font-mono">{item.power_range}</td>
                <td className="px-4 py-3">
                  <span className={`font-bold ${item.quantity > 20 ? 'text-green-600' : item.quantity > 5 ? 'text-yellow-600' : 'text-red-600'}`}>
                    {item.quantity}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <span className={`badge ${item.quantity > 0 ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                    {item.quantity > 0 ? 'Available' : 'Out of Stock'}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
