import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  TicketIcon,
  ArrowsRightLeftIcon,
  TrashIcon,
  CheckBadgeIcon,
  ArrowDownTrayIcon,
  Squares2X2Icon,
  TableCellsIcon,
} from '@heroicons/react/24/outline';

const API_URL = '/api/v1';
const int = (val) => Math.floor(parseFloat(val));

const mapSource = (code) => {
  const map = {
    'SOLAR': 'Solar PV',
    'WIND': 'Wind Offshore',
    'BIOMASS': 'Biomass',
    'F01010101': 'Solar Fuel',
    'T010000': 'Solar Energy',
    'T020000': 'Wind Energy',
    'T030000': 'Hydro Energy',
  };
  return map[code] || code;
};

const statusBadge = (status) => {
  const map = {
    ISSUED: 'bg-emerald-50 border-emerald-200 text-emerald-700',
    TRANSFERRED: 'bg-blue-50 border-blue-200 text-blue-700',
    CANCELLED: 'bg-red-50 border-red-200 text-red-700',
  };
  return map[status] || 'bg-gray-50 border-gray-200 text-gray-700';
};

/* ─── Card View ─── */
const CertificateCard = ({ cert }) => {
  const handleDownloadStatement = async () => {
    try {
      const res = await axios.get(`${API_URL}/reporting/cancellation-statement/${cert.certificate_id}`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `Annex7_Cancellation_${cert.gs1_id}.pdf`);
      document.body.appendChild(link); link.click(); link.remove();
    } catch (e) { console.error('Download failed', e); }
  };

  return (
    <div className="glass-card p-6 rounded-none border-l-4 border-l-[#155e75] animate-fade-in mb-4 bg-white border border-gray-200 shadow-sm relative overflow-hidden group">
      <div className="flex items-start justify-between mb-6 relative z-10">
        <div className="flex items-center gap-4">
          <div className="w-12 h-12 bg-blue-50 rounded flex items-center justify-center text-[#155e75] transition-transform group-hover:scale-110">
            <TicketIcon className="w-7 h-7" />
          </div>
          <div>
            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">GS1 GIAI Identifier</p>
            <p className="text-sm font-mono text-gray-800 tracking-tight font-bold">{cert.gs1_id || '643002406421000044'}</p>
            <p className="text-[11px] font-mono text-[#155e75] mt-1 font-black">Range: [{int(cert.start_serial)} — {int(cert.end_serial)}]</p>
          </div>
        </div>
        <span className={`px-3 py-1 rounded-sm text-[10px] font-black uppercase tracking-widest border ${statusBadge(cert.status)}`}>{cert.status}</span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-5 gap-6 py-4 border-t border-gray-100 relative z-10">
        <div><p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Source</p><p className="text-xs font-black text-[#155e75]">{mapSource(cert.energy_source_code)}</p></div>
        <div><p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Face Value</p><p className="text-xs font-black text-gray-800">1.000 MWh</p></div>
        <div><p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Batch Total</p><p className="text-sm font-black text-gray-800">{cert.output_mwh} MWh</p></div>
        <div><p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Expiry</p><p className="text-xs font-bold text-red-600">{new Date(cert.expiry_date).toLocaleDateString()}</p></div>
        <div><p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Issuance</p><p className="text-xs font-bold text-gray-500">{new Date(cert.issue_date).toLocaleDateString()}</p></div>
      </div>

      <div className="flex items-center justify-between mt-6 pt-4 border-t border-gray-100 relative z-10">
        <div className="flex items-center gap-2">
          <CheckBadgeIcon className="w-4 h-4 text-emerald-600" />
          <span className="text-[10px] font-black text-gray-400 uppercase tracking-widest">EECS v8 Validated</span>
        </div>
        <div className="flex gap-2">
          {cert.status === 'ISSUED' && (
            <>
              <button onClick={() => window.location.href = `/transfers/new?certId=${cert.certificate_id}`} className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 text-[10px] font-black uppercase tracking-widest text-gray-600 hover:bg-[#155e75] hover:text-white transition-all shadow-sm">
                <ArrowsRightLeftIcon className="w-3.5 h-3.5" /> Transfer
              </button>
              <button onClick={() => window.location.href = `/certificates/cancel?certId=${cert.certificate_id}`} className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 text-[10px] font-black uppercase tracking-widest text-gray-600 hover:bg-red-500 hover:text-white transition-all shadow-sm">
                <TrashIcon className="w-3.5 h-3.5" /> Cancel
              </button>
            </>
          )}
          {cert.status === 'CANCELLED' && (
            <button onClick={handleDownloadStatement} className="flex items-center gap-2 px-4 py-2 bg-emerald-600 text-white text-[10px] font-black uppercase tracking-widest hover:bg-emerald-700 transition-all shadow-lg">
              <ArrowDownTrayIcon className="w-3.5 h-3.5" /> Annex 7 Statement (EN/FR)
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

/* ─── Table View ─── */
const CertificateTable = ({ certificates }) => (
  <div className="glass-card rounded-none border-gray-200 bg-white shadow-sm overflow-hidden">
    <div className="overflow-x-auto">
      <table className="ent-table">
        <thead>
          <tr>
            <th>GS1 GIAI</th>
            <th>Range</th>
            <th>Status</th>
            <th>Source</th>
            <th>Volume</th>
            <th>Issued</th>
            <th>Expiry</th>
            <th className="text-right">Actions</th>
          </tr>
        </thead>
        <tbody>
          {certificates.map(cert => (
            <tr key={cert.certificate_id} className="hover:bg-blue-50/30 transition-colors">
              <td className="font-mono text-[10px] font-bold text-gray-700">{cert.gs1_id}</td>
              <td className="font-mono text-[10px] text-[#155e75] font-bold">{int(cert.start_serial)}–{int(cert.end_serial)}</td>
              <td><span className={`px-2 py-0.5 rounded-sm text-[9px] font-black uppercase border ${statusBadge(cert.status)}`}>{cert.status}</span></td>
              <td className="text-[10px] text-gray-600 font-bold">{mapSource(cert.energy_source_code)}</td>
              <td className="font-bold text-gray-800 text-xs">{cert.output_mwh} MWh</td>
              <td className="text-gray-400 text-[10px] tabular-nums">{new Date(cert.issue_date).toLocaleDateString()}</td>
              <td className="text-red-500 text-[10px] tabular-nums font-bold">{new Date(cert.expiry_date).toLocaleDateString()}</td>
              <td className="text-right">
                <div className="flex gap-1 justify-end">
                  {(cert.status === 'ISSUED' || cert.status === 'ACTIVE') && (
                    <>
                      <button onClick={() => window.location.href = `/transfers/new?certId=${cert.certificate_id}`} className="px-2 py-1 bg-[#155e75] text-white text-[9px] font-black uppercase hover:bg-[#0e4e61] transition-all">Transfer</button>
                      <button onClick={() => window.location.href = `/certificates/cancel?certId=${cert.certificate_id}`} className="px-2 py-1 bg-red-500 text-white text-[9px] font-black uppercase hover:bg-red-600 transition-all">Cancel</button>
                    </>
                  )}
                  {cert.status === 'CANCELLED' && (
                    <button
                      onClick={() => window.open(`${API_URL}/reporting/cancellation-statement/${cert.certificate_id}`, '_blank')}
                      className="px-2 py-1 bg-emerald-600 text-white text-[9px] font-black uppercase hover:bg-emerald-700 transition-all flex items-center gap-1"
                    >
                      <ArrowDownTrayIcon className="w-3 h-3" /> PDF
                    </button>
                  )}
                  {cert.status === 'TRANSFERRED' && (
                    <button onClick={() => window.location.href = '/transfers'} className="px-2 py-1 bg-blue-100 text-blue-700 text-[9px] font-black uppercase hover:bg-blue-200 transition-all flex items-center gap-1">
                      Receipt
                    </button>
                  )}
                </div>
              </td>
            </tr>
          ))}
          {certificates.length === 0 && (
            <tr><td colSpan={8} className="text-center py-10 text-gray-400 text-xs font-bold uppercase">No certificates in wallet.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  </div>
);

/* ─── Main Page ─── */
export default function Certificates() {
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('table'); // 'table' | 'card'

  useEffect(() => {
    const email = localStorage.getItem('userEmail') || 'admin@map.go';
    const role = localStorage.getItem('userRole') || 'ADMIN';
    const headers = { 'X-User-Email': email, 'X-User-Role': role };

    axios.get(`${API_URL}/certificates`, { headers })
      .then(r => setCertificates(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="flex items-center justify-center py-40">
      <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-[#155e75]" />
    </div>
  );

  return (
    <div className="space-y-8 animate-fade-in max-w-6xl mx-auto py-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-black text-gray-800 tracking-tight uppercase">Registry Ledger</h1>
          <p className="text-sm text-gray-500 font-bold uppercase tracking-widest">EECS Guarantee of Origin Portfolio</p>
        </div>
        <div className="flex items-center gap-3">
          {/* View Toggle */}
          <div className="flex border border-gray-200 rounded-sm overflow-hidden shadow-sm">
            <button
              onClick={() => setViewMode('card')}
              className={`p-2.5 flex items-center gap-1.5 text-[10px] font-black uppercase transition-all ${viewMode === 'card' ? 'bg-[#155e75] text-white' : 'bg-white text-gray-400 hover:bg-gray-50'}`}
              title="Card View"
            >
              <Squares2X2Icon className="w-4 h-4" />
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`p-2.5 flex items-center gap-1.5 text-[10px] font-black uppercase transition-all ${viewMode === 'table' ? 'bg-[#155e75] text-white' : 'bg-white text-gray-400 hover:bg-gray-50'}`}
              title="Table View"
            >
              <TableCellsIcon className="w-4 h-4" />
            </button>
          </div>
          <button onClick={() => window.location.href = '/issuance/request'} className="bg-[#155e75] text-white px-8 py-3 rounded-sm text-[11px] font-black uppercase tracking-widest shadow-xl hover:bg-[#0e4e61] transition-all">
            Request Issuance
          </button>
        </div>
      </div>

      {viewMode === 'card' ? (
        <div className="grid grid-cols-1 gap-2">
          {certificates.map(cert => <CertificateCard key={cert.certificate_id} cert={cert} />)}
          {certificates.length === 0 && (
            <div className="p-20 border border-dashed border-gray-200 text-center flex flex-col items-center bg-white">
              <TicketIcon className="w-12 h-12 text-gray-100 mb-6" />
              <h3 className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Electronic Wallet Empty</h3>
              <p className="text-xs text-gray-500 max-w-xs mx-auto mb-8 font-medium">No digital certificates found in the current account ledger.</p>
              <button onClick={() => window.location.href = '/issuance/request'} className="text-[#155e75] font-black text-[10px] uppercase tracking-widest hover:underline">Submit your first issuance request →</button>
            </div>
          )}
        </div>
      ) : (
        <CertificateTable certificates={certificates} />
      )}
    </div>
  );
}
