import React, { useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import "@/index.css";
import { AuthProvider } from "@/contexts/AuthContext";
import ProtectedRoute from "@/components/ProtectedRoute";
import Layout from "@/components/Layout";
import Login from "@/pages/Login";
import Dashboard from "@/pages/Dashboard";
import Orders from "@/pages/Orders";
import Coupon from "@/pages/Coupon";
import Payments from "@/pages/Payments";
import Campaigns from "@/pages/Campaigns";
import Materials from "@/pages/Materials";
import Ranking from "@/pages/Ranking";
import Profile from "@/pages/Profile";
import AdminHome from "@/pages/admin/AdminHome";
import AdminBerezetes from "@/pages/admin/AdminBerezetes";
import AdminCampaigns from "@/pages/admin/AdminCampaigns";
import AdminMaterials from "@/pages/admin/AdminMaterials";
import AdminPayments from "@/pages/admin/AdminPayments";
import ResetPassword from "@/pages/ResetPassword";
import ForgotPassword from "@/pages/ForgotPassword";
import AdminReports from "@/pages/admin/AdminReports";
import { Toaster } from "@/components/ui/sonner";

function App() {
  useEffect(() => {
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/service-worker.js").catch(() => {});
    }
  }, []);
  return (
    <div className="App">
      <BrowserRouter>
        <AuthProvider>
          <Toaster position="top-right" />
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/reset-password" element={<ResetPassword />} />
            <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/orders" element={<Orders />} />
              <Route path="/coupon" element={<Coupon />} />
              <Route path="/payments" element={<Payments />} />
              <Route path="/campaigns" element={<Campaigns />} />
              <Route path="/materials" element={<Materials />} />
              <Route path="/ranking" element={<Ranking />} />
              <Route path="/profile" element={<Profile />} />
            </Route>
            <Route element={<ProtectedRoute adminOnly><Layout /></ProtectedRoute>}>
              <Route path="/admin" element={<AdminHome />} />
              <Route path="/admin/berezetes" element={<AdminBerezetes />} />
              <Route path="/admin/campaigns" element={<AdminCampaigns />} />
              <Route path="/admin/materials" element={<AdminMaterials />} />
              <Route path="/admin/orders" element={<Orders />} />
              <Route path="/admin/payments" element={<AdminPayments />} />
              <Route path="/admin/reports" element={<AdminReports />} />
            </Route>
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </div>
  );
}

export default App;
