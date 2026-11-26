import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { ArrowRight, Calendar, CheckCircle2, Sprout } from 'lucide-react';
import { lifecycleApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate, formatINR, pickLang } from '../utils/formatters';
import {
  PREVIEW_FARMER_CROPS,
  PREVIEW_NOTIFICATIONS,
  PREVIEW_PRICES,
  PREVIEW_QUESTIONS,
  PREVIEW_SCHEMES,
} from '../utils/previewFallback';
import {
  DataOriginTag,
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
  StatTile,
  StatusText,
} from '../components/ui';

export default function FarmerDashboardPage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { previewMode } = useAuth();
  const navigate = useNavigate();

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setData({
        active_crops: PREVIEW_FARMER_CROPS,
        todays_tasks: PREVIEW_FARMER_CROPS[0].tasks.filter((x) => x.status === 'pending').slice(0, 1),
        upcoming_reminders: PREVIEW_FARMER_CROPS[0].tasks.filter((x) => x.status === 'pending').slice(1),
        latest_prices: PREVIEW_PRICES.map((p) => ({
          commodity_name_en: p.commodity_name_en,
          commodity_name_te: p.commodity_name_te,
          market_name_en: p.market_name_en,
          market_name_te: p.market_name_te,
          arrival_date: p.arrival_date,
          modal_price: p.modal_price,
          unit: p.unit,
          is_demo_data: p.is_demo_data,
        })),
        schemes: PREVIEW_SCHEMES,
        recent_questions: PREVIEW_QUESTIONS,
        notifications: PREVIEW_NOTIFICATIONS,
        unread_notifications_count: 1,
      });
      setLoading(false);
      return;
    }

    try {
      const res = await lifecycleApi.getDashboard();
      setData(res);
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const handleCompleteTask = async (taskId) => {
    if (previewMode) {
      setData((prev) => ({
        ...prev,
        todays_tasks: prev.todays_tasks.filter((item) => item.id !== taskId),
      }));
      return;
    }
    try {
      await lifecycleApi.updateTask(taskId, { status: 'completed' });
      loadDashboard();
    } catch {
      // ignore
    }
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('dashboard.farmerTitle')} />
        <LoadingSkeleton rows={5} />
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('dashboard.farmerTitle')} />
        <ErrorBanner message={error} onRetry={loadDashboard} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('dashboard.farmerTitle')}
        subtitle={t('tagline')}
        action={
          <button
            type="button"
            onClick={() => navigate('/crops')}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors whitespace-nowrap"
          >
            <Sprout className="w-4 h-4" />
            <span>{t('dashboard.addCrop')}</span>
          </button>
        }
      />

      {/* Top KPI Strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatTile
          label={t('dashboard.activeCrops')}
          value={data?.active_crops?.length ?? 0}
          tone="green"
        />
        <StatTile
          label={t('dashboard.todaysTasks')}
          value={data?.todays_tasks?.length ?? 0}
          tone={(data?.todays_tasks?.length ?? 0) > 0 ? 'amber' : 'neutral'}
        />
        <StatTile
          label={t('dashboard.upcomingReminders')}
          value={data?.upcoming_reminders?.length ?? 0}
        />
        <StatTile
          label={t('dashboard.notifications')}
          value={data?.unread_notifications_count ?? 0}
        />
      </div>

      {/* Active Crops + Today's Tasks */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">
              {t('dashboard.activeCrops')}
            </h2>
            <Link to="/crops" className="text-xs font-medium text-emerald-900 hover:underline flex items-center gap-1">
              <span>{t('crops.myPlots')}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>

          {!data?.active_crops?.length ? (
            <EmptyState
              title="No active crop plots yet"
              description="Enroll a paddy, cotton, chilli, or maize plot to generate automated stage tasks and risk alerts."
              actionLabel={t('dashboard.addCrop')}
              onAction={() => navigate('/crops')}
            />
          ) : (
            <div className="divide-y divide-slate-100">
              {data.active_crops.map((crop) => (
                <div key={crop.id} className="py-4 first:pt-0 last:pb-0">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <div className="text-sm font-semibold text-slate-900">
                        {crop.plot_name} — {pickLang(crop, 'crop_name', lang)}
                      </div>
                      <div className="mt-0.5 text-xs text-slate-500 flex flex-wrap items-center gap-2">
                        <span>{crop.area_acres} {t('common.acres')}</span>
                        <span aria-hidden="true">·</span>
                        <span>{pickLang(crop, 'current_stage', lang)}</span>
                        <span aria-hidden="true">·</span>
                        <span className="tabular-nums">
                          {t('common.day')} {crop.days_elapsed} / {crop.total_duration_days}
                        </span>
                      </div>
                    </div>
                    <span className="text-xs font-mono-num font-semibold text-emerald-800">
                      {crop.progress_percent}%
                    </span>
                  </div>
                  <div className="mt-2.5 h-2 w-full bg-emerald-50 rounded-full overflow-hidden border border-emerald-100">
                    <div
                      className="h-full bg-emerald-800 transition-all"
                      style={{ width: `${crop.progress_percent}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Today's Tasks & Upcoming Reminders */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900 mb-3">
              {t('dashboard.todaysTasks')}
            </h2>
            {!data?.todays_tasks?.length ? (
              <p className="text-xs text-slate-500 py-3">{t('dashboard.noTasksToday')}</p>
            ) : (
              <div className="space-y-3">
                {data.todays_tasks.map((task) => (
                  <div
                    key={task.id}
                    className="p-3 rounded-lg bg-emerald-50/70 border border-emerald-200/70 flex items-start justify-between gap-3"
                  >
                    <div className="min-w-0">
                      <div className="text-sm font-medium text-slate-900">
                        {pickLang(task, 'title', lang)}
                      </div>
                      <div className="mt-0.5 text-xs text-slate-600 flex items-center gap-1.5">
                        <Calendar className="w-3 h-3" />
                        <span className="tabular-nums">{formatDate(task.scheduled_date)}</span>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleCompleteTask(task.id)}
                      className="px-2.5 py-1 text-xs font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-md shrink-0 whitespace-nowrap inline-flex items-center gap-1"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>{t('dashboard.markComplete')}</span>
                    </button>
                  </div>
                ))}
              </div>
            )}

            <div className="mt-5 pt-4 border-t border-slate-100">
              <h3 className="text-xs font-semibold text-slate-700 mb-2">
                {t('dashboard.upcomingReminders')}
              </h3>
              {!data?.upcoming_reminders?.length ? (
                <p className="text-xs text-slate-500">{t('common.empty')}</p>
              ) : (
                <ul className="space-y-2">
                  {data.upcoming_reminders.slice(0, 4).map((rem) => (
                    <li key={rem.id} className="text-xs flex items-center justify-between gap-2 text-slate-700">
                      <span className="truncate">{pickLang(rem, 'title', lang)}</span>
                      <span className="text-slate-500 font-mono-num shrink-0">
                        {formatDate(rem.scheduled_date)}
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Latest Mandi Prices + Schemes + Q&A + Notifications */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">
              {t('dashboard.latestMandi')}
            </h2>
            <Link to="/markets" className="text-xs font-medium text-emerald-900 hover:underline">
              {t('nav.markets')}
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-200 text-xs text-slate-500">
                  <th className="py-2 font-medium">Commodity</th>
                  <th className="py-2 font-medium">Market</th>
                  <th className="py-2 font-medium text-right">Modal</th>
                  <th className="py-2 font-medium text-right">Source</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(data?.latest_prices || []).map((p, idx) => (
                  <tr key={idx} className="hover:bg-slate-50">
                    <td className="py-2.5 font-medium text-slate-900">
                      {pickLang(p, 'commodity_name', lang)}
                    </td>
                    <td className="py-2.5 text-slate-600 text-xs">
                      {pickLang(p, 'market_name', lang)}
                    </td>
                    <td className="py-2.5 text-right font-mono-num font-semibold text-emerald-900">
                      {formatINR(p.modal_price)}
                    </td>
                    <td className="py-2.5 text-right">
                      <DataOriginTag
                        isDemo={p.is_demo_data}
                        demoText={t('common.demoLabel')}
                        liveText={t('common.liveLabel')}
                      />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="space-y-6">
          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-semibold text-slate-900">
                {t('dashboard.matchingSchemes')}
              </h2>
              <Link to="/schemes" className="text-xs font-medium text-emerald-900 hover:underline">
                {t('nav.schemes')}
              </Link>
            </div>
            <div className="divide-y divide-slate-100">
              {(data?.schemes || []).slice(0, 3).map((s) => (
                <div key={s.id} className="py-2.5 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <div className="text-sm font-medium text-slate-900 truncate">
                      {pickLang(s, 'title', lang)}
                    </div>
                    <div className="text-xs text-slate-500">
                      {s.scope} · {s.benefit_amount_desc}
                    </div>
                  </div>
                  <DataOriginTag
                    isDemo={s.is_demo_data}
                    demoText={t('common.demoLabel')}
                    liveText={t('common.liveLabel')}
                  />
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <h2 className="text-base font-semibold text-slate-900">
                {t('dashboard.recentQuestions')}
              </h2>
              <Link to="/qa" className="text-xs font-medium text-emerald-900 hover:underline">
                {t('nav.qa')}
              </Link>
            </div>
            {!data?.recent_questions?.length ? (
              <p className="text-xs text-slate-500">{t('common.empty')}</p>
            ) : (
              <div className="divide-y divide-slate-100">
                {data.recent_questions.slice(0, 3).map((q) => (
                  <div key={q.id} className="py-2.5 flex items-center justify-between gap-3">
                    <span className="text-sm text-slate-800 truncate">{q.title}</span>
                    <StatusText status={q.status} />
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
