import React from 'react';
import { Activity, Archive, BarChart2 } from 'lucide-react';

export default function StatCard({ title, value, hint, color='bg-white' }) {
  return (
    <div className={`p-4 rounded shadow-sm ${color}`}>
      <div className="flex items-center justify-between">
        <div>
          <div className="text-sm text-gray-500">{title}</div>
          <div className="text-2xl font-semibold text-gray-900">{value}</div>
        </div>
        <div className="text-gray-400">
          <BarChart2 size={28} />
        </div>
      </div>
      {hint && <div className="mt-2 text-xs text-gray-500">{hint}</div>}
    </div>
  );
}
