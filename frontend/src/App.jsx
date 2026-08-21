import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './hooks/useAuth';
import MainLayout from './layouts/MainLayout';
import ProtectedRoute from './components/ProtectedRoute';

// Application Pages
import Landing from './pages/Landing';
import Login from './pages/Login';
import Signup from './pages/Signup';
import Dashboard from './pages/Dashboard';
import CreateCase from './pages/CreateCase';
import CaseDetails from './pages/CaseDetails';
import EvidenceUpload from './pages/EvidenceUpload';
import Timeline from './pages/Timeline';
import Analysis from './pages/Analysis';
import Report from './pages/Report';

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route element={<MainLayout />}>
          {/* Public Routes */}
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />

          {/* Protected Routes (Authentication Required) */}
          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/cases/new" element={<CreateCase />} />
            <Route path="/cases/:id" element={<CaseDetails />} />
            <Route path="/cases/:id/evidence" element={<EvidenceUpload />} />
            <Route path="/cases/:id/timeline" element={<Timeline />} />
            <Route path="/cases/:id/analysis" element={<Analysis />} />
            <Route path="/cases/:id/report" element={<Report />} />
          </Route>

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </AuthProvider>
  );
}
