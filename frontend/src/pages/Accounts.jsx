import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  UserGroupIcon,
  EnvelopeIcon,
  MapPinIcon,
  CheckBadgeIcon,
  ListBulletIcon,
  Squares2X2Icon,
  MagnifyingGlassIcon,
  EyeIcon,
  CommandLineIcon
} from '@heroicons/react/24/outline';

const AccountDetailModal = ({ account, onClose }) => {
  if (!account) return null;
  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-gray-900/50 backdrop-blur-sm animate-fade-in">
      <div className="glass-card max-w-2xl w-full p-8 rounded-none shadow-2xl border border-gray-200 animate-scale-in bg-white">
        <div className="flex justify-between items-start mb-8">
          <div className="flex gap-4 items-center">
            <div className="w-16 h-16 bg-blue-50 rounded flex items-center justify-center text-[#155e75]">
              <UserGroupIcon className="w-10 h-10" />
            </div>
            <div>
              <h2 className="text-2xl font-bold text-gray-800 uppercase tracking-tight">{account.account_name}</h2>
              <p className="text-[#155e75] font-bold text-sm tracking-tight">{account.account_type}</p>
            </div>
          </div>
          <button onClick={onClose} className="p-2 text-gray-400 hover:text-gray-600 text-2xl font-light">&times;</button>
        </div>

        <div className="grid grid-cols-2 gap-8 py-6 border-y border-gray-100">
          <div>
            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">VAT Number</p>
            <p className="text-gray-800 font-mono font-bold">{account.vat_number || 'N/A'}</p>
          </div>
          <div>
            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Legal Representative</p>
            <p className="text-gray-800 font-bold">{account.legal_representative || 'N/A'}</p>
          </div>
          <div>
            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Registry ID</p>
            <p className="text-gray-800 font-mono font-bold tracking-tighter">{account.account_number}</p>
          </div>
          <div>
            <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-2">Registration Country</p>
            <p className="text-gray-800 font-bold">{account.country_code}</p>
          </div>
        </div>

        <div className="mt-8 flex justify-end">
          <button onClick={onClose} className="px-8 py-3 rounded-sm bg-gray-100 text-gray-600 font-bold hover:bg-gray-200 transition-all text-xs uppercase tracking-widest">Close</button>
        </div>
      </div>
    </div>
  );
};

export default function Accounts() {
  const [accounts, setAccounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState('table');
  const [search, setSearch] = useState('');
  const [selectedAccount, setSelectedAccount] = useState(null);

  useEffect(() => {
    const fetchAccounts = async () => {
      try {
        const response = await axios.get('/api/v1/accounts');
        setAccounts(response.data);
      } catch (error) {
        console.error('Error fetching accounts:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAccounts();
  }, []);

  const handleApprove = async (id) => {
    if (!window.confirm("Verify and approve this account holder for international GO trading?")) return;
    try {
      await axios.put(`/api/v1/accounts/${id}/approve`);
      setAccounts(accounts.map(acc => acc.id === id ? { ...acc, status: 'ACTIVE' } : acc));
    } catch (error) {
      console.error('Approval failed', error);
      alert('Failed to approve account.');
    }
  };

  const filteredAccounts = accounts.filter(acc =>
    acc.account_name.toLowerCase().includes(search.toLowerCase()) ||
    acc.account_number.toLowerCase().includes(search.toLowerCase()) ||
    acc.vat_number?.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) return (
    <div className="flex items-center justify-center py-40">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-[#155e75]" />
    </div>
  );

  return (
    <div className="space-y-8 animate-fade-in">
      {selectedAccount && <AccountDetailModal account={selectedAccount} onClose={() => setSelectedAccount(null)} />}

      <div className="flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 tracking-tight">Registry Participants</h1>
          <p className="text-sm text-gray-500 font-medium">Lifecycle management for International Issuers & Traders</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="relative">
            <MagnifyingGlassIcon className="w-4 h-4 text-gray-400 absolute left-4 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search Participants..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="bg-white border border-gray-300 rounded shadow-sm py-2 pl-12 pr-4 text-gray-700 text-xs outline-none focus:border-[#155e75] transition-all w-64"
            />
          </div>
          <div className="flex p-1 bg-gray-100 rounded border border-gray-200">
            <button
              onClick={() => setViewMode('grid')}
              className={`p-1.5 rounded transition-all ${viewMode === 'grid' ? 'bg-white text-[#155e75] shadow-sm' : 'text-gray-400 hover:text-gray-600'}`}
            >
              <Squares2X2Icon className="w-4 h-4" />
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`p-1.5 rounded transition-all ${viewMode === 'table' ? 'bg-white text-[#155e75] shadow-sm' : 'text-gray-400 hover:text-gray-600'}`}
            >
              <ListBulletIcon className="w-4 h-4" />
            </button>
          </div>
          <button onClick={() => window.location.href = '/register'} className="btn-grexel px-6 py-2 rounded-sm font-black text-white uppercase text-[10px] tracking-widest shadow-sm">
            New Entity
          </button>
        </div>
      </div>

      {viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredAccounts.map((account) => (
            <div key={account.id} className="glass-card p-6 rounded-none border-gray-200 bg-white hover:border-[#155e75]/30 transition-all group">
              <div className="flex items-start justify-between mb-4">
                <div className="bg-blue-50 p-3 rounded text-[#155e75] transition-transform group-hover:scale-110">
                  <UserGroupIcon className="w-8 h-8" />
                </div>
                <div className="flex flex-col items-end">
                  <span className={`badge ${account.status === 'ACTIVE' ? 'badge-success' : 'badge-warning'}`}>
                    {account.status}
                  </span>
                  <p className="text-[9px] text-gray-400 font-bold uppercase tracking-tighter mt-1">{account.account_type}</p>
                </div>
              </div>

              <h3 className="text-lg font-bold text-gray-800 mb-1 tracking-tight">{account.account_name}</h3>
              <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-6">ID: {account.account_number}</p>

              <div className="space-y-4 mb-8">
                <div className="flex items-center gap-3 p-3 bg-gray-50 border border-gray-100">
                  <EnvelopeIcon className="w-4 h-4 text-gray-400" />
                  <span className="text-xs font-bold text-gray-500 truncate">{account.email}</span>
                </div>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-gray-100">
                <div className="flex items-center gap-1.5 opacity-50">
                  <CheckBadgeIcon className={`w-4 h-4 ${account.status === 'ACTIVE' ? 'text-emerald-600' : 'text-gray-400'}`} />
                  <span className="text-[9px] font-black text-gray-400 uppercase tracking-widest">EECS Validated</span>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setSelectedAccount(account)}
                    className="p-1.5 rounded bg-gray-50 text-gray-400 hover:text-[#155e75] hover:bg-blue-50 transition-all border border-gray-200"
                  >
                    <EyeIcon className="w-4 h-4" />
                  </button>
                  {account.status === 'PENDING' && (
                    <button
                      onClick={() => handleApprove(account.id)}
                      className="btn-grexel text-white px-4 py-1.5 rounded-sm text-[10px] uppercase tracking-widest"
                    >
                      Activate
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="glass-card rounded-none overflow-hidden border-gray-200 shadow-sm bg-white">
          <table className="ent-table">
            <thead>
              <tr>
                <th>Member ID</th>
                <th>Legal Name</th>
                <th>Classification</th>
                <th>VAT ID</th>
                <th className="text-center">Status</th>
                <th className="text-right">Operation</th>
              </tr>
            </thead>
            <tbody>
              {filteredAccounts.map((account) => (
                <tr key={account.id} className="hover:bg-blue-50/30 transition-colors">
                  <td className="font-mono text-[11px] text-gray-500">{account.account_number}</td>
                  <td>
                    <div className="flex flex-col">
                      <span className="text-sm font-bold text-gray-800">{account.account_name}</span>
                      <span className="text-[10px] text-gray-400 font-medium">{account.email}</span>
                    </div>
                  </td>
                  <td>
                    <span className="text-[10px] font-bold text-gray-500 uppercase tracking-widest">
                      {account.account_type}
                    </span>
                  </td>
                  <td className="text-xs text-gray-500 font-mono font-bold">
                    {account.vat_number || 'N/A'}
                  </td>
                  <td className="text-center">
                    <span className={`badge ${account.status === 'ACTIVE' ? 'badge-success' : 'badge-warning'}`}>
                      {account.status}
                    </span>
                  </td>
                  <td className="text-right">
                    <div className="flex justify-end gap-2">
                      <button
                        onClick={() => setSelectedAccount(account)}
                        className="p-1.5 bg-gray-50 text-gray-400 hover:text-[#155e75] rounded border border-gray-200"
                      >
                        <EyeIcon className="w-4 h-4" />
                      </button>
                      {account.status === 'PENDING' && (
                        <button
                          onClick={() => handleApprove(account.id)}
                          className="bg-emerald-600 text-white p-1.5 rounded hover:bg-emerald-700 transition-colors"
                          title="Activate Account"
                        >
                          <CheckBadgeIcon className="w-4 h-4" />
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {filteredAccounts.length === 0 && (
        <div className="p-40 border-2 border-dashed border-gray-200 text-center flex flex-col items-center">
          <CommandLineIcon className="w-16 h-16 text-gray-200 mb-6" />
          <h3 className="text-xl font-bold text-gray-400 uppercase tracking-tight">No Participants Found</h3>
          <p className="text-gray-400 mt-2 text-sm">No registry accounts match your search.</p>
        </div>
      )}
    </div>
  );
}
