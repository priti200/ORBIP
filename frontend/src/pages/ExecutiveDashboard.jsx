import { useEffect, useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell,
  Area,
  AreaChart
} from 'recharts';
import { DollarSign, AlertTriangle, Activity, Database, TrendingUp, TrendingDown } from 'lucide-react';
import {
  getFinancialImpact,
  getMonthlyIncidentTrend,
  getSLACompliance,
  getServiceRiskRanking
} from '../api';
import KPICard from '../components/KPICard';
import LoadingSpinner from '../components/LoadingSpinner';

const COLORS = {
  primary: '#2563eb',
  danger: '#dc2626',
  warning: '#f59e0b',
  success: '#10b981',
  slate: '#64748b'
};

function heatmapColor(score) {
  if (score >= 45) return COLORS.danger;
  if (score >= 30) return '#ea580c'; // orange-600
  if (score >= 20) return COLORS.warning;
  if (score >= 12) return '#eab308'; // yellow-500
  return COLORS.success;
}

const CustomTooltip = ({ active, payload, label, formatter }) => {
  if (active && payload && payload.length) {
    return (
      <div className="bg-white p-3 border border-gray-100 shadow-lg rounded-lg text-sm">
        <p className="font-semibold text-gray-900 mb-2">{label}</p>
        {payload.map((entry, index) => (
          <div key={index} className="flex items-center gap-2 mb-1">
            <div className="w-2 h-2 rounded-full" style={{ backgroundColor: entry.color }} />
            <span className="text-gray-500">{entry.name}:</span>
            <span className="font-medium text-gray-900">
              {formatter ? formatter(entry.value) : entry.value}
            </span>
          </div>
        ))}
      </div>
    );
  }
  return null;
};

export default function ExecutiveDashboard() {
  const [loading, setLoading] = useState(true);
  const [riskData, setRiskData] = useState([]);
  const [slaData, setSlaData] = useState([]);
  const [financialData, setFinancialData] = useState([]);
  const [trendData, setTrendData] = useState([]);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [riskRes, slaRes, financialRes, trendRes] = await Promise.all([
          getServiceRiskRanking(),
          getSLACompliance(),
          getFinancialImpact(),
          getMonthlyIncidentTrend(6)
        ]);
        setRiskData(riskRes.data);
        setSlaData(slaRes.data);
        setFinancialData(financialRes.data);
        setTrendData(trendRes.data);
      } catch (error) {
        console.error('Failed to load executive dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  const totalRevenueLoss = useMemo(
    () => financialData.reduce((sum, item) => sum + item.total_revenue_loss, 0),
    [financialData]
  );

  const avgSLABreachRate = useMemo(() => {
    if (!slaData.length) return 0;
    return slaData.reduce((sum, item) => sum + item.breach_percentage, 0) / slaData.length;
  }, [slaData]);

  const highestRiskService = riskData.length ? riskData[0].service_name : 'N/A';
  const highestRiskScore = riskData.length ? riskData[0].avg_risk_score : 0;

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 tracking-tight">Executive Overview</h2>
          <p className="mt-1 text-sm text-gray-500">
            Real-time operational risk intelligence and financial impact analysis.
          </p>
        </div>
        <div className="mt-4 md:mt-0 flex items-center gap-3">
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-50 text-green-700 border border-green-100">
            <div className="w-1.5 h-1.5 rounded-full bg-green-500 mr-2 animate-pulse" />
            System Operational
          </span>
          <span className="text-sm text-gray-400">Last updated: Just now</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          title="Total Revenue Loss"
          value={`$${totalRevenueLoss.toLocaleString(undefined, { maximumFractionDigits: 0 })}`}
          subtitle="Estimated impact (90d)"
          trend="12% vs last qtr"
          trendDirection="down"
          color="red"
          icon={DollarSign}
        />
        <KPICard
          title="SLA Breach Rate"
          value={`${avgSLABreachRate.toFixed(1)}%`}
          subtitle="Avg across services"
          trend={avgSLABreachRate > 5 ? "Critical" : "Stable"}
          trendDirection={avgSLABreachRate > 10 ? "up" : "neutral"}
          color={avgSLABreachRate > 20 ? 'red' : 'blue'}
          icon={Activity}
        />
        <KPICard
          title="Highest Risk Service"
          value={highestRiskService}
          subtitle={`Risk Score: ${highestRiskScore.toFixed(0)}/100`}
          trend="Needs Attention"
          trendDirection="up"
          color="yellow"
          icon={AlertTriangle}
        />
        <KPICard
          title="Monitored Services"
          value={riskData.length}
          subtitle="Active endpoints"
          trend="100% Uptime"
          trendDirection="neutral"
          color="green"
          icon={Database}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <Activity className="w-5 h-5 text-gray-400" />
              Risk Heatmap
            </h3>
            <select className="text-sm border-gray-200 rounded-lg text-gray-500 focus:ring-blue-500 focus:border-blue-500">
              <option>Sort by Risk</option>
              <option>Sort by Name</option>
            </select>
          </div>
          <ResponsiveContainer width="100%" height={320}>
            <BarChart data={riskData} layout="vertical" margin={{ left: 0, right: 30, top: 0, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#f1f5f9" />
              <XAxis type="number" hide />
              <YAxis
                type="category"
                dataKey="service_name"
                width={150}
                tick={{ fontSize: 12, fill: '#64748b' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip content={<CustomTooltip formatter={(val) => val.toFixed(2)} />} />
              <Bar dataKey="avg_risk_score" name="Risk Score" radius={[0, 4, 4, 0]} barSize={24}>
                {riskData.map((entry) => (
                  <Cell key={entry.service_id} fill={heatmapColor(entry.avg_risk_score)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-gray-400" />
              Incident & Impact Trends
            </h3>
            <div className="flex gap-2">
              <span className="flex items-center text-xs text-gray-500">
                <span className="w-2 h-2 rounded-full bg-blue-500 mr-1"></span> Incidents
              </span>
              <span className="flex items-center text-xs text-gray-500">
                <span className="w-2 h-2 rounded-full bg-red-500 mr-1"></span> Impact ($)
              </span>
            </div>
          </div>
          <ResponsiveContainer width="100%" height={320}>
            <AreaChart data={trendData}>
              <defs>
                <linearGradient id="colorIncidents" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={COLORS.primary} stopOpacity={0.1} />
                  <stop offset="95%" stopColor={COLORS.primary} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis
                dataKey="month"
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                dy={10}
              />
              <YAxis
                yAxisId="left"
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
              />
              <YAxis
                yAxisId="right"
                orientation="right"
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                tickFormatter={(val) => `$${val / 1000}k`}
              />
              <Tooltip content={<CustomTooltip />} />
              <Area
                yAxisId="left"
                type="monotone"
                dataKey="incident_count"
                stroke={COLORS.primary}
                fillOpacity={1}
                fill="url(#colorIncidents)"
                strokeWidth={2}
                name="Incidents"
              />
              <Line
                yAxisId="right"
                type="monotone"
                dataKey="total_loss"
                stroke={COLORS.danger}
                strokeWidth={2}
                dot={{ r: 4, fill: COLORS.danger, strokeWidth: 2, stroke: '#fff' }}
                name="Revenue Loss"
              />
            </AreaChart>
          </ResponsiveContainer>
        </section>
      </div>
    </div>
  );
}
