import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { BookOpen, Plus } from 'lucide-react';
import { knowledgeApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { PREVIEW_ARTICLES } from '../utils/previewFallback';
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
  Modal,
  PageHeader,
  StatusText,
} from '../components/ui';

export default function KnowledgeBasePage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { user, previewMode } = useAuth();
  const isEditorial = user?.role === 'expert' || user?.role === 'admin';

  const [categories, setCategories] = useState([]);
  const [articles, setArticles] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [activeArticle, setActiveArticle] = useState(null);
  const [writeOpen, setWriteOpen] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [form, setForm] = useState({
    slug: '',
    category_id: '',
    title_en: '',
    summary_en: '',
    content_en: '',
    title_te: '',
    summary_te: '',
    content_te: '',
  });

  const loadKnowledge = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setCategories([
        { id: 1, slug: 'crop-guides', name_en: 'Crop Cultivation Guides', name_te: 'పంట సాగు మార్గదర్శకాలు' },
        { id: 2, slug: 'pest-disease', name_en: 'Pest & Disease Management', name_te: 'చీడపీడల నివారణ' },
        { id: 3, slug: 'soil-irrigation', name_en: 'Soil Health & Irrigation', name_te: 'నీటి యాజమాన్యం' },
      ]);
      setArticles(PREVIEW_ARTICLES);
      setLoading(false);
      return;
    }

    try {
      const [cats, arts] = await Promise.all([
        knowledgeApi.listCategories(),
        isEditorial
          ? knowledgeApi.listEditorialArticles()
          : knowledgeApi.listArticles(),
      ]);
      setCategories(cats);
      setArticles(arts);
      if (cats.length > 0) {
        setForm((f) => ({ ...f, category_id: f.category_id || String(cats[0].id) }));
      }
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [isEditorial, previewMode, t]);

  useEffect(() => {
    loadKnowledge();
  }, [loadKnowledge]);

  const getTranslation = (article) => {
    return (
      article.translations?.find((tr) => tr.language === lang) ||
      article.translations?.[0] ||
      { title: article.slug, summary: '', content: '' }
    );
  };

  const handleCreateArticle = async (e) => {
    e.preventDefault();
    const translations = [
      {
        language: 'en',
        title: form.title_en,
        summary: form.summary_en,
        content: form.content_en,
      },
    ];
    if (form.title_te && form.content_te) {
      translations.push({
        language: 'te',
        title: form.title_te,
        summary: form.summary_te || form.summary_en,
        content: form.content_te,
      });
    }

    if (previewMode) {
      setArticles((prev) => [
        {
          id: Date.now(),
          slug: form.slug,
          category_id: Number(form.category_id || 1),
          category_name_en: 'Agronomy Guide',
          category_name_te: 'వ్యవసాయ మార్గదర్శి',
          author_name: user.full_name,
          status: 'draft',
          translations,
        },
        ...prev,
      ]);
      setWriteOpen(false);
      return;
    }

    try {
      await knowledgeApi.createArticle({
        slug: form.slug,
        category_id: Number(form.category_id),
        translations,
      });
      setWriteOpen(false);
      loadKnowledge();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save article');
    }
  };

  const handleTransition = async (articleId, nextStatus) => {
    if (previewMode) {
      setArticles((prev) =>
        prev.map((a) => (a.id === articleId ? { ...a, status: nextStatus } : a))
      );
      return;
    }
    await knowledgeApi.updateStatus(articleId, nextStatus);
    loadKnowledge();
  };

  const filteredArticles = selectedCategory
    ? articles.filter((a) => String(a.category_id) === selectedCategory)
    : articles;

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('knowledge.title')} />
        <LoadingSkeleton rows={4} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={t('knowledge.title')}
        subtitle="Verified crop guides, pest advisories, and water management practices in English and Telugu."
        action={
          isEditorial && (
            <button
              type="button"
              onClick={() => setWriteOpen(true)}
              className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors whitespace-nowrap"
            >
              <Plus className="w-4 h-4" />
              <span>{t('knowledge.newArticle')}</span>
            </button>
          )
        }
      />

      {error && <ErrorBanner message={error} onRetry={loadKnowledge} />}

      {/* Category Filter Tabs */}
      <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 rounded-lg border border-slate-200 w-fit">
        <button
          type="button"
          onClick={() => setSelectedCategory('')}
          className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
            selectedCategory === '' ? 'bg-emerald-900 text-white' : 'text-slate-600'
          }`}
        >
          {t('common.all')}
        </button>
        {categories.map((cat) => (
          <button
            key={cat.id}
            type="button"
            onClick={() => setSelectedCategory(String(cat.id))}
            className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
              selectedCategory === String(cat.id)
                ? 'bg-emerald-900 text-white'
                : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            {lang === 'te' ? cat.name_te : cat.name_en}
          </button>
        ))}
      </div>

      {!filteredArticles.length ? (
        <EmptyState
          title="No articles in this category"
          description="Select another category or publish a new bilingual agronomy guide."
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredArticles.map((art) => {
            const tr = getTranslation(art);
            return (
              <div
                key={art.id}
                className="bg-white border border-slate-200 rounded-xl p-5 flex flex-col justify-between space-y-4"
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2 text-xs text-slate-500">
                    <span>{lang === 'te' ? art.category_name_te : art.category_name_en}</span>
                    {isEditorial && <StatusText status={art.status} />}
                  </div>
                  <h2 className="text-base font-semibold text-slate-900">{tr.title}</h2>
                  <p className="text-xs text-slate-600 leading-relaxed">{tr.summary}</p>
                </div>

                <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => setActiveArticle(art)}
                    className="inline-flex items-center gap-1.5 text-xs font-semibold text-emerald-900 hover:underline"
                  >
                    <BookOpen className="w-3.5 h-3.5" />
                    <span>Read Guide</span>
                  </button>

                  {isEditorial && (
                    <div className="flex items-center gap-1.5">
                      {art.status === 'draft' && (
                        <button
                          type="button"
                          onClick={() => handleTransition(art.id, 'in_review')}
                          className="px-2.5 py-1 text-xs font-medium bg-amber-50 text-amber-900 border border-amber-200 rounded-md"
                        >
                          {t('knowledge.submitReview')}
                        </button>
                      )}
                      {user?.role === 'admin' && art.status !== 'published' && (
                        <button
                          type="button"
                          onClick={() => handleTransition(art.id, 'published')}
                          className="px-2.5 py-1 text-xs font-medium bg-emerald-900 text-white rounded-md"
                        >
                          {t('knowledge.publish')}
                        </button>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Article Reader Modal */}
      <Modal
        open={Boolean(activeArticle)}
        onClose={() => setActiveArticle(null)}
        title={activeArticle ? getTranslation(activeArticle).title : ''}
      >
        {activeArticle && (
          <div className="space-y-4">
            <div className="text-xs text-slate-500">
              By {activeArticle.author_name} ·{' '}
              {lang === 'te' ? activeArticle.category_name_te : activeArticle.category_name_en}
            </div>
            <p className="text-sm font-medium text-slate-700">
              {getTranslation(activeArticle).summary}
            </p>
            <div className="text-sm text-slate-700 leading-relaxed whitespace-pre-line">
              {getTranslation(activeArticle).content}
            </div>
          </div>
        )}
      </Modal>

      {/* Write Article Modal */}
      <Modal
        open={writeOpen}
        onClose={() => setWriteOpen(false)}
        title={t('knowledge.newArticle')}
      >
        <form onSubmit={handleCreateArticle} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Slug</label>
              <input
                type="text"
                required
                placeholder="drip-irrigation-chilli"
                value={form.slug}
                onChange={(e) => setForm({ ...form, slug: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
              <select
                value={form.category_id}
                onChange={(e) => setForm({ ...form, category_id: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name_en}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="space-y-2 border-t border-slate-100 pt-3">
            <div className="text-xs font-semibold text-slate-800">English Content</div>
            <input
              type="text"
              required
              placeholder="Title (English)"
              value={form.title_en}
              onChange={(e) => setForm({ ...form, title_en: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <input
              type="text"
              required
              placeholder="Summary (English)"
              value={form.summary_en}
              onChange={(e) => setForm({ ...form, summary_en: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <textarea
              required
              rows={3}
              placeholder="Full agronomy guide (English)"
              value={form.content_en}
              onChange={(e) => setForm({ ...form, content_en: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>

          <div className="space-y-2 border-t border-slate-100 pt-3">
            <div className="text-xs font-semibold text-slate-800">Telugu Content (తెలుగు - Optional)</div>
            <input
              type="text"
              placeholder="శీర్షిక (తెలుగు)"
              value={form.title_te}
              onChange={(e) => setForm({ ...form, title_te: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
            <textarea
              rows={3}
              placeholder="పూర్తి వివరాలు (తెలుగు)"
              value={form.content_te}
              onChange={(e) => setForm({ ...form, content_te: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setWriteOpen(false)}
              className="px-4 py-2 text-sm bg-slate-100 rounded-lg"
            >
              {t('common.cancel')}
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-emerald-900 rounded-lg"
            >
              Save Draft
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
