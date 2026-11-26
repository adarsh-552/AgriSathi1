import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { CheckCircle2 } from 'lucide-react';
import { userApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { ErrorBanner, LoadingSkeleton, PageHeader } from '../components/ui';

export default function ProfilePage() {
  const { t, i18n } = useTranslation();
  const { user, setUser, previewMode } = useAuth();

  const [form, setForm] = useState({
    full_name: '',
    phone: '',
    preferred_language: 'en',
    state: 'Telangana',
    district: 'Warangal',
    mandal_or_village: '',
    land_size_acres: '2.50',
    soil_type: 'Black Cotton',
    irrigation_source: 'Borewell / Canal',
    farmer_category: 'small',
    specialization: '',
    qualification: '',
    experience_years: 5,
    organization: '',
    bio: '',
  });

  const [loading, setLoading] = useState(true);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState('');

  const loadProfile = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setForm((f) => ({
        ...f,
        full_name: user?.full_name || '',
        phone: user?.phone || '',
        preferred_language: user?.preferred_language || 'en',
      }));
      setLoading(false);
      return;
    }

    try {
      const p = await userApi.getProfile();
      setForm({
        full_name: p.full_name || '',
        phone: p.phone || '',
        preferred_language: p.preferred_language || 'en',
        state: p.farmer_profile?.state || 'Telangana',
        district: p.farmer_profile?.district || 'Warangal',
        mandal_or_village: p.farmer_profile?.mandal_or_village || '',
        land_size_acres: String(p.farmer_profile?.land_size_acres || '2.50'),
        soil_type: p.farmer_profile?.soil_type || '',
        irrigation_source: p.farmer_profile?.irrigation_source || '',
        farmer_category: p.farmer_profile?.farmer_category || 'small',
        specialization: p.expert_profile?.specialization || '',
        qualification: p.expert_profile?.qualification || '',
        experience_years: p.expert_profile?.experience_years || 5,
        organization: p.expert_profile?.organization || '',
        bio: p.expert_profile?.bio || '',
      });
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t, user]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  const handleSave = async (e) => {
    e.preventDefault();
    setSaved(false);
    setError('');
    if (previewMode) {
      setUser({ ...user, full_name: form.full_name, preferred_language: form.preferred_language });
      i18n.changeLanguage(form.preferred_language);
      setSaved(true);
      return;
    }

    try {
      const updated = await userApi.updateProfile(form);
      setUser((prev) => ({
        ...prev,
        full_name: updated.full_name,
        phone: updated.phone,
        preferred_language: updated.preferred_language,
      }));
      i18n.changeLanguage(updated.preferred_language);
      setSaved(true);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to update profile');
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('nav.profile')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <PageHeader
        title={t('nav.profile')}
        subtitle={`${user?.email} · Role: ${user?.role}`}
      />

      {error && <ErrorBanner message={error} onRetry={loadProfile} />}

      {saved && (
        <div className="bg-emerald-50 border border-emerald-200 rounded-xl p-3.5 text-xs text-emerald-900 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>Profile updated successfully.</span>
        </div>
      )}

      <form
        onSubmit={handleSave}
        className="bg-white border border-slate-200 rounded-xl p-6 space-y-5"
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {t('auth.fullName')}
            </label>
            <input
              type="text"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {t('auth.phone')}
            </label>
            <input
              type="text"
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">
            Preferred Language
          </label>
          <select
            value={form.preferred_language}
            onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}
            className="w-full sm:w-64 px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
          >
            <option value="en">English</option>
            <option value="te">తెలుగు (Telugu)</option>
          </select>
        </div>

        {user?.role === 'farmer' && (
          <div className="pt-4 border-t border-slate-100 space-y-4">
            <h2 className="text-sm font-semibold text-slate-900">Farm & Landholding Details</h2>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  {t('auth.state')}
                </label>
                <input
                  type="text"
                  value={form.state}
                  onChange={(e) => setForm({ ...form, state: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  {t('auth.district')}
                </label>
                <input
                  type="text"
                  value={form.district}
                  onChange={(e) => setForm({ ...form, district: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  {t('crops.areaAcres')}
                </label>
                <input
                  type="number"
                  step="0.25"
                  value={form.land_size_acres}
                  onChange={(e) => setForm({ ...form, land_size_acres: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">Soil Type</label>
                <input
                  type="text"
                  value={form.soil_type}
                  onChange={(e) => setForm({ ...form, soil_type: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Irrigation Source
                </label>
                <input
                  type="text"
                  value={form.irrigation_source}
                  onChange={(e) => setForm({ ...form, irrigation_source: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
            </div>
          </div>
        )}

        {user?.role === 'expert' && (
          <div className="pt-4 border-t border-slate-100 space-y-4">
            <h2 className="text-sm font-semibold text-slate-900">Agronomist Credentials</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  {t('auth.specialization')}
                </label>
                <input
                  type="text"
                  value={form.specialization}
                  onChange={(e) => setForm({ ...form, specialization: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Organization
                </label>
                <input
                  type="text"
                  value={form.organization}
                  onChange={(e) => setForm({ ...form, organization: e.target.value })}
                  className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Bio</label>
              <textarea
                rows={3}
                value={form.bio}
                onChange={(e) => setForm({ ...form, bio: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
              />
            </div>
          </div>
        )}

        <div className="pt-2">
          <button
            type="submit"
            className="px-5 py-2.5 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors"
          >
            {t('common.save')}
          </button>
        </div>
      </form>
    </div>
  );
}
