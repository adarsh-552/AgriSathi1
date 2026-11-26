import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import DashboardLayout from '../layouts/DashboardLayout';
import LoginPage from '../pages/LoginPage';
import FarmerDashboardPage from '../pages/FarmerDashboardPage';
import CropLifecyclePage from '../pages/CropLifecyclePage';
import MandiMarketsPage from '../pages/MandiMarketsPage';
import SchemesPage from '../pages/SchemesPage';
import KnowledgeBasePage from '../pages/KnowledgeBasePage';
import QuestionsPage from '../pages/QuestionsPage';
import NotificationsPage from '../pages/NotificationsPage';
import ProfilePage from '../pages/ProfilePage';
import ExpertDashboardPage from '../pages/ExpertDashboardPage';
import AdminDashboardPage from '../pages/AdminDashboardPage';
import { LoadingSkeleton } from '../components/ui';

function ProtectedRoute({ children, allowedRoles }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
        <div className="w-full max-w-md">
          <LoadingSkeleton rows={3} />
        </div>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/dashboard" replace />;
  }

  return children;
}

export default function AppRoutes() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard" element={<FarmerDashboardPage />} />
          <Route path="crops" element={<CropLifecyclePage />} />
          <Route path="markets" element={<MandiMarketsPage />} />
          <Route path="schemes" element={<SchemesPage />} />
          <Route path="knowledge" element={<KnowledgeBasePage />} />
          <Route path="qa" element={<QuestionsPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="profile" element={<ProfilePage />} />
          <Route
            path="expert"
            element={
              <ProtectedRoute allowedRoles={['expert', 'admin']}>
                <ExpertDashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="admin"
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <AdminDashboardPage />
              </ProtectedRoute>
            }
          />
        </Route>
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
