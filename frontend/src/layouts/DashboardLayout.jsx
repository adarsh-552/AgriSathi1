import { useState } from 'react';
import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import {
  Bell,
  BookOpen,
  ClipboardCheck,
  Landmark,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareText,
  ShieldCheck,
  Sprout,
  TrendingUp,
  UserCircle2,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { GENERATED_IMAGES } from '../utils/formatters';
import { SafeImage } from '../components/ui';

export default function DashboardLayout() {
  const { t, i18n } = useTranslation();
  const { user, logout, previewMode, switchPreviewRole } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();

  const toggleLanguage = (lang) => {
    i18n.changeLanguage(lang);
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const navItems = [
    { to: '/dashboard', label: t('nav.dashboard'), icon: LayoutDashboard, roles: ['farmer', 'expert', 'admin'] },
    { to: '/crops', label: t('nav.crops'), icon: Sprout, roles: ['farmer', 'expert', 'admin'] },
    { to: '/markets', label: t('nav.markets'), icon: TrendingUp, roles: ['farmer', 'expert', 'admin'] },
    { to: '/schemes', label: t('nav.schemes'), icon: Landmark, roles: ['farmer', 'expert', 'admin'] },
    { to: '/knowledge', label: t('nav.knowledge'), icon: BookOpen, roles: ['farmer', 'expert', 'admin'] },
    { to: '/qa', label: t('nav.qa'), icon: MessageSquareText, roles: ['farmer', 'expert', 'admin'] },
    { to: '/notifications', label: t('nav.notifications'), icon: Bell, roles: ['farmer', 'expert', 'admin'] },
    { to: '/expert', label: t('nav.expertPanel'), icon: ClipboardCheck, roles: ['expert', 'admin'] },
    { to: '/admin', label: t('nav.adminPanel'), icon: ShieldCheck, roles: ['admin'] },
    { to: '/profile', label: t('nav.profile'), icon: UserCircle2, roles: ['farmer', 'expert', 'admin'] },
  ];

  const visibleItems = navItems.filter((item) => item.roles.includes(user?.role || 'farmer'));

  const currentNav = visibleItems.find((item) => location.pathname.startsWith(item.to));
  const breadcrumbLabel = currentNav?.label || t('nav.dashboard');

  const avatarSrc =
    user?.role === 'expert' ? GENERATED_IMAGES.expertAvatar : GENERATED_IMAGES.farmerAvatar;

  const sidebarContent = (
    <div className="flex flex-col h-full bg-emerald-950 text-emerald-50">
      <div className="h-16 px-5 flex items-center justify-between border-b border-emerald-900">
        <NavLink
          to="/dashboard"
          className="text-lg font-semibold tracking-tight text-white whitespace-nowrap shrink-0 flex items-center gap-2"
        >
          <Sprout className="w-5 h-5 text-emerald-300" />
          <span>AgriSathi</span>
        </NavLink>
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="lg:hidden p-1.5 rounded-lg text-emerald-200 hover:bg-emerald-900"
          aria-label="Close navigation"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {visibleItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              onClick={() => setMobileOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors whitespace-nowrap ${
                  isActive
                    ? 'bg-emerald-800 text-white'
                    : 'text-emerald-100/85 hover:bg-emerald-900 hover:text-white'
                }`
              }
            >
              <Icon className="w-4 h-4 shrink-0" />
              <span className="truncate">{item.label}</span>
            </NavLink>
          );
        })}
      </nav>

      <div className="p-4 border-t border-emerald-900 space-y-3">
        {previewMode && (
          <div className="bg-emerald-900/70 rounded-lg p-2.5">
            <div className="text-xs font-medium text-emerald-200 mb-1.5">
              UI Preview Role
            </div>
            <div className="grid grid-cols-3 gap-1">
              {['farmer', 'expert', 'admin'].map((r) => (
                <button
                  key={r}
                  type="button"
                  onClick={() => switchPreviewRole(r)}
                  className={`px-2 py-1 text-xs font-medium rounded capitalize transition-colors ${
                    user?.role === r
                      ? 'bg-white text-emerald-950'
                      : 'text-emerald-100 hover:bg-emerald-800'
                  }`}
                >
                  {r}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="flex items-center gap-3">
          <SafeImage
            src={avatarSrc}
            alt={user?.full_name || 'User'}
            className="w-9 h-9 rounded-lg object-cover shrink-0 border border-emerald-800"
            fallbackTitle={user?.full_name?.slice(0, 2) || 'AS'}
          />
          <div className="min-w-0 flex-1">
            <div className="text-sm font-medium text-white truncate">
              {user?.full_name}
            </div>
            <div className="text-xs text-emerald-300 capitalize">
              {user?.role}
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            title={t('nav.logout')}
            aria-label={t('nav.logout')}
            className="p-2 rounded-lg text-emerald-200 hover:text-white hover:bg-emerald-900 transition-colors shrink-0"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 border-r border-emerald-950/10">
        <div className="sticky top-0 h-screen">{sidebarContent}</div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-slate-900/50"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative w-64 max-w-[80vw] h-full z-10">
            {sidebarContent}
          </div>
        </div>
      )}

      {/* Main Content Shell */}
      <div className="flex-1 min-w-0 flex flex-col">
        {/* Top Bar Contract: Breadcrumb on left — Controls on right */}
        <header className="h-16 bg-white border-b border-slate-200 px-4 sm:px-6 flex items-center justify-between gap-4 sticky top-0 z-30">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2 text-sm min-w-0">
              <span className="text-slate-400 hidden sm:inline">AgriSathi</span>
              <span className="text-slate-300 hidden sm:inline">/</span>
              <span className="font-semibold text-slate-900 truncate">
                {breadcrumbLabel}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3 shrink-0">
            {/* Language Switcher */}
            <div
              className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200"
              role="group"
              aria-label="Language switch"
            >
              <button
                type="button"
                onClick={() => toggleLanguage('en')}
                className={`px-2.5 py-1 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
                  i18n.language === 'en'
                    ? 'bg-emerald-900 text-white'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                EN
              </button>
              <button
                type="button"
                onClick={() => toggleLanguage('te')}
                className={`px-2.5 py-1 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
                  i18n.language === 'te'
                    ? 'bg-emerald-900 text-white'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                తెలుగు
              </button>
            </div>

            <button
              type="button"
              onClick={() => navigate('/notifications')}
              aria-label={t('nav.notifications')}
              className="p-2 rounded-lg text-slate-600 hover:bg-slate-100 hover:text-slate-900 transition-colors"
            >
              <Bell className="w-4 h-4" />
            </button>
          </div>
        </header>

        {previewMode && (
          <div className="bg-amber-50 border-b border-amber-200 px-4 sm:px-6 py-2 text-xs text-amber-900 flex flex-wrap items-center justify-between gap-2">
            <span>
              Interactive UI Preview Mode active (FastAPI/MySQL server not connected). Switch roles in the sidebar or start Docker Compose for live persistence.
            </span>
          </div>
        )}

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
