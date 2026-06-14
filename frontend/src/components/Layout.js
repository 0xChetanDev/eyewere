import React, { useState, useEffect } from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { Glasses, LayoutDashboard, PlusCircle, Package, Bell, AlertTriangle } from 'lucide-react';
import { api } from '../App';

export default function Layout() {
  const [alertCount, setAlertCount] = useState(0);
  const location = useLocation();

  useEffect(() => {
    api.get('/dashboard/alerts?unread_only=true').then(data => {
      setAlertCount(data.length || 0);
    });
  }, []);

  const navItems = [
    { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/intake', icon: PlusCircle, label: 'New Order' },
    { path: '/inventory', icon: Package, label: 'Inventory' },
    { path: '/alerts', icon: Bell, label: 'Alerts' },
  ];

  return (
    <div className="min-h-screen flex">
      <aside className="w-64 bg-slate-900 text-white fixed h-full">
        <div className="p-6 flex items-center gap-3">
          <Glasses className="w-8 h-8 text-blue-400" />
          <h1 className="text-xl font-bold">EyeWear OMS</h1>
        </div>

        <nav className="px-4 py-4 space-y-2">
          {navItems.map(item => (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg transition ${
                location.pathname === item.path ? 'bg-blue-600' : 'hover:bg-slate-800'
              }`}
            >
              <item.icon className="w-5 h-5" />
              <span>{item.label}</span>
              {item.path === '/alerts' && alertCount > 0 && (
                <span className="ml-auto bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
                  {alertCount}
                </span>
              )}
            </Link>
          ))}
        </nav>

        <div className="absolute bottom-0 w-full p-4">
          <div className="bg-slate-800 rounded-lg p-4">
            <div className="flex items-center gap-2 text-yellow-400 mb-2">
              <AlertTriangle className="w-4 h-4" />
              <span className="text-sm font-medium">AI Status</span>
            </div>
            <p className="text-xs text-slate-400">Predictions running every 15 min</p>
          </div>
        </div>
      </aside>

      <main className="ml-64 flex-1 p-6">
        <Outlet />
      </main>
    </div>
  );
}
