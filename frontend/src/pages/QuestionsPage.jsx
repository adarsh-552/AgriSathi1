import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { CheckCircle2, MessageSquarePlus, Send } from 'lucide-react';
import { questionsApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate } from '../utils/formatters';
import { PREVIEW_QUESTIONS } from '../utils/previewFallback';
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
  StatusText,
} from '../components/ui';

export default function QuestionsPage() {
  const { t } = useTranslation();
  const { user, previewMode } = useAuth();
  const canAnswer = user?.role === 'expert' || user?.role === 'admin';

  const [questions, setQuestions] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [askForm, setAskForm] = useState({
    category: 'pest_control',
    title: '',
    description: '',
  });
  const [answerDrafts, setAnswerDrafts] = useState({});
  const [commentDrafts, setCommentDrafts] = useState({});

  const loadQuestions = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setQuestions(
        statusFilter
          ? PREVIEW_QUESTIONS.filter((q) => q.status === statusFilter)
          : PREVIEW_QUESTIONS
      );
      setLoading(false);
      return;
    }

    try {
      const list = await questionsApi.listQuestions({
        status: statusFilter || undefined,
      });
      setQuestions(list);
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, statusFilter, t]);

  useEffect(() => {
    loadQuestions();
  }, [loadQuestions]);

  const handleAsk = async (e) => {
    e.preventDefault();
    if (previewMode) {
      setQuestions((prev) => [
        {
          id: Date.now(),
          farmer_id: user.id,
          farmer_name: user.full_name,
          category: askForm.category,
          title: askForm.title,
          description: askForm.description,
          status: 'open',
          created_at: new Date().toISOString(),
          answers: [],
          comments: [],
        },
        ...prev,
      ]);
      setAskForm({ category: 'pest_control', title: '', description: '' });
      return;
    }

    await questionsApi.createQuestion(askForm);
    setAskForm({ category: 'pest_control', title: '', description: '' });
    loadQuestions();
  };

  const handlePostAnswer = async (qId) => {
    const text = (answerDrafts[qId] || '').trim();
    if (!text) return;
    if (previewMode) {
      setQuestions((prev) =>
        prev.map((q) =>
          q.id === qId
            ? {
                ...q,
                status: 'answered',
                answers: [
                  ...(q.answers || []),
                  {
                    id: Date.now(),
                    expert_name: user.full_name,
                    answer_text: text,
                    created_at: new Date().toISOString(),
                  },
                ],
              }
            : q
        )
      );
      setAnswerDrafts((d) => ({ ...d, [qId]: '' }));
      return;
    }
    await questionsApi.postAnswer(qId, text);
    setAnswerDrafts((d) => ({ ...d, [qId]: '' }));
    loadQuestions();
  };

  const handlePostComment = async (qId) => {
    const text = (commentDrafts[qId] || '').trim();
    if (!text) return;
    if (previewMode) {
      setQuestions((prev) =>
        prev.map((q) =>
          q.id === qId
            ? {
                ...q,
                comments: [
                  ...(q.comments || []),
                  {
                    id: Date.now(),
                    author_name: user.full_name,
                    author_role: user.role,
                    comment_text: text,
                    created_at: new Date().toISOString(),
                  },
                ],
              }
            : q
        )
      );
      setCommentDrafts((d) => ({ ...d, [qId]: '' }));
      return;
    }
    await questionsApi.postComment(qId, text);
    setCommentDrafts((d) => ({ ...d, [qId]: '' }));
    loadQuestions();
  };

  const handleResolve = async (qId) => {
    if (previewMode) {
      setQuestions((prev) =>
        prev.map((q) => (q.id === qId ? { ...q, status: 'resolved' } : q))
      );
      return;
    }
    await questionsApi.updateStatus(qId, 'resolved');
    loadQuestions();
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('qa.title')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('qa.title')}
        subtitle="Ask field questions directly to verified agricultural experts and track follow-up replies."
        action={
          <div className="flex items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200">
            {[
              { id: '', label: t('common.all') },
              { id: 'open', label: 'Open' },
              { id: 'answered', label: 'Answered' },
              { id: 'resolved', label: 'Resolved' },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setStatusFilter(tab.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
                  statusFilter === tab.id ? 'bg-emerald-900 text-white' : 'text-slate-600'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        }
      />

      {error && <ErrorBanner message={error} onRetry={loadQuestions} />}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Ask Question Form */}
        <form
          onSubmit={handleAsk}
          className="lg:col-span-4 bg-white border border-slate-200 rounded-xl p-5 space-y-4 h-fit"
        >
          <h2 className="text-base font-semibold text-slate-900 flex items-center gap-2">
            <MessageSquarePlus className="w-4 h-4 text-emerald-800" />
            <span>{t('qa.askTitle')}</span>
          </h2>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
            <select
              value={askForm.category}
              onChange={(e) => setAskForm({ ...askForm, category: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              <option value="pest_control">Pest & Disease</option>
              <option value="nutrition">Soil & Fertilizers</option>
              <option value="irrigation">Irrigation & Water</option>
              <option value="seed_variety">Seed & Variety</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {t('qa.questionTitle')}
            </label>
            <input
              type="text"
              required
              minLength={5}
              value={askForm.title}
              onChange={(e) => setAskForm({ ...askForm, title: e.target.value })}
              placeholder="e.g., Leaf curl in 40-day chilli crop"
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {t('qa.questionDesc')}
            </label>
            <textarea
              required
              minLength={10}
              rows={4}
              value={askForm.description}
              onChange={(e) => setAskForm({ ...askForm, description: e.target.value })}
              placeholder="Include soil type, days after sowing, and visible symptoms..."
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <button
            type="submit"
            className="w-full py-2.5 px-4 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors"
          >
            {t('qa.postQuestion')}
          </button>
        </form>

        {/* Questions Feed */}
        <div className="lg:col-span-8 space-y-4">
          {!questions.length ? (
            <EmptyState
              title="No questions matching filter"
              description="Post a question using the form on the left to consult an agricultural expert."
            />
          ) : (
            questions.map((q) => (
              <div
                key={q.id}
                className="bg-white border border-slate-200 rounded-xl p-5 space-y-4"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <div className="text-xs text-slate-500 flex items-center gap-2">
                      <span>{q.farmer_name}</span>
                      <span aria-hidden="true">·</span>
                      <span className="capitalize">{q.category.replace('_', ' ')}</span>
                      <span aria-hidden="true">·</span>
                      <span className="font-mono-num">{formatDate(q.created_at)}</span>
                    </div>
                    <h3 className="mt-1 text-base font-semibold text-slate-900">{q.title}</h3>
                  </div>
                  <div className="flex items-center gap-3">
                    <StatusText status={q.status} />
                    {q.status !== 'resolved' &&
                      (q.farmer_id === user?.id || canAnswer) && (
                        <button
                          type="button"
                          onClick={() => handleResolve(q.id)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-emerald-900 bg-emerald-50 border border-emerald-200 rounded-md hover:bg-emerald-100"
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{t('qa.markResolved')}</span>
                        </button>
                      )}
                  </div>
                </div>

                <p className="text-sm text-slate-700">{q.description}</p>

                {/* Expert Answers */}
                {q.answers?.length > 0 && (
                  <div className="space-y-2.5 pt-2 border-t border-slate-100">
                    {q.answers.map((ans) => (
                      <div
                        key={ans.id}
                        className="p-3.5 rounded-lg bg-emerald-50/70 border border-emerald-200/80"
                      >
                        <div className="text-xs font-semibold text-emerald-950">
                          {ans.expert_name} · Official Expert Guidance
                        </div>
                        <p className="mt-1 text-sm text-slate-800">{ans.answer_text}</p>
                      </div>
                    ))}
                  </div>
                )}

                {/* Comments */}
                {q.comments?.length > 0 && (
                  <div className="space-y-1.5 pl-3 border-l border-slate-200">
                    {q.comments.map((cm) => (
                      <div key={cm.id} className="text-xs text-slate-600">
                        <span className="font-semibold text-slate-800">{cm.author_name}: </span>
                        <span>{cm.comment_text}</span>
                      </div>
                    ))}
                  </div>
                )}

                {/* Expert Answer Input */}
                {canAnswer && (
                  <div className="flex gap-2 pt-2">
                    <input
                      type="text"
                      value={answerDrafts[q.id] || ''}
                      onChange={(e) =>
                        setAnswerDrafts({ ...answerDrafts, [q.id]: e.target.value })
                      }
                      placeholder="Write official expert answer..."
                      className="flex-1 px-3 py-2 text-xs border border-slate-300 rounded-lg"
                    />
                    <button
                      type="button"
                      onClick={() => handlePostAnswer(q.id)}
                      className="px-3 py-2 text-xs font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg inline-flex items-center gap-1"
                    >
                      <Send className="w-3.5 h-3.5" />
                      <span>{t('qa.postAnswer')}</span>
                    </button>
                  </div>
                )}

                {/* Follow-up Reply */}
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={commentDrafts[q.id] || ''}
                    onChange={(e) =>
                      setCommentDrafts({ ...commentDrafts, [q.id]: e.target.value })
                    }
                    placeholder="Add a follow-up comment..."
                    className="flex-1 px-3 py-1.5 text-xs border border-slate-200 rounded-lg bg-slate-50"
                  />
                  <button
                    type="button"
                    onClick={() => handlePostComment(q.id)}
                    className="px-3 py-1.5 text-xs font-medium text-slate-700 bg-slate-100 hover:bg-slate-200 rounded-lg"
                  >
                    {t('qa.postReply')}
                  </button>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
