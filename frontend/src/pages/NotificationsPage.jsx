import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Bell, CheckCheck } from 'lucide-react';
import { notificationsApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate, pickLang } from '../utils/formatters';
import { PREVIEW_NOTIFICATIONS } from '../utils/previewFallback';
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
} from '../components/ui';

export default function NotificationsPage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { previewMode } = useAuth();

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadNotifications = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setItems(PREVIEW_NOTIFICATIONS);
      setLoading(false);
      return;
    }

    try {
      const res = await notificationsApi.list();
      setItems(res.items || []);
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t]);

  useEffect(() => {
    loadNotifications();
  }, [loadNotifications]);

  const handleMarkRead = async (id) => {
    if (previewMode) {
      setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
      return;
    }
    await notificationsApi.markRead(id);
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  const handleMarkAll = async () => {
    if (previewMode) {
      setItems((prev) => prev.map((n) => ({ ...n, is_read: true })));
      return;
    }
    await notificationsApi.markAllRead();
    setItems((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('nav.notifications')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('nav.notifications')}
        subtitle="Crop task reminders, price alerts, expert Q&A answers, and scheme updates."
        action={
          items.length > 0 && (
            <button
              type="button"
              onClick={handleMarkAll}
              className="inline-flex items-center gap-2 px-3.5 py-2 text-xs font-medium text-emerald-900 bg-emerald-50 border border-emerald-200 hover:bg-emerald-100 rounded-lg transition-colors whitespace-nowrap"
            >
              <CheckCheck className="w-4 h-4" />
              <span>Mark All Read</span>
            </button>
          )
        }
      />

      {error && <ErrorBanner message={error} onRetry={loadNotifications} />}

      {!items.length ? (
        <EmptyState
          title="All caught up"
          description="You will receive notifications here when crop tasks fall due, price targets match, or an expert answers your question."
        />
      ) : (
        <div className="bg-white border border-slate-200 rounded-xl divide-y divide-slate-100">
          {items.map((n) => (
            <div
              key={n.id}
              className={`p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 ${
                n.is_read ? 'bg-white' : 'bg-emerald-50/40'
              }`}
            >
              <div className="flex items-start gap-3">
                <div className="mt-0.5 p-2 rounded-lg bg-emerald-100 text-emerald-900 shrink-0">
                  <Bell className="w-4 h-4" />
                </div>
                <div>
                  <div className="text-xs text-slate-500 capitalize">
                    {n.type.replace('_', ' ')} · <span className="font-mono-num">{formatDate(n.created_at)}</span>
                  </div>
                  <h3 className="text-sm font-semibold text-slate-900 mt-0.5">
                    {pickLang(n, 'title', lang)}
                  </h3>
                  <p className="text-xs text-slate-600 mt-0.5">
                    {pickLang(n, 'message', lang)}
                  </p>
                </div>
              </div>

              {!n.is_read && (
                <button
                  type="button"
                  onClick={() => handleMarkRead(n.id)}
                  className="px-3 py-1.5 text-xs font-medium text-emerald-900 bg-white border border-emerald-200 rounded-lg hover:bg-emerald-50 shrink-0 self-start sm:self-center"
                >
                  Mark Read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
