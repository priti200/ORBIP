import { useEffect, useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell
} from 'recharts';
import { AlertCircle, Clock, DollarSign, Activity, Server, ShieldAlert } from 'lucide-react';
import { getIncidents, getServices } from '../api';
import LoadingSpinner from '../components/LoadingSpinner';

const PIE_COLORS = ['#2563eb', '#0ea5e9', '#1d4ed8', '#38bdf8', '#93c5fd', '#cbd5e1'];

function groupByMonth(incidents, metric) {
  const map = incidents.reduce((acc, incident) => {
    const key = new Date(incident.start_time).toISOString().slice(0, 7);
    if (!acc[key]) acc[key] = { month: key, value: 0, count: 0 };
    acc[key].value += Number(incident[metric] || 0);
    acc[key].count += 1;
    return acc;
  }, {});

  return Object.values(map)
    .sort((a, b) => a.month.localeCompare(b.month))
    .map((item) => ({
      month: item.month,
      value: item.count > 0 ? item.value / item.count : 0
    }));
}

const StatCard = ({ title, value, subtext, icon: Icon, colorClass }) => (
  <div className="bg-white p-6 rounded-xl border border-gray-200 shadow-sm flex items-start justify-between">
    <div>
      <p className="text-sm font-medium text-gray-500">{title}</p>
      <h3 className="text-2xl font-bold text-gray-900 mt-2">{value}</h3>
      <p className="text-sm text-gray-400 mt-1">{subtext}</p>
    </div>
    <div className={`p-3 rounded-lg ${colorClass}`}>
      <Icon className="w-6 h-6" />
    </div>
  </div>
);

export default function ServiceRiskAnalysis() {
  const [loading, setLoading] = useState(true);
  const [services, setServices] = useState([]);
  const [selectedService, setSelectedService] = useState(null);
  const [incidents, setIncidents] = useState([]);

  useEffect(() => {
    const loadServices = async () => {
      try {
        const serviceResponse = await getServices();
        setServices(serviceResponse.data);
        if (serviceResponse.data.length > 0) {
          setSelectedService(serviceResponse.data[0].id);
        }
      } catch (error) {
        console.error('Failed to load services:', error);
      } finally {
        setLoading(false);
      }
    };

    loadServices();
  }, []);

  useEffect(() => {
    if (!selectedService) return;
    const loadIncidents = async () => {
      try {
        const incidentsResponse = await getIncidents({ service_id: selectedService });
        setIncidents(incidentsResponse.data);
      } catch (error) {
        console.error('Failed to load service incidents:', error);
      }
    };
    loadIncidents();
  }, [selectedService]);

  const selectedServiceData = services.find((service) => service.id === selectedService);

  const riskTrendData = useMemo(
    () => groupByMonth(incidents, 'decision_risk_score').map((row) => ({ month: row.month, risk_score: row.value })),
    [incidents]
  );

  const escalationTrendData = useMemo(
    () =>
      groupByMonth(incidents, 'escalation_delay_minutes').map((row) => ({
        month: row.month,
        escalation_delay: row.value
      })),
    [incidents]
  );

  const recurrenceData = useMemo(() => {
    const groups = incidents.reduce((acc, incident) => {
      const key = incident.recurrence_group_id || 'one-off';
      if (!acc[key]) acc[key] = 0;
      acc[key] += 1;
      return acc;
    }, {});

    return Object.entries(groups)
      .map(([group, count]) => ({ group, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 8);
  }, [incidents]);

  const financialBreakdownData = useMemo(() => {
    const breakdown = incidents.reduce((acc, incident) => {
      const key = incident.root_cause_category || 'Unknown';
      if (!acc[key]) acc[key] = 0;
      acc[key] += incident.estimated_revenue_loss;
      return acc;
    }, {});

    return Object.entries(breakdown)
      .map(([name, value]) => ({ name, value: Number(value.toFixed(2)) }))
      .sort((a, b) => b.value - a.value);
  }, [incidents]);

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 tracking-tight">Service Risk Analysis</h2>
          <p className="mt-1 text-sm text-gray-500">
            Deep dive into service stability, risk trends, and financial exposure.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-white p-1 rounded-lg border border-gray-200 shadow-sm">
          <div className="px-3 py-2 bg-gray-50 border-r border-gray-100">
            <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Service</span>
          </div>
          <select
            value={selectedService || ''}
            onChange={(event) => setSelectedService(Number(event.target.value))}
            className="block w-64 pl-3 pr-10 py-2 text-base border-0 focus:outline-none focus:ring-0 sm:text-sm rounded-md"
          >
            {services.map((service) => (
              <option key={service.id} value={service.id}>
                {service.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {selectedServiceData && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <StatCard
            title="Business Criticality"
            value={`${selectedServiceData.business_criticality_score}/5`}
            subtext="Impact Level"
            icon={AlertCircle}
            colorClass="bg-purple-50 text-purple-600"
          />
          <StatCard
            title="Revenue Velocity"
            value={`$${selectedServiceData.avg_revenue_per_hour.toLocaleString()}/hr`}
            subtext="Potential Loss Rate"
            icon={DollarSign}
            colorClass="bg-emerald-50 text-emerald-600"
          />
          <StatCard
            title="SLA Threshold"
            value={`${selectedServiceData.sla_threshold_minutes} min`}
            subtext="Breach Limit"
            icon={Clock}
            colorClass="bg-blue-50 text-blue-600"
          />
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center gap-2 mb-6">
            <div className="p-2 bg-rose-50 rounded-lg">
              <Activity className="w-5 h-5 text-rose-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">Risk Score Trend</h3>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={riskTrendData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis
                dataKey="month"
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                dy={10}
              />
              <YAxis
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                formatter={(value) => [Number(value).toFixed(2), 'Risk Score']}
              />
              <Line
                type="monotone"
                dataKey="risk_score"
                stroke="#e11d48"
                strokeWidth={3}
                dot={{ r: 4, strokeWidth: 2, stroke: '#fff', fill: '#e11d48' }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </section>

        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center gap-2 mb-6">
            <div className="p-2 bg-amber-50 rounded-lg">
              <Clock className="w-5 h-5 text-amber-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">Escalation Efficiency</h3>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={escalationTrendData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis
                dataKey="month"
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
                dy={10}
              />
              <YAxis
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                formatter={(value) => [`${Number(value).toFixed(1)} min`, 'Delay']}
              />
              <Line
                type="monotone"
                dataKey="escalation_delay"
                stroke="#d97706"
                strokeWidth={3}
                dot={{ r: 4, strokeWidth: 2, stroke: '#fff', fill: '#d97706' }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </section>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-8">
        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center gap-2 mb-6">
            <div className="p-2 bg-blue-50 rounded-lg">
              <Server className="w-5 h-5 text-blue-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">Top Recurring Issues</h3>
          </div>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={recurrenceData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis
                dataKey="group"
                angle={0}
                textAnchor="middle"
                tick={{ fontSize: 11, fill: '#64748b' }}
                axisLine={false}
                tickLine={false}
                interval={0}
              />
              <YAxis
                tick={{ fontSize: 12, fill: '#94a3b8' }}
                axisLine={false}
                tickLine={false}
              />
              <Tooltip
                contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                cursor={{ fill: '#f8fafc' }}
              />
              <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} barSize={40} />
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
          <div className="flex items-center gap-2 mb-6">
            <div className="p-2 bg-green-50 rounded-lg">
              <DollarSign className="w-5 h-5 text-green-600" />
            </div>
            <h3 className="text-lg font-semibold text-gray-900">Loss Attribution</h3>
          </div>
          <div className="flex items-center justify-center">
            <ResponsiveContainer width="100%" height={280}>
              <PieChart>
                <Pie
                  data={financialBreakdownData}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={60}
                  outerRadius={100}
                  paddingAngle={5}
                >
                  {financialBreakdownData.map((entry, index) => (
                    <Cell key={entry.name} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `$${Number(value).toLocaleString()}`} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 mt-4">
            {financialBreakdownData.map((entry, index) => (
              <div key={entry.name} className="flex items-center text-sm">
                <div className="w-3 h-3 rounded-full mr-2" style={{ backgroundColor: PIE_COLORS[index % PIE_COLORS.length] }}></div>
                <span className="text-gray-600 truncate">{entry.name}</span>
                <span className="ml-auto font-medium text-gray-900">${(entry.value / 1000).toFixed(0)}k</span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
