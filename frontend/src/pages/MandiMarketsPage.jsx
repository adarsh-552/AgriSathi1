import { useCallback, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { BellPlus, Info, Trash2 } from 'lucide-react';
import { marketsApi } from '../api/services';
import { useAuth } from '../context/AuthContext';
import { formatDate, formatINR, pickLang } from '../utils/formatters';
import { PREVIEW_COMMODITIES, PREVIEW_MARKETS, PREVIEW_PRICES } from '../utils/previewFallback';
import {
  DataOriginTag,
  ErrorBanner,
  LoadingSkeleton,
  PageHeader,
} from '../components/ui';

export default function MandiMarketsPage() {
  const { t, i18n } = useTranslation();
  const lang = i18n.language;
  const { previewMode } = useAuth();

  const [markets, setMarkets] = useState([]);
  const [commodities, setCommodities] = useState([]);
  const [selectedCommodity, setSelectedCommodity] = useState('');
  const [selectedMarket, setSelectedMarket] = useState('');
  const [prices, setPrices] = useState([]);
  const [trends, setTrends] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [alertForm, setAlertForm] = useState({
    commodity_id: '',
    market_id: '',
    target_price: '',
    condition: 'above',
  });

  const loadMeta = useCallback(async () => {
    setLoading(true);
    setError('');
    if (previewMode) {
      setMarkets(PREVIEW_MARKETS);
      setCommodities(PREVIEW_COMMODITIES);
      setSelectedCommodity(String(PREVIEW_COMMODITIES[0].id));
      setAlertForm((f) => ({ ...f, commodity_id: String(PREVIEW_COMMODITIES[0].id) }));
      setLoading(false);
      return;
    }

    try {
      const [mList, cList, aList] = await Promise.all([
        marketsApi.listMarkets(),
        marketsApi.listCommodities(),
        marketsApi.listAlerts().catch(() => []),
      ]);
      setMarkets(mList);
      setCommodities(cList);
      setAlerts(aList);
      if (cList.length > 0) {
        const firstId = String(cList[0].id);
        setSelectedCommodity(firstId);
        setAlertForm((f) => ({ ...f, commodity_id: firstId }));
      }
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    } finally {
      setLoading(false);
    }
  }, [previewMode, t]);

  useEffect(() => {
    loadMeta();
  }, [loadMeta]);

  const loadMarketData = useCallback(async () => {
    if (!selectedCommodity) return;
    if (previewMode) {
      const filtered = PREVIEW_PRICES.filter(
        (p) =>
          String(p.commodity_id) === selectedCommodity &&
          (!selectedMarket || String(p.market_id) === selectedMarket)
      );
      setPrices(filtered);
      setTrends([
        { arrival_date: 'Day -6', min_price: 2220, max_price: 2420, modal_price: 2330 },
        { arrival_date: 'Day -4', min_price: 2245, max_price: 2450, modal_price: 2355 },
        { arrival_date: 'Day -2', min_price: 2255, max_price: 2470, modal_price: 2370 },
        { arrival_date: 'Today', min_price: 2260, max_price: 2480, modal_price: 2380 },
      ]);
      setComparison(
        PREVIEW_PRICES.filter((p) => String(p.commodity_id) === selectedCommodity).map((p) => ({
          market_name_en: p.market_name_en,
          modal_price: Number(p.modal_price),
        }))
      );
      return;
    }

    try {
      const params = {
        commodity_id: Number(selectedCommodity),
        market_id: selectedMarket ? Number(selectedMarket) : undefined,
        days: 14,
      };
      const [pRows, tRows, cRows] = await Promise.all([
        marketsApi.listPrices(params),
        marketsApi.getTrends(params),
        marketsApi.compareMarkets(Number(selectedCommodity)),
      ]);
      setPrices(pRows);
      setTrends(
        tRows.map((pt) => ({
          arrival_date: pt.arrival_date,
          min_price: Number(pt.min_price),
          max_price: Number(pt.max_price),
          modal_price: Number(pt.modal_price),
        }))
      );
      setComparison(
        cRows.map((item) => ({
          market_name_en: item.market_name_en,
          modal_price: Number(item.modal_price),
        }))
      );
    } catch (err) {
      setError(err.response?.data?.detail || t('common.error'));
    }
  }, [previewMode, selectedCommodity, selectedMarket, t]);

  useEffect(() => {
    loadMarketData();
  }, [loadMarketData]);

  const handleCreateAlert = async (e) => {
    e.preventDefault();
    if (!alertForm.target_price) return;
    if (previewMode) {
      const comm = commodities.find((c) => String(c.id) === alertForm.commodity_id);
      setAlerts((prev) => [
        {
          id: Date.now(),
          commodity_name_en: comm?.name_en || '',
          commodity_name_te: comm?.name_te || '',
          market_name_en: null,
          target_price: alertForm.target_price,
          condition: alertForm.condition,
          is_active: true,
        },
        ...prev,
      ]);
      setAlertForm((f) => ({ ...f, target_price: '' }));
      return;
    }

    try {
      await marketsApi.createAlert({
        commodity_id: Number(alertForm.commodity_id),
        market_id: alertForm.market_id ? Number(alertForm.market_id) : null,
        target_price: alertForm.target_price,
        condition: alertForm.condition,
      });
      setAlertForm((f) => ({ ...f, target_price: '' }));
      const aList = await marketsApi.listAlerts();
      setAlerts(aList);
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not create price alert');
    }
  };

  const handleDeleteAlert = async (id) => {
    if (previewMode) {
      setAlerts((prev) => prev.filter((a) => a.id !== id));
      return;
    }
    await marketsApi.deleteAlert(id);
    setAlerts((prev) => prev.filter((a) => a.id !== id));
  };

  if (loading) {
    return (
      <div className="space-y-6">
        <PageHeader title={t('markets.title')} />
        <LoadingSkeleton rows={5} />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <PageHeader title={t('markets.title')} subtitle={t('markets.demoNotice')} />

      {error && <ErrorBanner message={error} onRetry={loadMeta} />}

      {/* Transparent Demo Notice */}
      <div className="bg-amber-50 border border-amber-200 rounded-xl p-3.5 flex items-center gap-2.5 text-xs text-amber-900">
        <Info className="w-4 h-4 shrink-0" />
        <span>{t('markets.demoNotice')}</span>
      </div>

      {/* Filters */}
      <div className="bg-white border border-slate-200 rounded-xl p-4 flex flex-wrap items-center gap-4">
        <div className="min-w-[220px] flex-1">
          <label className="block text-xs font-medium text-slate-600 mb-1">Commodity</label>
          <select
            value={selectedCommodity}
            onChange={(e) => setSelectedCommodity(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
          >
            {commodities.map((c) => (
              <option key={c.id} value={c.id}>
                {pickLang(c, 'name', lang)} ({c.unit})
              </option>
            ))}
          </select>
        </div>

        <div className="min-w-[220px] flex-1">
          <label className="block text-xs font-medium text-slate-600 mb-1">Market Yard</label>
          <select
            value={selectedMarket}
            onChange={(e) => setSelectedMarket(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
          >
            <option value="">All Markets</option>
            {markets.map((m) => (
              <option key={m.id} value={m.id}>
                {pickLang(m, 'name', lang)} ({m.state})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">
            {t('markets.trendTitle')}
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="arrival_date" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Area
                  type="monotone"
                  dataKey="max_price"
                  stroke="#16a34a"
                  fill="#dcfce7"
                  name="Max"
                />
                <Area
                  type="monotone"
                  dataKey="modal_price"
                  stroke="#14532d"
                  fill="#bbf7d0"
                  name="Modal"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">
            {t('markets.compareTitle')}
          </h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparison}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="market_name_en" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="modal_price" fill="#166534" radius={[6, 6, 0, 0]} name="Modal INR" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Daily Prices Table & Price Alerts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-5 overflow-x-auto">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">
            Current & Historical Mandi Rates
          </h2>
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="border-b border-slate-200 text-xs text-slate-500">
                <th className="py-2 font-medium">Date</th>
                <th className="py-2 font-medium">Market</th>
                <th className="py-2 font-medium text-right">{t('markets.minPrice')}</th>
                <th className="py-2 font-medium text-right">{t('markets.maxPrice')}</th>
                <th className="py-2 font-medium text-right">{t('markets.modalPrice')}</th>
                <th className="py-2 font-medium text-right">Origin</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {prices.map((row) => (
                <tr key={row.id} className="hover:bg-slate-50">
                  <td className="py-2.5 text-xs font-mono-num text-slate-600">
                    {formatDate(row.arrival_date)}
                  </td>
                  <td className="py-2.5 text-slate-900 font-medium">
                    {pickLang(row, 'market_name', lang)}
                  </td>
                  <td className="py-2.5 text-right font-mono-num text-slate-600">
                    {formatINR(row.min_price)}
                  </td>
                  <td className="py-2.5 text-right font-mono-num text-slate-600">
                    {formatINR(row.max_price)}
                  </td>
                  <td className="py-2.5 text-right font-mono-num font-semibold text-emerald-900">
                    {formatINR(row.modal_price)}
                  </td>
                  <td className="py-2.5 text-right">
                    <DataOriginTag
                      isDemo={row.is_demo_data}
                      demoText={t('common.demoLabel')}
                      liveText={t('common.liveLabel')}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Price Alerts Panel */}
        <div className="bg-white border border-slate-200 rounded-xl p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900 flex items-center gap-2">
            <BellPlus className="w-4 h-4 text-emerald-800" />
            <span>{t('markets.alertsTitle')}</span>
          </h2>
          <form onSubmit={handleCreateAlert} className="space-y-3">
            <select
              value={alertForm.commodity_id}
              onChange={(e) => setAlertForm({ ...alertForm, commodity_id: e.target.value })}
              className="w-full px-3 py-2 text-xs border border-slate-300 rounded-lg bg-white"
            >
              {commodities.map((c) => (
                <option key={c.id} value={c.id}>
                  {pickLang(c, 'name', lang)}
                </option>
              ))}
            </select>

            <div className="grid grid-cols-2 gap-2">
              <select
                value={alertForm.condition}
                onChange={(e) => setAlertForm({ ...alertForm, condition: e.target.value })}
                className="w-full px-2.5 py-2 text-xs border border-slate-300 rounded-lg bg-white"
              >
                <option value="above">{t('markets.conditionAbove')}</option>
                <option value="below">{t('markets.conditionBelow')}</option>
              </select>
              <input
                type="number"
                required
                min="1"
                placeholder={t('markets.targetPrice')}
                value={alertForm.target_price}
                onChange={(e) => setAlertForm({ ...alertForm, target_price: e.target.value })}
                className="w-full px-3 py-2 text-xs border border-slate-300 rounded-lg"
              />
            </div>

            <button
              type="submit"
              className="w-full py-2 px-3 text-xs font-medium text-white bg-emerald-900 hover:bg-emerald-800 rounded-lg transition-colors"
            >
              {t('markets.createAlert')}
            </button>
          </form>

          <div className="pt-3 border-t border-slate-100 space-y-2">
            {alerts.map((a) => (
              <div
                key={a.id}
                className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between gap-2 text-xs"
              >
                <div>
                  <div className="font-medium text-slate-900">
                    {pickLang(a, 'commodity_name', lang)}
                  </div>
                  <div className="text-slate-600 font-mono-num">
                    {a.condition} {formatINR(a.target_price)}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => handleDeleteAlert(a.id)}
                  aria-label="Delete alert"
                  className="p-1.5 text-slate-500 hover:text-red-700"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
