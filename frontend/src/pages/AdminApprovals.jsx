import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
    ClipboardDocumentCheckIcon,
    CheckCircleIcon,
    XCircleIcon,
    EyeIcon,
    BuildingOfficeIcon,
    BoltIcon
} from '@heroicons/react/24/outline';

const API_URL = '/api/v1';

export default function AdminApprovals() {
    const [items, setItems] = useState([]);
    const [loading, setLoading] = useState(true);

    const fetchData = async () => {
        setLoading(true);
        try {
            const [accountsRes, devicesRes] = await Promise.all([
                axios.get(`${API_URL}/accounts/status/pending`),
                axios.get(`${API_URL}/devices/status/pending`)
            ]);

            const formattedAccounts = accountsRes.data.map(a => ({
                id: a.id,
                type: 'COMPANY',
                name: a.account_name,
                owner: a.legal_representative || 'Unknown',
                date: new Date(a.created_at).toLocaleDateString()
            }));

            const formattedDevices = devicesRes.data.map(d => ({
                id: d.id,
                type: 'DEVICE',
                name: d.device_name,
                owner: d.owner_name || 'System Entity',
                date: new Date(d.created_at).toLocaleDateString()
            }));

            setItems([...formattedAccounts, ...formattedDevices]);
        } catch (error) {
            console.error('Error fetching approval queue:', error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
    }, []);

    const handleApprove = async (id, type) => {
        try {
            const endpoint = type === 'COMPANY' ? 'accounts' : 'devices';
            await axios.put(`${API_URL}/${endpoint}/${id}/approve`);
            setItems(items.filter(item => item.id !== id));
        } catch (error) {
            alert('Failed to approve item.');
        }
    };

    if (loading) return (
        <div className="flex items-center justify-center py-40">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-[#155e75]" />
        </div>
    );

    return (
        <div className="space-y-6 animate-fade-in">
            <div className="flex items-center justify-between border-b border-gray-200 pb-4">
                <div>
                    <h1 className="text-2xl font-bold text-gray-800 tracking-tight">Approval Queue</h1>
                    <p className="text-sm text-gray-400 font-bold uppercase tracking-widest mt-1">Regulator Oversight & Compliance Monitoring</p>
                </div>
                <div className="flex bg-gray-100 rounded p-1 border border-gray-200 shadow-sm">
                    <button className="px-4 py-1.5 rounded-sm bg-white text-[#155e75] text-[10px] font-black uppercase tracking-widest shadow-sm">Pending ({items.length})</button>
                    <button className="px-4 py-1.5 rounded-sm text-gray-500 text-[10px] font-black uppercase tracking-widest hover:text-[#155e75]">History</button>
                </div>
            </div>

            <div className="glass-card rounded-none overflow-hidden border-gray-200 bg-white shadow-sm">
                <table className="ent-table">
                    <thead>
                        <tr>
                            <th>Type</th>
                            <th>Entity Name</th>
                            <th>Submitted By</th>
                            <th>Submission Date</th>
                            <th className="text-right">Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items.map(item => (
                            <tr key={item.id} className="hover:bg-blue-50/30 transition-colors">
                                <td>
                                    <span className={`badge ${item.type === 'DEVICE' ? 'badge-info' : 'badge-warning'}`}>
                                        {item.type}
                                    </span>
                                </td>
                                <td className="font-bold text-gray-800 text-[11px] uppercase tracking-tight">{item.name}</td>
                                <td className="text-gray-500 text-xs font-medium">{item.owner.substring(0, 20)}</td>
                                <td className="text-gray-400 text-[11px] font-bold">{item.date}</td>
                                <td className="text-right">
                                    <div className="flex justify-end gap-2">
                                        <button
                                            onClick={() => handleApprove(item.id, item.type)}
                                            className="bg-emerald-600 text-white px-4 py-1.5 rounded-sm text-[10px] font-black uppercase tracking-widest hover:bg-emerald-700 transition-all shadow-sm"
                                        >
                                            Approve
                                        </button>
                                        <button className="bg-red-50 text-red-600 px-4 py-1.5 rounded-sm text-[10px] font-black uppercase tracking-widest hover:bg-red-100 transition-all border border-red-100">
                                            Reject
                                        </button>
                                    </div>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>

                {items.length === 0 && (
                    <div className="p-20 text-center flex flex-col items-center justify-center text-gray-400 uppercase tracking-widest font-black text-xs italic">
                        <ClipboardDocumentCheckIcon className="w-12 h-12 text-gray-100 mb-4" />
                        Queue is currently empty
                    </div>
                )}
            </div>
        </div>
    );
}
