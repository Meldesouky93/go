import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import {
  CircleStackIcon,
  ArrowsRightLeftIcon,
  BoltIcon,
  CheckBadgeIcon,
  PlusIcon,
  BuildingOffice2Icon,
  DocumentArrowDownIcon,
  ClockIcon,
  ChartBarIcon,
  UserGroupIcon,
  BellIcon,
} from '@heroicons/react/24/outline';

/* ─── Admin Stats Card ─────────────────────── */
const StatCard = ({ title, value, sub, icon: Icon, colorClass }) => (
  <div className="glass-card p-6 rounded-none border-gray-200">
    <div className="flex items-center justify-between mb-2">
      <div className={`p-2 rounded ${colorClass} bg-opacity-10`}>
        <Icon className={`w-6 h-6 ${colorClass}`} />
      </div>
      <span className="text-[10px] font-bold text-gray-400 uppercase">Last 24h</span>
    </div>
    <p className="text-gray-500 text-xs font-bold uppercase tracking-tight mb-1">{title}</p>
    <div className="flex items-baseline gap-2">
      <h3 className="text-2xl font-bold text-gray-900">{value}</h3>
      <span className="text-xs text-gray-400">{sub}</span>
    </div>
  </div>
);

/* ─── Admin Dashboard ──────────────────────── */
function AdminDashboard() {
  const [stats, setStats] = useState({ mwh_issued: 0, active_plants: 0, participants: 0 });
  const [activity, setActivity] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      axios.get('/api/v1/certificates/summary/stats'),
      axios.get('/api/v1/audit?limit=8')
    ]).then(([s, a]) => {
      setStats(s.data);
      setActivity(a.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  const handleExport = () => {
    const data = `Registry Statistics Export\nGenerated: ${new Date().toLocaleString()}\nIssued: ${stats.mwh_issued} MWh\nParticipants: ${stats.participants}\nPlants: ${stats.active_plants}\nStatus: VERIFIED`;
    const blob = new Blob([data], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.download = `Registry_Stats_${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a); a.click();
    window.URL.revokeObjectURL(url); document.body.removeChild(a);
  };

  if (loading) return <div className="py-40 text-center text-gray-400 font-bold uppercase tracking-widest text-xs">Synchronizing Enterprise Hub...</div>;

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between border-b border-gray-200 pb-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 tracking-tight">System Statistics</h1>
          <p className="text-sm text-gray-500 font-medium">Overview of the National Registry State</p>
        </div>
        <button onClick={handleExport} className="btn-grexel text-[11px] uppercase tracking-widest px-8 shadow-md">Generate Report</button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard title="Issued Volume" value={stats.mwh_issued.toLocaleString()} sub="MWh" icon={CircleStackIcon} colorClass="text-blue-600" />
        <StatCard title="Registry Participants" value={stats.participants} sub="Entities" icon={UserGroupIcon} colorClass="text-cyan-600" />
        <StatCard title="Production Assets" value={stats.active_plants} sub="Plants" icon={ChartBarIcon} colorClass="text-[#155e75]" />
        <StatCard title="Hub Status" value="100" sub="%" icon={BellIcon} colorClass="text-emerald-600" />
      </div>

      <div className="glass-card rounded-none border-gray-200 bg-white shadow-sm overflow-hidden">
        <div className="p-4 border-b border-gray-100 font-bold text-gray-700 text-xs uppercase tracking-widest flex items-center gap-2 bg-gray-50/50">
          <ClockIcon className="w-5 h-5 text-gray-400" /> Recently Created Audit Entries
        </div>
        <div className="overflow-x-auto">
          <table className="ent-table">
            <thead><tr><th>Action</th><th>Entity ID</th><th>Timestamp</th><th className="text-right">Status</th></tr></thead>
            <tbody>
              {activity.map(log => (
                <tr key={log.id} className="hover:bg-blue-50/30 transition-colors">
                  <td><span className={`badge ${log.action.includes('ISSUE') ? 'badge-success' : log.action.includes('CANCEL') ? 'badge-warning' : 'badge-info'}`}>{log.action}</span></td>
                  <td className="text-gray-500 font-mono text-[10px] font-bold">{log.entity_id.substring(0, 12)}...</td>
                  <td className="text-gray-400 text-[10px] font-bold tabular-nums">{log.timestamp}</td>
                  <td className="text-right"><span className="text-[10px] text-emerald-600 font-black uppercase tracking-widest">Completed</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* ─── Participant (Company) Dashboard ─────── */
function ParticipantDashboard() {
  const { user } = useAuth();
  const [certs, setCerts] = useState([]);
  const [transfers, setTransfers] = useState([]);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      axios.get('/api/v1/certificates'),
      axios.get('/api/v1/transfers'),
      axios.get('/api/v1/devices'),
    ]).then(([c, t, d]) => {
      setCerts(c.data);
      setTransfers(t.data);
      setDevices(d.data);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="py-40 text-center text-gray-400 font-bold uppercase tracking-widest text-xs">Loading Portfolio...</div>;

  const issuedCerts = certs.filter(c => c.status === 'ISSUED');
  const cancelledCerts = certs.filter(c => c.status === 'CANCELLED');
  const totalMwh = issuedCerts.reduce((s, c) => s + (c.face_value * 100 || 0), 0);
  const pendingTransfers = transfers.filter(t => t.transfer_status === 'PENDING').length;

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-gray-200 pb-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 tracking-tight">Certificate Wallet</h1>
          <p className="text-sm text-gray-500 font-medium">Your Guarantee of Origin Portfolio — EECS v8.0 Compliant</p>
        </div>
        <div className="flex gap-2">
          <Link to="/certificates" className="btn-grexel text-[11px] uppercase tracking-widest px-6 shadow-md flex items-center gap-2">
            <CircleStackIcon className="w-4 h-4" /> View Ledger
          </Link>
          <Link to="/issuance/request" className="btn-grexel text-[11px] uppercase tracking-widest px-6 shadow-md flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700">
            <PlusIcon className="w-4 h-4" /> Request Issuance
          </Link>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-5 rounded-none border-gray-200 text-center">
          <CircleStackIcon className="w-7 h-7 text-blue-600 mx-auto mb-2" />
          <p className="text-2xl font-black text-gray-900">{issuedCerts.length}</p>
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mt-1">Active Certificates</p>
        </div>
        <div className="glass-card p-5 rounded-none border-gray-200 text-center">
          <BoltIcon className="w-7 h-7 text-[#155e75] mx-auto mb-2" />
          <p className="text-2xl font-black text-gray-900">{totalMwh.toLocaleString()}</p>
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mt-1">MWh in Wallet</p>
        </div>
        <div className="glass-card p-5 rounded-none border-gray-200 text-center">
          <ArrowsRightLeftIcon className="w-7 h-7 text-cyan-600 mx-auto mb-2" />
          <p className="text-2xl font-black text-gray-900">{pendingTransfers}</p>
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mt-1">Pending Transfers</p>
        </div>
        <div className="glass-card p-5 rounded-none border-gray-200 text-center">
          <BuildingOffice2Icon className="w-7 h-7 text-emerald-600 mx-auto mb-2" />
          <p className="text-2xl font-black text-gray-900">{devices.length}</p>
          <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mt-1">Registered Plants</p>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          { to: '/transfers/new', icon: ArrowsRightLeftIcon, color: 'bg-cyan-50 border-cyan-200 hover:bg-cyan-100', iconColor: 'text-cyan-600', label: 'Initiate Transfer', sub: 'Send GOs to another registry participant' },
          { to: '/certificates/cancel', icon: CheckBadgeIcon, color: 'bg-emerald-50 border-emerald-200 hover:bg-emerald-100', iconColor: 'text-emerald-600', label: 'Cancel for Disclosure', sub: 'Issue Annex 7 green power statement' },
          { to: '/reports', icon: DocumentArrowDownIcon, color: 'bg-slate-50 border-slate-200 hover:bg-slate-100', iconColor: 'text-slate-600', label: 'Download Report', sub: 'Export compliance and disclosure documents' },
        ].map(action => (
          <Link key={action.to} to={action.to} className={`glass-card p-5 border rounded-none flex items-center gap-4 transition-all group ${action.color}`}>
            <div className={`p-3 rounded-lg bg-white shadow-sm`}>
              <action.icon className={`w-6 h-6 ${action.iconColor}`} />
            </div>
            <div>
              <p className="text-sm font-black text-gray-800 group-hover:text-gray-900">{action.label}</p>
              <p className="text-[10px] text-gray-500 font-medium mt-0.5">{action.sub}</p>
            </div>
          </Link>
        ))}
      </div>

      {/* Recent Certs */}
      <div className="glass-card rounded-none border-gray-200 bg-white shadow-sm overflow-hidden">
        <div className="p-4 border-b border-gray-100 font-bold text-gray-700 text-xs uppercase tracking-widest flex items-center justify-between bg-gray-50/50">
          <div className="flex items-center gap-2"><CircleStackIcon className="w-4 h-4 text-gray-400" /> Recent Certificates</div>
          <Link to="/certificates" className="text-[10px] text-[#155e75] font-black hover:underline uppercase tracking-widest">View All →</Link>
        </div>
        <div className="overflow-x-auto">
          <table className="ent-table">
            <thead><tr><th>GS1 ID</th><th>Status</th><th>Volume</th><th>Issued</th><th className="text-right">Expiry</th></tr></thead>
            <tbody>
              {certs.slice(0, 6).map(c => (
                <tr key={c.certificate_id} className="hover:bg-blue-50/30 transition-colors">
                  <td className="font-mono text-[10px] font-bold text-gray-700">{c.gs1_id}</td>
                  <td><span className={`badge ${c.status === 'ISSUED' ? 'badge-success' : c.status === 'CANCELLED' ? 'badge-warning' : 'badge-info'}`}>{c.status}</span></td>
                  <td className="font-bold text-gray-800">100 MWh</td>
                  <td className="text-gray-400 text-[10px] tabular-nums">{new Date(c.issue_date).toLocaleDateString()}</td>
                  <td className="text-right text-gray-400 text-[10px] tabular-nums">{new Date(c.expiry_date).toLocaleDateString()}</td>
                </tr>
              ))}
              {certs.length === 0 && (
                <tr><td colSpan={5} className="text-center py-8 text-gray-400 text-xs font-bold uppercase">No certificates in wallet. Request an issuance to get started.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

/* ─── Main Export ──────────────────────────── */
export default function Dashboard() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'ADMIN';
  return isAdmin ? <AdminDashboard /> : <ParticipantDashboard />;
}
