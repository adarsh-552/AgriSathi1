import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { BookOpen, MessageSquareText } from 'lucide-react';
import { knowledgeApi, questionsApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { PREVIEW_ARTICLES, PREVIEW_QUESTIONS } from '../utils/previewFallback';
import {
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
  StatTile,
  StatusText,
} from '../components/ui';

export default function ExpertDashboardPage() {
  const { t } = useTranslation();
  const { previewMode } = useAuth();

  const [questions, setQuestions] = useState([]);
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadDesk = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setQuestions(PREVIEW_QUESTIONS);
      setArticles(PREVIEW_ARTICLES);
      setLoading(false);
      return;
    }

    try {
      const [qList, aList] = await Promise.all([
        questionsApi.listQuestions(),
        knowledgeApi.listEditorialArticles(),
      ]);
      setQuestions(qList);
      setArticles(aList);
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t]);

  useEffect(() => {
    loadDesk();
  }, [loadDesk]);

  const openQuestions = questions.filter((q) => q.status === 'open');
  const draftOrReview = articles.filter((a) => a.status !== 'published');

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('nav.expertPanel')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('nav.expertPanel')}
        subtitle="Prioritize open farmer questions, draft bilingual crop advisories, and submit guides for publishing."
      />

      {error && <ErrorBanner message={error} onRetry={loadDesk} />}

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatTile label="Open Farmer Questions" value={openQuestions.length} tone="amber" />
        <StatTile label="Total Questions" value={questions.length} />
        <StatTile label="Draft / Review Articles" value={draftOrReview.length} />
        <StatTile
          label="Published Guides"
          value={articles.filter((a) => a.status === 'published').length}
          tone="green"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
              <MessageSquareText className="w-4 h-4 text-emerald-800" />
              <span>Farmer Questions Queue</span>
            </h2>
            <Link to="/qa" className="text-xs font-medium text-emerald-900 hover:underline">
              Open Q&A Workspace
            </Link>
          </div>
          <div className="divide-y divide-slate-100">
            {questions.slice(0, 6).map((q) => (
              <div key={q.id} className="py-3 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <div className="text-sm font-medium text-slate-900 truncate">{q.title}</div>
                  <div className="text-xs text-slate-500">
                    {q.farmer_name} · {q.category.replace('_', ' ')}
                  </div>
                </div>
                <StatusText status={q.status} />
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-emerald-800" />
              <span>Knowledge Editorial Pipeline</span>
            </h2>
            <Link to="/knowledge" className="text-xs font-medium text-emerald-900 hover:underline">
              Manage Articles
            </Link>
          </div>
          <div className="divide-y divide-slate-100">
            {articles.slice(0, 6).map((a) => (
              <div key={a.id} className="py-3 flex items-center justify-between gap-3">
                <div className="min-w-0">
                  <div className="text-sm font-medium text-slate-900 truncate">
                    {a.translations?.[0]?.title || a.slug}
                  </div>
                  <div className="text-xs text-slate-500">{a.category_name_en}</div>
                </div>
                <StatusText status={a.status} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
