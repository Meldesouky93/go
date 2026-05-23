import React, { useState, useEffect } from 'react';
import {
  PlusIcon,
  LockClosedIcon,
  MagnifyingGlassIcon,
  ListBulletIcon,
  Squares2X2Icon,
} from '@heroicons/react/24/outline';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

export default function Devices() {
  const navigate = useNavigate();
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');

  useEffect(() => {
    const email = localStorage.getItem('userEmail') || 'admin@map.go';
    const role = localStorage.getItem('userRole') || 'ADMIN';
    const headers = { 'X-User-Email': email, 'X-User-Role': role };

    axios.get('/api/v1/devices', { headers })
      .then(res => setDevices(res.data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const handleRefresh = async () => {
    setLoading(true);
    const email = localStorage.getItem('userEmail') || 'admin@map.go';
    const role = localStorage.getItem('userRole') || 'ADMIN';
    const headers = { 'X-User-Email': email, 'X-User-Role': role };

    try {
      const res = await axios.get('/api/v1/devices', { headers });
      setDevices(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleClearSorts = () => {
    setSearch('');
  };

  const filteredDevices = devices.filter(d =>
    d.device_name.toLowerCase().includes(search.toLowerCase()) ||
    d.gsrn?.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) return (
    <div className="flex items-center justify-center py-40">
      <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-[#155e75]" />
    </div>
  );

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

  const mapTech = (code) => {
    const map = {
      'T010000': 'Solar Photovoltaic',
      'T020000': 'Wind Power',
      'T030000': 'Hydro Electric',
      'T030100': 'Hydro Run-of-river',
      'F01010101': 'Photovoltaic',
    };
    return map[code] || code;
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800 tracking-tight text-shadow-sm">Production Plants</h1>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <button
              onClick={handleClearSorts}
              className="text-[10px] text-gray-400 font-black uppercase tracking-widest hover:text-[#155e75] transition-colors"
            >
              Clear all sortings
            </button>
            <span className="text-gray-200">|</span>
            <button
              onClick={handleRefresh}
              className="text-[10px] text-gray-400 font-black uppercase tracking-widest hover:text-[#155e75] transition-colors"
            >
              Refresh grid
            </button>
          </div>
          <button
            onClick={() => navigate('/devices/register')}
            className="btn-grexel text-[11px] uppercase tracking-widest px-6 py-2.5 rounded-sm shadow-md"
          >
            Register production device
          </button>
        </div>
      </div>

      <div className="glass-card rounded-none border-gray-200">
        <div className="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <div className="relative w-64">
            <MagnifyingGlassIcon className="w-4 h-4 text-gray-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search plants..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-1.5 text-xs border border-gray-300 rounded outline-none focus:border-[#155e75]"
            />
          </div>
          <div className="flex items-center gap-2">
            <ListBulletIcon className="w-5 h-5 text-[#155e75]" />
            <Squares2X2Icon className="w-5 h-5 text-gray-300" />
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="ent-table">
            <thead>
              <tr>
                <th className="w-8 px-4 text-center">
                  <input type="checkbox" className="rounded border-gray-300" />
                </th>
                <th className="cursor-pointer">Name <span className="text-[10px]">↑↓</span></th>
                <th className="cursor-pointer">GSRN <span className="text-[10px]">↑↓</span></th>
                <th className="cursor-pointer">Status <span className="text-[10px]">↑↓</span></th>
                <th className="text-center">Locked</th>
                <th>Energy Source</th>
                <th>Technology</th>
                <th>Grid Reference</th>
                <th>Owner / Registrant</th>
              </tr>
            </thead>
            <tbody>
              {filteredDevices.map((device) => (
                <tr
                  key={device.id}
                  className="hover:bg-blue-50/30 transition-colors cursor-pointer"
                  onClick={() => navigate(`/devices/${device.id}`)}
                >
                  <td className="px-4 text-center">
                    <input type="checkbox" className="rounded border-gray-300" />
                  </td>
                  <td className="font-semibold text-blue-600 hover:underline cursor-pointer">
                    {device.device_name}
                  </td>
                  <td className="font-mono text-gray-500 text-[11px]">{device.gsrn || 'N/A'}</td>
                  <td>
                    <span className={`badge ${device.status === 'QUALIFIED' ? 'badge-success' : 'badge-warning'}`}>
                      {device.status === 'QUALIFIED' ? 'Active' : device.status}
                    </span>
                  </td>
                  <td className="text-center">
                    <LockClosedIcon className="w-4 h-4 text-gray-300 mx-auto" />
                  </td>
                  <td className="text-[10px] uppercase font-black text-gray-800">{mapSource(device.energy_source_code)}</td>
                  <td className="text-[10px] uppercase font-black text-[#155e75]">{mapTech(device.technology_code)}</td>
                  <td className="text-gray-500 text-[10px] uppercase font-black">{device.grid_reference || 'National Grid'}</td>
                  <td className="text-gray-800 text-[10px] uppercase font-black truncate max-w-[200px]" title={device.owner_id}>{device.owner_name}</td>
                </tr>
              ))}
              {filteredDevices.length === 0 && (
                <tr>
                  <td colSpan="10" className="py-20 text-center text-gray-400 italic">
                    No production devices found in the selected domain.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="p-4 border-t border-gray-100 bg-gray-50/50 flex justify-between items-center text-[11px] text-gray-500">
          <div>
            1 - {filteredDevices.length} of {filteredDevices.length} items
          </div>
          <div className="flex items-center gap-4">
            <span>Items per page: 20</span>
            <div className="flex gap-2">
              <button className="px-2 py-1 border border-gray-300 rounded bg-white disabled:opacity-50" disabled>«</button>
              <button className="px-2 py-1 border border-gray-300 rounded bg-white font-bold text-[#155e75]">1</button>
              <button className="px-2 py-1 border border-gray-300 rounded bg-white disabled:opacity-50" disabled>»</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
