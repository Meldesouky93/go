import React from 'react';
import { Copy, Calendar, CheckCircle } from 'lucide-react';

export default function CertificateBlock({ cert }) {
  const energyColor = cert.energy_source_code === 'SOLAR' ? 'border-green-500' : 'border-blue-500';
  return (
    <div className={`border-l-4 ${energyColor} bg-white rounded shadow p-4`}>
      <div className="flex items-center justify-between">
        <div>
          <div className="text-xs text-gray-500">ID</div>
          <div className="font-mono text-sm text-gray-800">{cert.certificate_id || 'GS1-XXXXXXXXXXXX'}</div>
        </div>
        <div className="text-sm text-gray-500">{cert.status || 'ISSUED'}</div>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-2 text-sm text-gray-600">
        <div>
          <div className="text-xs text-gray-400">Issue Date</div>
          <div className="text-gray-800">{cert.issue_date || '2024-01-01'}</div>
        </div>
        <div>
          <div className="text-xs text-gray-400">Expiry</div>
          <div className="text-gray-800">{cert.expiry_date || '2025-01-01'}</div>
        </div>
        <div>
          <div className="text-xs text-gray-400">Energy</div>
          <div className="text-gray-800">{cert.energy_source_code || 'SOLAR'}</div>
        </div>
        <div>
          <div className="text-xs text-gray-400">MWh</div>
          <div className="text-gray-800">{cert.output_mwh || '1.000'}</div>
        </div>
      </div>

      <div className="mt-3 flex items-center justify-between">
        <div className="text-xs text-gray-500">Issuer: {cert.issuer_code || 'REGISTRY'}</div>
        <div className="flex items-center gap-3">
          <button className="text-blue-600 hover:underline flex items-center gap-1 text-sm"> <Copy size={14}/> Copy</button>
          <button className="text-green-600 hover:underline flex items-center gap-1 text-sm"> <CheckCircle size={14}/> Details</button>
        </div>
      </div>
    </div>
  );
}
