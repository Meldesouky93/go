import React, { useEffect, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation, Navigate } from 'react-router-dom';
import axios from 'axios';

// Components
import Dashboard from './pages/Dashboard';
import Certificates from './pages/Certificates';
import Accounts from './pages/Accounts';
import Devices from './pages/Devices';
import DeviceDetails from './pages/DeviceDetails';
import Reports from './pages/Reports';
import Transfers from './pages/Transfers';
import Landing from './pages/Landing';
import KYC from './pages/KYC';
import RegisterDevice from './pages/RegisterDevice';
import IssuanceRequest from './pages/IssuanceRequest';
import TransferWizard from './pages/TransferWizard';
import CancellationRequest from './pages/CancellationRequest';
import AdminApprovals from './pages/AdminApprovals';
import AuditLog from './pages/AuditLog';
import HubMonitor from './pages/HubMonitor';
import Login from './pages/Login';
import MyAccount from './pages/MyAccount';
import Navigation from './components/Navigation';
import Header from './components/Header';
import HelpCenter from './pages/HelpCenter';

import { AuthProvider, useAuth } from './context/AuthContext';

const ProtectedRoute = ({ children, roles = [] }) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) return null;

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (roles.length > 0 && !roles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
};

const Layout = ({ children }) => {
  const location = useLocation();
  const { user } = useAuth();
  const isPublicPage = location.pathname === '/' || location.pathname === '/register' || location.pathname === '/login';

  return (
    <div className="h-screen bg-[#f1f5f9] flex flex-col overflow-hidden">
      <Header />
      <div className="flex flex-1 overflow-hidden">
        {!isPublicPage && user && <Navigation />}
        <main className={`flex-1 overflow-y-auto ${isPublicPage ? 'w-full' : 'p-8'}`}>
          <div className="max-w-[1600px] mx-auto min-h-full">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
};

function App() {
  const [apiHealth, setApiHealth] = useState(true);

  useEffect(() => {
    const checkAPI = async () => {
      try {
        await axios.get(`/health`);
        setApiHealth(true);
      } catch (error) {
        setApiHealth(false);
      }
    };
    checkAPI();
  }, []);

  return (
    <AuthProvider>
      <Router>
        <Layout>
          {!apiHealth && (
            <div className="m-6 bg-red-500/10 border border-red-500/20 text-red-500 px-4 py-3 rounded-xl animate-fade-in text-sm font-bold flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
              Backend API Disconnected. Some features may be unavailable.
            </div>
          )}
          <Routes>
            <Route path="/" element={<Landing />} />
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<KYC />} />
            <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
            <Route path="/reports" element={<ProtectedRoute><Reports /></ProtectedRoute>} />
            <Route path="/certificates" element={<ProtectedRoute><Certificates /></ProtectedRoute>} />
            <Route path="/certificates/cancel" element={<ProtectedRoute><CancellationRequest /></ProtectedRoute>} />
            <Route path="/issuance/request" element={<ProtectedRoute><IssuanceRequest /></ProtectedRoute>} />
            <Route path="/transfers" element={<ProtectedRoute><Transfers /></ProtectedRoute>} />
            <Route path="/transfers/new" element={<ProtectedRoute><TransferWizard /></ProtectedRoute>} />
            <Route path="/my-account" element={<ProtectedRoute><MyAccount /></ProtectedRoute>} />
            <Route path="/devices" element={<ProtectedRoute><Devices /></ProtectedRoute>} />
            <Route path="/devices/:id" element={<ProtectedRoute><DeviceDetails /></ProtectedRoute>} />
            <Route path="/devices/register" element={<ProtectedRoute><RegisterDevice /></ProtectedRoute>} />
            <Route path="/help-center" element={<ProtectedRoute><HelpCenter /></ProtectedRoute>} />
            <Route path="/accounts" element={<ProtectedRoute roles={['ADMIN']}><Accounts /></ProtectedRoute>} />
            <Route path="/admin/approvals" element={<ProtectedRoute roles={['ADMIN']}><AdminApprovals /></ProtectedRoute>} />
            <Route path="/admin/audit" element={<ProtectedRoute roles={['ADMIN']}><AuditLog /></ProtectedRoute>} />
            <Route path="/admin/hub" element={<ProtectedRoute roles={['ADMIN']}><HubMonitor /></ProtectedRoute>} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Layout>
      </Router>
    </AuthProvider>
  );
}

export default App;
