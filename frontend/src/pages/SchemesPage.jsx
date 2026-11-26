import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { CheckCircle2, ExternalLink, Info, ShieldAlert } from 'lucide-react';
import { schemesApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate, isSafeHttpUrl, pickLang } from '../utils/formatters';
import { PREVIEW_SCHEMES } from '../utils/previewFallback';
import {
  DataOriginTag,
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
  StatusText,
} from '../components/ui';

export default function SchemesPage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { previewMode } = useAuth();

  const [schemes, setSchemes] = useState([]);
  const [applications, setApplications] = useState([]);
  const [scopeFilter, setScopeFilter] = useState('');
  const [eligForm, setEligForm] = useState({
    state: 'Telangana',
    land_size_acres: '3.00',
    farmer_category: 'small',
  });
  const [eligResults, setEligResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadSchemes = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setSchemes(
        scopeFilter
          ? PREVIEW_SCHEMES.filter((s) => s.scope === scopeFilter)
          : PREVIEW_SCHEMES
      );
      setLoading(false);
      return;
    }

    try {
      const [list, apps] = await Promise.all([
        schemesApi.listSchemes({ scope: scopeFilter || undefined }),
        schemesApi.listMyApplications().catch(() => []),
      ]);
      setSchemes(list);
      setApplications(apps);
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, scopeFilter, t]);

  useEffect(() => {
    loadSchemes();
  }, [loadSchemes]);

  const handleCheckEligibility = async (e) => {
    e.preventDefault();
    if (previewMode) {
      const acres = Number(eligForm.land_size_acres);
      setEligResults(
        PREVIEW_SCHEMES.map((s) => {
          const okState = !s.state || s.state.toLowerCase() === eligForm.state.toLowerCase();
          const rule = s.eligibility_rules[0];
          const okLand =
            (!rule?.min_land_acres || acres >= Number(rule.min_land_acres)) &&
            (!rule?.max_land_acres || acres <= Number(rule.max_land_acres));
          return {
            scheme: s,
            eligible: okState && okLand,
            reasons: okState && okLand ? ['Matches state and landholding criteria'] : ['Criteria mismatch'],
          };
        })
      );
      return;
    }
    const res = await schemesApi.checkEligibility(eligForm);
    setEligResults(res);
  };

  const handleTrack = async (schemeId, status) => {
    if (previewMode) {
      setApplications((prev) => [
        ...prev.filter((a) => a.scheme_id !== schemeId),
        { scheme_id: schemeId, status },
      ]);
      return;
    }
    const updated = await schemesApi.trackApplication(schemeId, { status });
    setApplications((prev) => [
      ...prev.filter((a) => a.scheme_id !== schemeId),
      updated,
    ]);
  };

  const getEligFor = (schemeId) =>
    eligResults?.find((r) => r.scheme.id === schemeId);

  const getAppFor = (schemeId) =>
    applications.find((a) => a.scheme_id === schemeId);

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('schemes.title')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('schemes.title')}
        subtitle={t('schemes.demoNotice')}
        action={
          <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200">
            {[
              { id: '', label: t('common.all') },
              { id: 'central', label: 'Central' },
              { id: 'state', label: 'State' },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setScopeFilter(tab.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
                  scopeFilter === tab.id
                    ? 'bg-emerald-900 text-white'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        }
      />

      {error && <ErrorBanner message={error} onRetry={loadSchemes} />}

      <div className="bg-amber-50 border border-amber-200 rounded-xl p-3.5 flex items-center gap-2.5 text-xs text-amber-900">
        <Info className="w-4 h-4 shrink-0" />
        <span>{t('schemes.demoNotice')}</span>
      </div>

      {/* Eligibility Checker */}
      <form
        onSubmit={handleCheckEligibility}
        className="bg-white border border-slate-200 rounded-xl p-5 grid grid-cols-1 sm:grid-cols-4 gap-4 items-end"
      >
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            {t('auth.state')}
          </label>
          <select
            value={eligForm.state}
            onChange={(e) => setEligForm({ ...eligForm, state: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
          >
            <option value="Telangana">Telangana</option>
            <option value="Andhra Pradesh">Andhra Pradesh</option>
            <option value="Maharashtra">Maharashtra</option>
            <option value="Karnataka">Karnataka</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            {t('crops.areaAcres')}
          </label>
          <input
            type="number"
            step="0.25"
            min="0"
            value={eligForm.land_size_acres}
            onChange={(e) => setEligForm({ ...eligForm, land_size_acres: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
          />
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            Farmer Category
          </label>
          <select
            value={eligForm.farmer_category}
            onChange={(e) => setEligForm({ ...eligForm, farmer_category: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
          >
            <option value="marginal">Marginal (&lt; 2.5 ac)</option>
            <option value="small">Small (2.5 - 5 ac)</option>
            <option value="medium">Medium (5 - 10 ac)</option>
          </select>
        </div>

        <button
          type="submit"
          className="px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors whitespace-nowrap"
        >
          {t('schemes.checkEligibility')}
        </button>
      </form>

      {/* Schemes Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {schemes.map((s) => {
          const elig = getEligFor(s.id);
          const app = getAppFor(s.id);
          return (
            <article
              key={s.id}
              className="bg-white border border-slate-200 rounded-xl p-6 flex flex-col justify-between space-y-4"
            >
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
                  <span>
                    <span className="capitalize font-medium text-emerald-900">{s.scope}</span>
                    {s.state ? ` · ${s.state}` : ' · All India'}
                    {' · '}
                    {s.department_en}
                  </span>
                  <DataOriginTag
                    isDemo={s.is_demo_data}
                    demoText={t('common.demoLabel')}
                    liveText={t('common.liveLabel')}
                  />
                </div>

                <h2 className="text-lg font-semibold text-slate-900">
                  {pickLang(s, 'title', lang)}
                </h2>
                <div className="text-sm font-medium text-emerald-800">
                  {s.benefit_amount_desc}
                </div>
                <p className="text-sm text-slate-600 leading-relaxed">
                  {pickLang(s, 'summary', lang)}
                </p>

                {elig && (
                  <div
                    className={`p-3 rounded-lg border text-xs flex items-start gap-2 ${
                      elig.eligible
                        ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
                        : 'bg-slate-50 border-slate-200 text-slate-700'
                    }`}
                  >
                    {elig.eligible ? (
                      <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-700" />
                    ) : (
                      <ShieldAlert className="w-4 h-4 shrink-0 text-amber-700" />
                    )}
                    <div>
                      <div className="font-semibold">
                        {elig.eligible ? t('schemes.eligible') : t('schemes.notEligible')}
                      </div>
                      <div className="mt-0.5">{elig.reasons.join(' · ')}</div>
                    </div>
                  </div>
                )}

                <div className="pt-2 border-t border-slate-100 space-y-2 text-xs text-slate-600">
                  <div>
                    <span className="font-semibold text-slate-800">{t('schemes.requiredDocs')}: </span>
                    {pickLang(s, 'required_documents', lang)}
                  </div>
                  <div>
                    <span className="font-semibold text-slate-800">{t('schemes.howToApply')}: </span>
                    {pickLang(s, 'application_instructions', lang)}
                  </div>
                  <div className="text-slate-500">
                    {t('schemes.lastVerified')}: <span className="font-mono-num">{formatDate(s.last_verified_date)}</span>
                  </div>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
                {isSafeHttpUrl(s.official_url) ? (
                  <a
                    href={s.official_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-900 hover:underline"
                  >
                    <span>{t('schemes.officialPortal')}</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                ) : (
                  <span className="text-xs text-slate-400">Official link unavailable</span>
                )}

                <div className="flex items-center gap-2">
                  {app && <StatusText status={app.status} />}
                  <button
                    type="button"
                    onClick={() => handleTrack(s.id, app?.status === 'applied' ? 'interested' : 'applied')}
                    className="px-3 py-1.5 text-xs font-medium text-emerald-900 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 rounded-lg transition-colors whitespace-nowrap"
                  >
                    {app?.status === 'applied' ? 'Applied' : t('schemes.trackInterest')}
                  </button>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
