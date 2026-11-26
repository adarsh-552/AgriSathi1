import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { AlertTriangle, CheckCircle2, Plus, Sprout } from 'lucide-react';
import { cropsApi, lifecycleApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate, GENERATED_IMAGES, pickLang } from '../utils/formatters';
import { PREVIEW_CROPS_CATALOGUE, PREVIEW_FARMER_CROPS } from '../utils/previewFallback';
import {
  EmptyState,
  ErrorBanner,
  LoadingSkeleton,
  Modal,
  PageHeader,
  SafeImage,
  StatusText,
} from '../components/ui';

export default function CropLifecyclePage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { previewMode } = useAuth();

  const [catalogue, setCatalogue] = useState([]);
  const [myCrops, setMyCrops] = useState([]);
  const [selectedCropId, setSelectedCropId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [enrollOpen, setEnrollOpen] = useState(false);

  const [enrollForm, setEnrollForm] = useState({
    crop_id: '',
    template_id: '',
    plot_name: '',
    area_acres: '2.50',
    sowing_date: new Date().toISOString().slice(0, 10),
    notes: '',
  });

  const loadData = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setCatalogue(PREVIEW_CROPS_CATALOGUE);
      setMyCrops(PREVIEW_FARMER_CROPS);
      setSelectedCropId(PREVIEW_FARMER_CROPS[0]?.id ?? null);
      setLoading(false);
      return;
    }

    try {
      const [cat, mine] = await Promise.all([
        cropsApi.listCatalogue(),
        lifecycleApi.listMyCrops(),
      ]);
      setCatalogue(cat);
      setMyCrops(mine);
      if (mine.length > 0 && !selectedCropId) {
        setSelectedCropId(mine[0].id);
      }
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, selectedCropId, t]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const openEnrollModal = (presetCrop) => {
    const crop = presetCrop || catalogue[0];
    const tpl = crop?.templates?.[0];
    setEnrollForm({
      crop_id: crop ? String(crop.id) : '',
      template_id: tpl ? String(tpl.id) : '',
      plot_name: '',
      area_acres: '2.50',
      sowing_date: new Date().toISOString().slice(0, 10),
      notes: '',
    });
    setEnrollOpen(true);
  };

  const handleEnrollSubmit = async (e) => {
    e.preventDefault();
    if (previewMode) {
      const crop = catalogue.find((c) => String(c.id) === enrollForm.crop_id) || catalogue[0];
      const tpl = crop?.templates?.[0];
      const newPlot = {
        ...PREVIEW_FARMER_CROPS[0],
        id: Date.now(),
        crop_id: crop.id,
        crop_name_en: crop.name_en,
        crop_name_te: crop.name_te,
        template_name_en: tpl?.name_en || '',
        template_name_te: tpl?.name_te || '',
        plot_name: enrollForm.plot_name,
        area_acres: enrollForm.area_acres,
        sowing_date: enrollForm.sowing_date,
        days_elapsed: 0,
        progress_percent: 1,
      };
      setMyCrops([newPlot, ...myCrops]);
      setSelectedCropId(newPlot.id);
      setEnrollOpen(false);
      return;
    }

    try {
      const created = await lifecycleApi.enrollCrop({
        crop_id: Number(enrollForm.crop_id),
        template_id: Number(enrollForm.template_id),
        plot_name: enrollForm.plot_name,
        area_acres: enrollForm.area_acres,
        sowing_date: enrollForm.sowing_date,
        notes: enrollForm.notes || null,
      });
      setEnrollOpen(false);
      setSelectedCropId(created.id);
      await loadData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to enroll crop');
    }
  };

  const handleTaskToggle = async (task) => {
    const nextStatus = task.status === 'completed' ? 'pending' : 'completed';
    if (previewMode) {
      setMyCrops((prev) =>
        prev.map((fc) =>
          fc.id === selectedCropId
            ? {
                ...fc,
                tasks: fc.tasks.map((tk) =>
                  tk.id === task.id ? { ...tk, status: nextStatus } : tk
                ),
              }
            : fc
        )
      );
      return;
    }
    await lifecycleApi.updateTask(task.id, { status: nextStatus });
    loadData();
  };

  const activePlot = myCrops.find((c) => c.id === selectedCropId) || myCrops[0];
  const selectedCatalogueCrop = catalogue.find(
    (c) => String(c.id) === String(enrollForm.crop_id)
  );

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('crops.title')} />
        <LoadingSkeleton rows={5} />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title={t('crops.title')}
        subtitle="Select crops from the catalogue, track growth stages, complete irrigation/fertilizer schedules, and monitor pest risk windows."
        action={
          <button
            type="button"
            onClick={() => openEnrollModal(null)}
            className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors whitespace-nowrap"
          >
            <Plus className="w-4 h-4" />
            <span>{t('crops.enrollTitle')}</span>
          </button>
        }
      />

      {error && <ErrorBanner message={error} onRetry={loadData} />}

      {/* My Enrolled Plots & Interactive Timeline */}
      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-slate-900">{t('crops.myPlots')}</h2>
        {!myCrops.length ? (
          <EmptyState
            title="No crop plots enrolled"
            description="Choose a crop below to start tracking growth stages and automated field tasks."
            actionLabel={t('crops.enrollTitle')}
            onAction={() => openEnrollModal(null)}
          />
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* Plot List */}
            <div className="lg:col-span-4 space-y-3">
              {myCrops.map((fc) => (
                <button
                  key={fc.id}
                  type="button"
                  onClick={() => setSelectedCropId(fc.id)}
                  className={`w-full text-left p-4 rounded-xl border transition-colors ${
                    activePlot?.id === fc.id
                      ? 'bg-emerald-50 border-emerald-700'
                      : 'bg-white border-slate-200 hover:border-emerald-300'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-slate-900 truncate">
                      {fc.plot_name}
                    </span>
                    <StatusText status={fc.status} />
                  </div>
                  <div className="mt-1 text-xs text-slate-600">
                    {pickLang(fc, 'crop_name', lang)} · {fc.area_acres} {t('common.acres')}
                  </div>
                  <div className="mt-3 flex items-center justify-between text-xs text-slate-500">
                    <span>{pickLang(fc, 'current_stage', lang)}</span>
                    <span className="font-mono-num font-semibold text-emerald-900">
                      {fc.progress_percent}%
                    </span>
                  </div>
                </button>
              ))}
            </div>

            {/* Selected Plot Timeline & Risk Windows */}
            {activePlot && (
              <div className="lg:col-span-8 bg-white border border-slate-200 rounded-xl p-6 space-y-6">
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
                  <div>
                    <h3 className="text-lg font-semibold text-slate-900">
                      {activePlot.plot_name} — {pickLang(activePlot, 'crop_name', lang)}
                    </h3>
                    <p className="text-xs text-slate-500 mt-1">
                      {pickLang(activePlot, 'template_name', lang)} · {t('crops.sowingDate')}:{' '}
                      <span className="font-mono-num">{formatDate(activePlot.sowing_date)}</span> ·{' '}
                      {t('crops.expectedHarvest')}:{' '}
                      <span className="font-mono-num">{formatDate(activePlot.expected_harvest_date)}</span>
                    </p>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-slate-500">{t('crops.currentStage')}</div>
                    <div className="text-sm font-semibold text-emerald-900">
                      {pickLang(activePlot, 'current_stage', lang)}
                    </div>
                  </div>
                </div>

                {/* Growth Stage Stepper */}
                <div>
                  <h4 className="text-xs font-semibold text-slate-700 mb-3">
                    {t('crops.growthTimeline')}
                  </h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3">
                    {(activePlot.stages || []).map((st) => {
                      const isCurrent =
                        activePlot.days_elapsed >= st.start_day &&
                        activePlot.days_elapsed <= st.end_day;
                      const isDone = activePlot.days_elapsed > st.end_day;
                      return (
                        <div
                          key={st.id}
                          className={`p-3 rounded-lg border text-xs ${
                            isCurrent
                              ? 'bg-emerald-50 border-emerald-700 text-emerald-950'
                              : isDone
                                ? 'bg-slate-50 border-slate-200 text-slate-600'
                                : 'bg-white border-slate-200 text-slate-700'
                          }`}
                        >
                          <div className="font-mono-num text-[11px] text-slate-500">
                            Day {st.start_day}–{st.end_day}
                          </div>
                          <div className="mt-1 font-semibold">
                            {pickLang(st, 'name', lang)}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Pest & Disease Risk Windows */}
                {activePlot.active_risks?.length > 0 && (
                  <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 space-y-2">
                    <div className="flex items-center gap-2 text-xs font-semibold text-amber-900">
                      <AlertTriangle className="w-4 h-4" />
                      <span>{t('crops.riskWindows')}</span>
                    </div>
                    {activePlot.active_risks.map((risk) => (
                      <div key={risk.id} className="text-xs text-amber-900 space-y-1 pt-1">
                        <div className="font-semibold">
                          {pickLang(risk, 'pest_or_disease', lang)} (Day {risk.start_day}–{risk.end_day} · Severity: {risk.severity})
                        </div>
                        <p>{pickLang(risk, 'symptoms', lang)}</p>
                        <p className="font-medium">Mitigation: {pickLang(risk, 'mitigation', lang)}</p>
                      </div>
                    ))}
                  </div>
                )}

                {/* Tasks Table */}
                <div>
                  <h4 className="text-xs font-semibold text-slate-700 mb-3">
                    Stage Tasks ({activePlot.completed_tasks}/{activePlot.total_tasks})
                  </h4>
                  <div className="divide-y divide-slate-100 border border-slate-200 rounded-lg">
                    {(activePlot.tasks || []).map((tk) => (
                      <div
                        key={tk.id}
                        className="p-3.5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-2 text-xs text-slate-500">
                            <span className="capitalize font-medium text-emerald-800">
                              {tk.category.replace('_', ' ')}
                            </span>
                            <span aria-hidden="true">·</span>
                            <span>{pickLang(tk, 'stage_name', lang)}</span>
                            <span aria-hidden="true">·</span>
                            <span className="font-mono-num">{formatDate(tk.scheduled_date)}</span>
                          </div>
                          <div
                            className={`mt-1 text-sm font-medium ${
                              tk.status === 'completed'
                                ? 'line-through text-slate-400'
                                : 'text-slate-900'
                            }`}
                          >
                            {pickLang(tk, 'title', lang)}
                          </div>
                          {pickLang(tk, 'instructions', lang) && (
                            <p className="mt-0.5 text-xs text-slate-600">
                              {pickLang(tk, 'instructions', lang)}
                            </p>
                          )}
                        </div>
                        <button
                          type="button"
                          onClick={() => handleTaskToggle(tk)}
                          className={`px-3 py-1.5 text-xs font-medium rounded-lg border shrink-0 whitespace-nowrap inline-flex items-center gap-1.5 transition-colors ${
                            tk.status === 'completed'
                              ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                              : 'bg-white text-slate-700 border-slate-300 hover:bg-emerald-900 hover:text-white hover:border-emerald-900'
                          }`}
                        >
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{tk.status === 'completed' ? 'Completed' : 'Mark Done'}</span>
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </section>

      {/* Crop Catalogue */}
      <section className="space-y-4">
        <h2 className="text-lg font-semibold text-slate-900">{t('crops.catalogue')}</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {catalogue.map((crop) => {
            const imgSrc =
              crop.slug.includes('cotton')
                ? GENERATED_IMAGES.cotton
                : crop.slug.includes('paddy')
                  ? GENERATED_IMAGES.paddy
                  : null;
            return (
              <div
                key={crop.id}
                className="bg-white border border-slate-200 rounded-xl overflow-hidden flex flex-col justify-between"
              >
                <div>
                  <SafeImage
                    src={imgSrc}
                    alt={crop.name_en}
                    className="w-full h-36 object-cover"
                    fallbackTitle={pickLang(crop, 'name', lang)}
                  />
                  <div className="p-4">
                    <div className="text-xs text-slate-500">
                      {crop.category} · <span className="capitalize">{crop.default_season}</span>
                    </div>
                    <h3 className="mt-1 text-base font-semibold text-slate-900">
                      {pickLang(crop, 'name', lang)}
                    </h3>
                    <p className="mt-1 text-xs text-slate-600 line-clamp-2">
                      {pickLang(crop, 'description', lang)}
                    </p>
                  </div>
                </div>
                <div className="px-4 pb-4">
                  <button
                    type="button"
                    onClick={() => openEnrollModal(crop)}
                    className="w-full py-2 px-3 text-xs font-medium text-emerald-900 bg-emerald-50 hover:bg-emerald-100 border border-emerald-200 rounded-lg transition-colors inline-flex items-center justify-center gap-1.5"
                  >
                    <Sprout className="w-3.5 h-3.5" />
                    <span>{t('crops.enrollTitle')}</span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Enroll Modal */}
      <Modal
        open={enrollOpen}
        onClose={() => setEnrollOpen(false)}
        title={t('crops.enrollTitle')}
      >
        <form onSubmit={handleEnrollSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Crop</label>
            <select
              required
              value={enrollForm.crop_id}
              onChange={(e) => {
                const c = catalogue.find((x) => String(x.id) === e.target.value);
                setEnrollForm({
                  ...enrollForm,
                  crop_id: e.target.value,
                  template_id: c?.templates?.[0] ? String(c.templates[0].id) : '',
                });
              }}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              {catalogue.map((c) => (
                <option key={c.id} value={c.id}>
                  {pickLang(c, 'name', lang)}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Template / Variety</label>
            <select
              required
              value={enrollForm.template_id}
              onChange={(e) => setEnrollForm({ ...enrollForm, template_id: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              {(selectedCatalogueCrop?.templates || []).map((tpl) => (
                <option key={tpl.id} value={tpl.id}>
                  {pickLang(tpl, 'name', lang)} ({tpl.duration_days} days)
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">
                {t('crops.plotName')}
              </label>
              <input
                type="text"
                required
                value={enrollForm.plot_name}
                onChange={(e) => setEnrollForm({ ...enrollForm, plot_name: e.target.value })}
                placeholder="North Tank Plot"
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
                min="0.1"
                required
                value={enrollForm.area_acres}
                onChange={(e) => setEnrollForm({ ...enrollForm, area_acres: e.target.value })}
                className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">
              {t('crops.sowingDate')}
            </label>
            <input
              type="date"
              required
              value={enrollForm.sowing_date}
              onChange={(e) => setEnrollForm({ ...enrollForm, sowing_date: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setEnrollOpen(false)}
              className="px-4 py-2 text-sm font-medium text-slate-700 bg-slate-100 rounded-lg"
            >
              {t('common.cancel')}
            </button>
            <button
              type="submit"
              className="px-4 py-2 text-sm font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg"
            >
              {t('common.submit')}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}
