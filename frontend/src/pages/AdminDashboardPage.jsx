import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { RefreshCw } from 'lucide-react';
import { adminApi, cropsApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate } from '../utils/formatters';
import { PREVIEW_CROPS_CATALOGUE } from '../utils/previewFallback';
import {
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
  StatTile,
  StatusText,
} from '../components/ui';

export default function AdminDashboardPage() {
  const { t } = useTranslation();
  const { previewMode } = useAuth();

  const [tab, setTab] = useState('users'); // 'users' | 'templates' | 'schemes' | 'sync' | 'audit'
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [crops, setCrops] = useState([]);
  const [syncLogs, setSyncLogs] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [syncBusy, setSyncBusy] = useState(false);

  const [tplForm, setTplForm] = useState({
    crop_id: '',
    name_en: '',
    name_te: '',
    variety: '',
    region: 'Telangana & AP',
    season: 'kharif',
    duration_days: 120,
  });

  const [schemeForm, setSchemeForm] = useState({
    scheme_code: '',
    title_en: '',
    title_te: '',
    scope: 'state',
    state: 'Telangana',
    department_en: 'Department of Agriculture',
    summary_en: '',
    summary_te: '',
    benefit_amount_desc: '',
    required_documents_en: 'Aadhaar, Land Record, Bank Account',
    required_documents_te: 'ఆధార్, భూమి పత్రాలు, బ్యాంకు ఖాతా',
    application_instructions_en: 'Apply via official state portal or Mandal office.',
    application_instructions_te: 'అధికారిక పోర్టల్ ద్వారా దరఖాస్తు చేయండి.',
    official_url: 'https://agri.telangana.gov.in/',
    last_verified_date: new Date().toISOString().slice(0, 10),
    is_demo_data: true,
  });

  const loadAdmin = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setStats({
        total_farmers: 42,
        total_experts: 6,
        total_active_crops: 68,
        pending_articles: 2,
        total_questions: 19,
        answered_questions: 14,
        resolved_questions: 11,
        total_schemes: 4,
      });
      setUsers([
        { id: 101, email: 'ramesh.farmer@agrisathi.in', full_name: 'Ramesh Reddy', role: 'farmer', is_active: true, is_verified: true, created_at: new Date().toISOString() },
        { id: 102, email: 'dr.srinivas@agrisathi.in', full_name: 'Dr. Srinivas Rao', role: 'expert', is_active: true, is_verified: true, created_at: new Date().toISOString() },
      ]);
      setCrops(PREVIEW_CROPS_CATALOGUE);
      setSyncLogs([
        { id: 1, provider: 'data.gov.in/agmarknet', status: 'demo_fallback', records_synced: 0, is_demo_fallback: true, message: 'DATA_GOV_API_KEY not configured.', started_at: new Date().toISOString() },
      ]);
      setAuditLogs([
        { id: 1, actor_id: 103, action: 'admin_bootstrapped', entity_type: 'user', entity_id: '103', details: 'UI preview record', created_at: new Date().toISOString() },
      ]);
      setLoading(false);
      return;
    }

    try {
      const [st, us, cr, sy, au] = await Promise.all([
        adminApi.getStats(),
        adminApi.listUsers(),
        cropsApi.listCatalogue(),
        adminApi.listSyncLogs(),
        adminApi.listAuditLogs(),
      ]);
      setStats(st);
      setUsers(us);
      setCrops(cr);
      setSyncLogs(sy);
      setAuditLogs(au);
      if (cr.length > 0) {
        setTplForm((f) => ({ ...f, crop_id: f.crop_id || String(cr[0].id) }));
      }
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t]);

  useEffect(() => {
    loadAdmin();
  }, [loadAdmin]);

  const handleToggleActive = async (u) => {
    if (previewMode) {
      setUsers((prev) => prev.map((x) => (x.id === u.id ? { ...x, is_active: !x.is_active } : x)));
      return;
    }
    await adminApi.updateUser(u.id, { is_active: !u.is_active });
    loadAdmin();
  };

  const handleRoleChange = async (u, nextRole) => {
    if (previewMode) {
      setUsers((prev) => prev.map((x) => (x.id === u.id ? { ...x, role: nextRole } : x)));
      return;
    }
    await adminApi.updateUser(u.id, { role: nextRole });
    loadAdmin();
  };

  const handleCreateTemplate = async (e) => {
    e.preventDefault();
    if (previewMode) return;
    await adminApi.createCropTemplate({
      ...tplForm,
      crop_id: Number(tplForm.crop_id),
      duration_days: Number(tplForm.duration_days),
    });
    setTplForm((f) => ({ ...f, name_en: '', name_te: '', variety: '' }));
    loadAdmin();
  };

  const handleCreateScheme = async (e) => {
    e.preventDefault();
    if (previewMode) return;
    await adminApi.createScheme(schemeForm);
    setSchemeForm((f) => ({ ...f, scheme_code: '', title_en: '', title_te: '', summary_en: '', summary_te: '', benefit_amount_desc: '' }));
    loadAdmin();
  };

  const handleTriggerSync = async () => {
    setSyncBusy(true);
    try {
      if (!previewMode) {
        await adminApi.triggerMarketSync();
        const sy = await adminApi.listSyncLogs();
        setSyncLogs(sy);
      }
    } finally {
      setSyncBusy(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('nav.adminPanel')} />
        <LoadingSkeleton rows={5} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('nav.adminPanel')}
        subtitle="Manage platform users, crop lifecycle templates, scheme registry, Agmarknet sync runs, and audit logs."
      />

      {error && <ErrorBanner message={error} onRetry={loadAdmin} />}

      {/* Admin KPI Strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
        <StatTile label="Total Farmers" value={stats?.total_farmers ?? 0} tone="green" />
        <StatTile label="Total Experts" value={stats?.total_experts ?? 0} />
        <StatTile label="Active Crops" value={stats?.total_active_crops ?? 0} />
        <StatTile label="Pending Articles" value={stats?.pending_articles ?? 0} tone="amber" />
        <StatTile
          label="Q&A Answered / Total"
          value={`${(stats?.answered_questions ?? 0) + (stats?.resolved_questions ?? 0)} / ${stats?.total_questions ?? 0}`}
        />
      </div>

      {/* Section Switcher */}
      <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200 w-fit">
        {[
          { id: 'users', label: 'User Management' },
          { id: 'templates', label: 'Crop Templates' },
          { id: 'schemes', label: 'Scheme Management' },
          { id: 'sync', label: 'Data Sync Logs' },
          { id: 'audit', label: 'Audit Logs' },
        ].map((item) => (
          <button
            key={item.id}
            type="button"
            onClick={() => setTab(item.id)}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap ${
              tab === item.id ? 'bg-emerald-900 text-white' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {/* Tab 1: Users */}
      {tab === 'users' && (
        <div className="bg-white border border-slate-200 rounded-xl p-5 overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs text-slate-500">
                <th className="py-2 font-medium">Name</th>
                <th className="py-2 font-medium">Email</th>
                <th className="py-2 font-medium">Role</th>
                <th className="py-2 font-medium">Status</th>
                <th className="py-2 font-medium text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-3 font-medium text-slate-900">{u.full_name}</td>
                  <td className="py-3 text-slate-600 text-xs">{u.email}</td>
                  <td className="py-3">
                    <select
                      value={u.role}
                      onChange={(e) => handleRoleChange(u, e.target.value)}
                      className="px-2 py-1 text-xs border border-slate-300 rounded-md bg-white"
                    >
                      <option value="farmer">farmer</option>
                      <option value="expert">expert</option>
                      <option value="admin">admin</option>
                    </select>
                  </td>
                  <td className="py-3">
                    <StatusText status={u.is_active ? 'active' : 'archived'} />
                  </td>
                  <td className="py-3 text-right">
                    <button
                      type="button"
                      onClick={() => handleToggleActive(u)}
                      className="px-2.5 py-1 text-xs font-medium border border-slate-300 rounded-md hover:bg-slate-50"
                    >
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Tab 2: Crop Templates */}
      {tab === 'templates' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form
            onSubmit={handleCreateTemplate}
            className="bg-white border border-slate-200 rounded-xl p-5 space-y-3"
          >
            <h2 className="text-sm font-semibold text-slate-900">Add Crop Template</h2>
            <select
              value={tplForm.crop_id}
              onChange={(e) => setTplForm({ ...tplForm, crop_id: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              {crops.map((c) => (
                <option key={c.id} value={c.id}>{c.name_en}</option>
              ))}
            </select>
            <input
              type="text"
              required
              placeholder="Template Name (EN)"
              value={tplForm.name_en}
              onChange={(e) => setTplForm({ ...tplForm, name_en: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <input
              type="text"
              required
              placeholder="Template Name (TE)"
              value={tplForm.name_te}
              onChange={(e) => setTplForm({ ...tplForm, name_te: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <div className="grid grid-cols-2 gap-3">
              <select
                value={tplForm.season}
                onChange={(e) => setTplForm({ ...tplForm, season: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
              >
                <option value="kharif">Kharif</option>
                <option value="rabi">Rabi</option>
                <option value="zaid">Zaid</option>
              </select>
              <input
                type="number"
                required
                min={15}
                value={tplForm.duration_days}
                onChange={(e) => setTplForm({ ...tplForm, duration_days: e.target.value })}
                placeholder="Duration Days"
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
              />
            </div>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg"
            >
              Create Template
            </button>
          </form>

          <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-3">
            <h2 className="text-sm font-semibold text-slate-900">Existing Crop Templates</h2>
            <div className="divide-y divide-slate-100 text-xs">
              {crops.flatMap((c) =>
                (c.templates || []).map((tpl) => (
                  <div key={tpl.id} className="py-2.5 flex justify-between gap-2">
                    <div>
                      <div className="font-semibold text-slate-900">{tpl.name_en}</div>
                      <div className="text-slate-500">{c.name_en} · {tpl.season} · {tpl.region}</div>
                    </div>
                    <span className="font-mono-num text-emerald-900 font-semibold">
                      {tpl.duration_days}d
                    </span>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Tab 3: Scheme Management */}
      {tab === 'schemes' && (
        <form
          onSubmit={handleCreateScheme}
          className="bg-white border border-slate-200 rounded-xl p-5 space-y-4 max-w-2xl"
        >
          <h2 className="text-sm font-semibold text-slate-900">Register Government Scheme Record</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="Scheme Code (e.g., DEMO-SOIL-CARD)"
              value={schemeForm.scheme_code}
              onChange={(e) => setSchemeForm({ ...schemeForm, scheme_code: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <select
              value={schemeForm.scope}
              onChange={(e) => setSchemeForm({ ...schemeForm, scope: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              <option value="central">Central</option>
              <option value="state">State</option>
            </select>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <input
              type="text"
              required
              placeholder="Title (EN)"
              value={schemeForm.title_en}
              onChange={(e) => setSchemeForm({ ...schemeForm, title_en: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <input
              type="text"
              required
              placeholder="Title (TE)"
              value={schemeForm.title_te}
              onChange={(e) => setSchemeForm({ ...schemeForm, title_te: e.target.value })}
              className="px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <input
            type="text"
            required
            placeholder="Benefit Summary"
            value={schemeForm.benefit_amount_desc}
            onChange={(e) => setSchemeForm({ ...schemeForm, benefit_amount_desc: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
          />
          <textarea
            required
            rows={2}
            placeholder="Description (EN)"
            value={schemeForm.summary_en}
            onChange={(e) => setSchemeForm({ ...schemeForm, summary_en: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
          />
          <textarea
            required
            rows={2}
            placeholder="Description (TE)"
            value={schemeForm.summary_te}
            onChange={(e) => setSchemeForm({ ...schemeForm, summary_te: e.target.value })}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
          />
          <button
            type="submit"
            className="px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg"
          >
            Save Scheme
          </button>
        </form>
      )}

      {/* Tab 4: Data Sync Logs */}
      {tab === 'sync' && (
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-900">Agmarknet / data.gov.in Sync Logs</h2>
            <button
              type="button"
              disabled={syncBusy}
              onClick={handleTriggerSync}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg disabled:opacity-60"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${syncBusy ? 'animate-spin' : ''}`} />
              <span>Run Market Sync</span>
            </button>
          </div>
          <div className="divide-y divide-slate-100 text-xs">
            {syncLogs.map((l) => (
              <div key={l.id} className="py-3 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="font-semibold text-slate-900">{l.provider}</div>
                  <div className="text-slate-600">{l.message}</div>
                </div>
                <div className="text-right">
                  <StatusText status={l.status} />
                  <div className="text-slate-500 font-mono-num">
                    {l.records_synced} records · {formatDate(l.started_at)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Tab 5: Audit Logs */}
      {tab === 'audit' && (
        <div className="bg-white border border-slate-200 rounded-xl p-5 overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 font-medium">Timestamp</th>
                <th className="py-2 font-medium">Action</th>
                <th className="py-2 font-medium">Entity</th>
                <th className="py-2 font-medium">Details</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {auditLogs.map((log) => (
                <tr key={log.id}>
                  <td className="py-2.5 font-mono-num text-slate-500">{formatDate(log.created_at)}</td>
                  <td className="py-2.5 font-medium text-slate-900">{log.action}</td>
                  <td className="py-2.5 text-slate-600">{log.entity_type} #{log.entity_id || '—'}</td>
                  <td className="py-2.5 text-slate-600">{log.details || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
