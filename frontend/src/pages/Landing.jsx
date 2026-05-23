import React, { useEffect, useState } from 'react';
import axios from 'axios';
import {
  ShieldCheckIcon,
  GlobeEuropeAfricaIcon,
  CircleStackIcon,
  DocumentMagnifyingGlassIcon,
  ArrowRightIcon,
  ChartBarIcon
} from '@heroicons/react/24/outline';
import i18n from '../i18n';

const Feature = ({ icon: Icon, title, desc }) => (
  <div className="flex gap-6 p-8 bg-white border border-gray-100 hover:border-[#155e75]/30 transition-all group shadow-sm">
    <div className="w-14 h-14 bg-gray-50 rounded-sm flex items-center justify-center text-[#155e75] group-hover:bg-[#155e75] group-hover:text-white transition-all shadow-inner">
      <Icon className="w-7 h-7" />
    </div>
    <div className="flex-1">
      <h3 className="text-sm font-black text-gray-800 uppercase tracking-widest mb-2">{title}</h3>
      <p className="text-xs text-gray-500 leading-relaxed font-medium">{desc}</p>
    </div>
  </div>
);

export default function Landing() {
  const [stats, setStats] = useState({
    mwh_issued: 0,
    active_plants: 0,
    participants: 0
  });

  useEffect(() => {
    axios.get('/api/v1/certificates/summary/stats')
      .then(res => {
        setStats(res.data);
      })
      .catch(err => console.error('Stats fetch failed', err));
  }, []);

  const t = i18n.t;

  return (
    <div className="min-h-screen bg-[#f8fafc] text-gray-800">
      {/* Heavy Industrial Hero */}
      <section className="bg-white border-b border-gray-200 py-32 relative overflow-hidden">
        <div className="absolute inset-0 opacity-[0.03] pointer-events-none" style={{ backgroundImage: 'radial-gradient(#155e75 1px, transparent 1px)', backgroundSize: '30px 30px' }}></div>
        <div className="max-w-6xl mx-auto px-6 relative z-10">
          <div className="flex flex-col lg:flex-row items-center gap-20">
            <div className="flex-1 space-y-10">
              <h1 className="text-6xl md:text-7xl font-black text-gray-900 tracking-tighter leading-[0.95]">
                NATIONAL <br />
                <span className="text-[#155e75] italic">TRUST</span> ARCHITECTURE
              </h1>
              <p className="text-lg text-gray-500 max-w-xl font-medium leading-relaxed">
                MAP GO is the primary issuance and tracking infrastructure for Guarantees of Origin.
                Engineered for strict regulatory compliance and AIB International Hub interoperability.
              </p>
              <div className="flex gap-4">
                <button
                  onClick={() => window.location.href = '/login'}
                  className="bg-[#155e75] text-white px-10 py-4 font-black uppercase text-xs tracking-widest shadow-xl hover:bg-[#0e4e61] transition-all flex items-center gap-3"
                >
                  Access Terminal <ArrowRightIcon className="w-4 h-4" />
                </button>
                <button
                  onClick={() => window.location.href = '/register'}
                  className="bg-white border border-gray-200 text-gray-600 px-10 py-4 font-black uppercase text-xs tracking-widest hover:bg-gray-50 transition-all"
                >
                  Request Application
                </button>
              </div>
            </div>
            <div className="hidden lg:block flex-1">
              <div className="relative">
                <div className="absolute -inset-4 border border-gray-100 rounded-sm rotate-3 opacity-50"></div>
                <div className="absolute -inset-4 border border-gray-200 rounded-sm -rotate-3 opacity-30"></div>
                <div className="bg-white border-4 border-gray-100 p-2 shadow-2xl relative">
                  <img
                    src="/registry_dashboard.png"
                    alt="Registry Interface"
                    className="w-full grayscale-0 opacity-100 contrast-100 shadow-lg"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Industrial Key Figures */}
      <section className="py-24 border-b border-gray-200 bg-gray-50/50">
        <div className="max-w-6xl mx-auto px-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
            <div>
              <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-4">Domain volume</p>
              <h2 className="text-5xl font-black text-gray-900 tracking-tighter tabular-nums">{(stats.mwh_issued / 1000).toFixed(1)} <span className="text-lg font-bold text-gray-400 uppercase">GWh</span></h2>
              <div className="w-20 h-1 bg-[#155e75] mt-4"></div>
            </div>
            <div>
              <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-4">Certified Facilities</p>
              <h2 className="text-5xl font-black text-gray-900 tracking-tighter tabular-nums">{stats.active_plants} <span className="text-lg font-bold text-gray-400 uppercase">Plants</span></h2>
              <div className="w-20 h-1 bg-indigo-500 mt-4"></div>
            </div>
            <div>
              <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-4">Market Participants</p>
              <h2 className="text-5xl font-black text-gray-900 tracking-tighter tabular-nums">{stats.participants} <span className="text-lg font-bold text-gray-400 uppercase">Entities</span></h2>
              <div className="w-20 h-1 bg-emerald-500 mt-4"></div>
            </div>
          </div>
        </div>
      </section>

      {/* Compliance Framework */}
      <section className="py-32">
        <div className="max-w-6xl mx-auto px-6">
          <div className="mb-20">
            <h2 className="text-3xl font-black text-gray-900 tracking-tighter uppercase mb-2">Governance Framework</h2>
            <div className="w-12 h-1 bg-[#155e75] mb-6"></div>
            <p className="text-gray-500 font-medium italic">Standardized European Energy Certificate System (EECS) Standards</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-px bg-gray-200 border border-gray-200 overflow-hidden shadow-xl">
            <Feature
              icon={ShieldCheckIcon}
              title="Immutable Provenance"
              desc="Every MWh is tracked from generation to consumption using GS1 standardized range identifiers, ensuring 0% risk of double-counting."
            />
            <Feature
              icon={GlobeEuropeAfricaIcon}
              title="Interoperability"
              desc="Full alignment with the AIB Hub Fact Sheets (04/05/16) for automated cross-border certificate transfers."
            />
            <Feature
              icon={CircleStackIcon}
              title="Liquidity Infrastructure"
              desc="Enabling high-frequency trading and bulk cancellations with automated bilingual attestation generation."
            />
            <Feature
              icon={DocumentMagnifyingGlassIcon}
              title="Regulatory Oversight"
              desc="Complete audit trails for competent authorities, ensuring transparency in national energy mix disclosures."
            />
          </div>
        </div>
      </section>

      {/* Industrial Footer */}
      <footer className="bg-white border-t border-gray-200 py-12">
        <div className="max-w-6xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-8">
          <div className="flex items-center gap-4">
            <div className="w-8 h-8 bg-[#155e75] rounded-sm shadow-md"></div>
            <span className="text-xl font-black text-gray-900 tracking-tighter">MAP GO <span className="text-gray-300 font-light ml-1">REGISTRY</span></span>
          </div>
          <p className="text-[10px] font-black text-gray-400 uppercase tracking-widest leading-relaxed text-center md:text-right">
            © 2026 <a href="https://solutions.mapcure.com" target="_blank" rel="noreferrer" className="text-[#155e75] hover:underline">MAP</a>. All Rights Reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
