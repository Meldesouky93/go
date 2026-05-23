import React from 'react';
import {
    BookOpenIcon,
    QuestionMarkCircleIcon,
    ShieldCheckIcon,
    AcademicCapIcon,
    ChevronRightIcon
} from '@heroicons/react/24/outline';

const HelpCard = ({ title, desc, icon: Icon }) => (
    <div className="glass-card p-6 rounded-none border-gray-200 bg-white hover:border-[#155e75] transition-all group flex flex-col items-start shadow-sm">
        <div className="w-12 h-12 bg-blue-50 rounded flex items-center justify-center text-[#155e75] mb-6 group-hover:scale-110 transition-transform">
            <Icon className="w-6 h-6" />
        </div>
        <h3 className="text-sm font-bold text-gray-800 uppercase tracking-tight mb-2">{title}</h3>
        <p className="text-xs text-gray-500 leading-relaxed mb-6 flex-1 font-medium">{desc}</p>
        <button className="flex items-center gap-2 text-[10px] font-black text-[#155e75] uppercase tracking-widest hover:underline">
            Read Module <ChevronRightIcon className="w-3 h-3" />
        </button>
    </div>
);

export default function HelpCenter() {
    return (
        <div className="space-y-8 animate-fade-in max-w-6xl">
            <div className="border-b border-gray-200 pb-4">
                <h1 className="text-3xl font-bold text-gray-800 tracking-tight">Technical Knowledge Hub</h1>
                <p className="text-sm text-gray-500 font-medium">Official documentation for EECS Registry Administration & Participant Workflows</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <HelpCard
                    title="Getting Started"
                    desc="Overview of the electronic registry lifecycle and account onboarding protocols."
                    icon={AcademicCapIcon}
                />
                <HelpCard
                    title="Asset Registration"
                    desc="Technical guidelines for production plant certification and GSRN assignment."
                    icon={ShieldCheckIcon}
                />
                <HelpCard
                    title="Transfer Protocols"
                    desc="Routing certificate bundles via the inter-registry Hub (AIB Interconnect)."
                    icon={BookOpenIcon}
                />
                <HelpCard
                    title="Compliance API"
                    desc="Integrating your enterprise system with the MAP GO data architecture."
                    icon={QuestionMarkCircleIcon}
                />
            </div>

            <div className="p-10 bg-gray-900 rounded-none text-white relative overflow-hidden">
                <div className="absolute right-0 top-0 bottom-0 w-1/2 bg-white/5 skew-x-12 transform" />
                <div className="relative z-10 flex flex-col md:flex-row justify-between items-center gap-8">
                    <div>
                        <h2 className="text-xl font-bold uppercase tracking-tight mb-2 italic">Standardized EECS Documentation</h2>
                        <p className="text-sm text-gray-400 max-w-xl font-medium leading-relaxed">
                            Access the complete WikiHow for Guarantee of Origin lifecycles, including detailed breakdown of energy source codes, technology clusters, and regulatory disclosure standards.
                        </p>
                    </div>
                    <button className="bg-white text-gray-900 px-10 py-3 rounded-sm text-[11px] font-black uppercase tracking-widest hover:bg-gray-100 transition-all shadow-xl">
                        Access WikiHow
                    </button>
                </div>
            </div>
        </div>
    );
}
