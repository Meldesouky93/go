import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  ArrowsRightLeftIcon,
} from '@heroicons/react/24/outline';
import { useNavigate } from 'react-router-dom';

const API_URL = '/api/v1';

export default function Transfers() {
  const navigate = useNavigate();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      const email = localStorage.getItem('userEmail') || 'admin@map.go';
      const role = localStorage.getItem('userRole') || 'ADMIN';
      const headers = { 'X-User-Email': email, 'X-User-Role': role };

      try {
        const response = await axios.get(`${API_URL}/transfers`, { headers });
        setHistory(response.data);
      } catch (error) {
        console.error('Error fetching transfers:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  const totalExported = history.reduce((acc, t) => acc + Number(t.amount_mwh || 0), 0);

  if (loading) return (
    <div className="flex items-center justify-center py-40">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-[#155e75]" />
    </div>
  );

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 tracking-tight">Transfer Ledger</h1>
          <p className="text-sm text-gray-500 font-medium">Trace your certificate assets across registries</p>
        </div>
        <button
          onClick={() => navigate('/transfers/new')}
          className="btn-grexel px-6 py-2.5 rounded-sm flex items-center gap-2"
        >
          <ArrowsRightLeftIcon className="w-4 h-4" />
          <span className="text-[11px] uppercase tracking-widest font-black">Initiate Transfer</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        <div className="glass-card p-4 rounded-none border-gray-200 bg-white">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Total Market Volume</p>
          <p className="text-xl font-bold text-gray-800">{totalExported.toLocaleString()} <span className="text-xs font-normal text-gray-400 font-bold uppercase">MWh</span></p>
        </div>
        <div className="glass-card p-4 rounded-none border-gray-200 bg-white">
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-1">Ledger Depth</p>
          <p className="text-xl font-bold text-gray-800">{history.length} <span className="text-xs font-normal text-gray-400 font-bold uppercase">Actions</span></p>
        </div>
      </div>

      <div className="glass-card rounded-none overflow-hidden border-gray-200 bg-white shadow-sm">
        <table className="ent-table">
          <thead>
            <tr>
              <th>Batch ID</th>
              <th>Destination Entity</th>
              <th>Registry Domain</th>
              <th>Volume (MWh)</th>
              <th>Execution Date</th>
              <th className="text-right">Transaction Status</th>
            </tr>
          </thead>
          <tbody>
            {history.map(t => (
              <tr key={t.transfer_id} className="hover:bg-blue-50/30 transition-colors">
                <td className="font-mono text-[10px] text-gray-400 font-bold">{t.transfer_id.substring(0, 8)}...</td>
                <td className="font-bold text-gray-800 text-[11px] uppercase truncate max-w-[150px]" title={t.to_holder_id}>{t.to_holder_name}</td>
                <td className="text-gray-500 font-bold text-[10px]">{t.to_registry}</td>
                <td className="font-bold text-[#155e75]">{t.amount_mwh.toLocaleString()}</td>
                <td className="text-gray-400 text-[11px]">{new Date(t.transfer_date).toLocaleDateString()}</td>
                <td className="text-right flex items-center justify-end gap-2">
                  <button
                    onClick={async () => {
                      const response = await axios.get(`/api/v1/reporting/export/xml/transfer/${t.transfer_id}`, { responseType: 'blob' });
                      const url = window.URL.createObjectURL(new Blob([response.data]));
                      const link = document.createElement('a');
                      link.href = url;
                      link.setAttribute('download', `transfer_${t.transfer_id.substring(0, 8)}.xml`);
                      document.body.appendChild(link);
                      link.click();
                    }}
                    className="text-[10px] font-black uppercase text-gray-400 hover:text-[#155e75] transition-colors border border-gray-200 px-2 py-1 rounded-sm"
                  >
                    XML
                  </button>
                  <span className={`badge ${t.transfer_status === 'COMPLETED' ? 'badge-success' : 'badge-warning'}`}>
                    {t.transfer_status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        {history.length === 0 && (
          <div className="p-20 text-center text-gray-400 italic text-xs uppercase tracking-widest font-black">
            No registered transfers found in the domain ledger.
          </div>
        )}
      </div>
    </div>
  );
}
