import React from 'react';
import { BrowserRouter, Routes, Route, Navigate, Outlet } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Layout from './components/Layout';
import Login from './pages/Login';
import PatientList from './pages/PatientList';
import PatientProfile from './pages/PatientProfile';
import CreatePatient from './pages/CreatePatient';
import UserManagement from './pages/UserManagement';

const AdminRoute = () => {
  const role = localStorage.getItem("role");
  return role === "admin" ? <Outlet /> : <Navigate to="/" replace />;
};

function App() {
  return (
    <BrowserRouter>
      <Toaster position="bottom-right" reverseOrder={false} />
      <Routes>
        <Route path="/login" element={<Login />} />
        
        <Route path="/" element={<Layout />}>
          <Route index element={<PatientList />} />
          <Route path="patients/new" element={<CreatePatient />} />
          <Route path="patients/:id" element={<PatientProfile />} />
          
          {/* Admin only routes */}
          <Route element={<AdminRoute />}>
            <Route path="users" element={<UserManagement />} />
          </Route>
          
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;