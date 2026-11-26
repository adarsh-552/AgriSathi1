
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { AlertCircle, Sprout } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { GENERATED_IMAGES } from '../utils/formatters';
import { SafeImage } from '../components/ui';

export default function LoginPage() {
  const { t, i18n } = useTranslation();
  const { login, register, backendReachable, enterUiPreview, user } = useAuth();
  const navigate = useNavigate();

  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({
    email: '',
    password: '',
    full_name: '',
    phone: '',
    role: 'farmer',
    preferred_language: 'en',
    state: 'Telangana',
    district: 'Warangal',
    specialization: '',
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (user) {
      navigate('/dashboard', { replace: true });
    }
  }, [user, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      const loggedUser =
        mode === 'login'
          ? await login(form.email, form.password)
          : await register(form);

      if (loggedUser?.role === 'admin') navigate('/admin');
      else if (loggedUser?.role === 'expert') navigate('/expert');
      else navigate('/dashboard');
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          'Authentication failed. Verify your credentials or check FastAPI backend connectivity.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-white grid grid-cols-1 lg:grid-cols-2">
      {/* Left Editorial Hero Column */}
      <div className="relative hidden lg:flex flex-col justify-between bg-emerald-950 text-white p-10 overflow-hidden">
        <SafeImage
          src={GENERATED_IMAGES.hero}
          alt="Irrigated agricultural fields"
          className="absolute inset-0 w-full h-full object-cover opacity-45"
          fallbackTitle="AgriSathi Fields"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-emerald-950 via-emerald-950/60 to-emerald-950/30" />

        <div className="relative z-10 flex items-center gap-2.5">
          <Sprout className="w-6 h-6 text-emerald-300" />
          <span className="text-xl font-semibold tracking-tight">AgriSathi</span>
        </div>

        <div className="relative z-10 max-w-lg space-y-4">
          <h1 className="text-3xl font-semibold leading-tight [text-wrap:balance]">
            Precision crop lifecycles, mandi market intelligence, and agronomy advisory in English and Telugu.
          </h1>
          <p className="text-sm text-emerald-100/90 leading-relaxed">
            Built for farmers, agricultural extension experts, and state administrators on a unified modular platform.
          </p>
          <div className="pt-2 flex items-center gap-4 text-xs text-emerald-200 border-t border-emerald-800/70">
            <span>Crop Stage Timelines</span>
            <span aria-hidden="true">·</span>
            <span>Mandi Trends & Alerts</span>
            <span aria-hidden="true">·</span>
            <span>Expert Q&A</span>
          </div>
        </div>
      </div>

      {/* Right Authentication Form Column */}
      <div className="flex flex-col justify-center px-6 py-10 sm:px-12 lg:px-16">
        <div className="w-full max-w-md mx-auto">
          <div className="flex items-center justify-between mb-8">
            <div className="flex items-center gap-2 lg:hidden">
              <Sprout className="w-5 h-5 text-emerald-900" />
              <span className="text-lg font-semibold text-slate-900">AgriSathi</span>
            </div>

            <div className="ml-auto flex items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200">
              <button
                type="button"
                onClick={() => i18n.changeLanguage('en')}
                className={`px-2.5 py-1 text-xs font-medium rounded-md ${
                  i18n.language === 'en'
                    ? 'bg-emerald-900 text-white'
                    : 'text-slate-600'
                }`}
              >
                EN
              </button>
              <button
                type="button"
                onClick={() => i18n.changeLanguage('te')}
                className={`px-2.5 py-1 text-xs font-medium rounded-md ${
                  i18n.language === 'te'
                    ? 'bg-emerald-900 text-white'
                    : 'text-slate-600'
                }`}
              >
                తెలుగు
              </button>
            </div>
          </div>

          {!backendReachable && (
            <div className="mb-6 bg-amber-50 border border-amber-200 rounded-xl p-4 space-y-3">
              <div className="flex items-start gap-2.5 text-xs text-amber-900">
                <AlertCircle className="w-4 h-4 mt-0.5 shrink-0" />
                <span>{t('common.offlineBanner')}</span>
              </div>
              <button
                type="button"
                onClick={() => {
                  enterUiPreview('farmer');
                  navigate('/dashboard');
                }}
                className="w-full px-3 py-2 text-xs font-semibold text-emerald-950 bg-emerald-100 hover:bg-emerald-200 border border-emerald-300 rounded-lg transition-colors"
              >
                {t('common.enablePreview')}
              </button>
            </div>
          )}

          <h2 className="text-2xl font-semibold text-slate-900">
            {mode === 'login'
              ? t('auth.welcomeBack')
              : t('auth.createAccount')}
          </h2>

          <p className="mt-1.5 text-sm text-slate-600">
            {t('auth.subtitle')}
          </p>

          {error && (
            <div className="mt-4 bg-red-50 border border-red-200 text-red-800 text-xs rounded-lg p-3">
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="mt-6 space-y-4">
            {mode === 'register' && (
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  {t('auth.fullName')}
                </label>
                <input
                  type="text"
                  required
                  value={form.full_name}
                  onChange={(e) =>
                    setForm({ ...form, full_name: e.target.value })
                  }
                  className="w-full px-3.5 py-2.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-700"
                  placeholder="Ramesh Reddy"
                />
              </div>
            )}

            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                {t('auth.email')}
              </label>
              <input
                type="email"
                required
                value={form.email}
                onChange={(e) =>
                  setForm({ ...form, email: e.target.value })
                }
                className="w-full px-3.5 py-2.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-700"
                placeholder="name@agrisathi.in"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                {t('auth.password')}
              </label>
              <input
                type="password"
                required
                minLength={mode === 'login' ? 1 : 8}
                value={form.password}
                onChange={(e) =>
                  setForm({ ...form, password: e.target.value })
                }
                className="w-full px-3.5 py-2.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-700"
                placeholder="••••••••"
              />
            </div>

            {mode === 'register' && (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-medium text-slate-700 mb-1">
                      {t('auth.role')}
                    </label>
                    <select
                      value={form.role}
                      onChange={(e) =>
                        setForm({ ...form, role: e.target.value })
                      }
                      className="w-full px-3 py-2.5 text-sm border border-slate-300 rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-emerald-700"
                    >
                      <option value="farmer">{t('auth.farmer')}</option>
                      <option value="expert">{t('auth.expert')}</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-slate-700 mb-1">
                      {t('auth.phone')}
                    </label>
                    <input
                      type="text"
                      value={form.phone}
                      onChange={(e) =>
                        setForm({ ...form, phone: e.target.value })
                      }
                      className="w-full px-3 py-2.5 text-sm border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-emerald-700"
                      placeholder="+91 98480..."
                    />
                  </div>
                </div>

                {form.role === 'farmer' ? (
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-medium text-slate-700 mb-1">
                        {t('auth.state')}
                      </label>
                      <input
                        type="text"
                        value={form.state}
                        onChange={(e) =>
                          setForm({ ...form, state: e.target.value })
                        }
                        className="w-full px-3 py-2.5 text-sm border border-slate-300 rounded-lg"
                      />
                    </div>

                    <div>
                      <label className="block text-xs font-medium text-slate-700 mb-1">
                        {t('auth.district')}
                      </label>
                      <input
                        type="text"
                        value={form.district}
                        onChange={(e) =>
                          setForm({ ...form, district: e.target.value })
                        }
                        className="w-full px-3 py-2.5 text-sm border border-slate-300 rounded-lg"
                      />
                    </div>
                  </div>
                ) : (
                  <div>
                    <label className="block text-xs font-medium text-slate-700 mb-1">
                      {t('auth.specialization')}
                    </label>
                    <input
                      type="text"
                      value={form.specialization}
                      onChange={(e) =>
                        setForm({ ...form, specialization: e.target.value })
                      }
                      className="w-full px-3 py-2.5 text-sm border border-slate-300 rounded-lg"
                      placeholder="Plant Pathology / Entomology"
                    />
                  </div>
                )}
              </>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2.5 px-4 text-sm font-semibold text-white bg-emerald-900 hover:bg-emerald-800 disabled:opacity-60 rounded-lg transition-colors"
            >
              {submitting
                ? t('common.loading')
                : mode === 'login'
                  ? t('auth.signIn')
                  : t('auth.register')}
            </button>
          </form>

          <div className="mt-6 text-center">
            {mode === 'login' ? (
              <button
                type="button"
                onClick={() => {
                  setMode('register');
                  setError('');
                }}
                className="text-xs font-medium text-emerald-900 hover:underline"
              >
                {t('auth.switchToRegister')}
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  setMode('login');
                  setError('');
                }}
                className="text-xs font-medium text-emerald-900 hover:underline"
              >
                {t('auth.switchToLogin')}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
