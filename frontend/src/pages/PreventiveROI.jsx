import { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis, ReferenceLine, LabelList } from 'recharts';
import { TrendingUp, Coins, Percent, ArrowRightCircle, Target } from 'lucide-react';
import { getROIAnalysis } from '../api';
import LoadingSpinner from '../components/LoadingSpinner';

const ROI_COLORS = {
  Excellent: '#059669', // emerald-600
  Good: '#2563eb',      // blue-600
  Fair: '#d97706',      // amber-600
  Poor: '#dc2626'       // red-600
};

const MetricCard = ({ label, value, icon: Icon, color }) => (
  <div className="bg-white p-4 rounded-lg border border-gray-100 flex items-center gap-4">
    <div className={`p-2 rounded-lg ${color}`}>
      <Icon className="w-5 h-5 text-white" />
    </div>
    <div>
      <p className="text-xs font-medium text-gray-500 uppercase">{label}</p>
      <p className="text-lg font-bold text-gray-900">{value}</p>
    </div>
  </div>
);

export default function PreventiveROI() {
  const [loading, setLoading] = useState(true);
  const [actions, setActions] = useState([]);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const response = await getROIAnalysis();
        setActions(response.data);
      } catch (error) {
        console.error('Failed to load ROI analysis:', error);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, []);

  if (loading) return <LoadingSpinner />;
  const topAction = actions.length > 0 ? actions[0] : null;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 tracking-tight">Preventive ROI Analysis</h2>
        <p className="mt-1 text-sm text-gray-500">
          Strategic investment analysis for recurrence reduction initiates.
        </p>
      </div>

      {topAction && (
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-100 rounded-2xl p-8 relative overflow-hidden">
          <div className="absolute top-0 right-0 p-8 opacity-5">
            <Target className="w-64 h-64 text-blue-600" />
          </div>

          <div className="relative z-10">
            <div className="flex items-center gap-2 mb-4">
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                Top Recommendation
              </span>
            </div>

            <h3 className="text-2xl font-bold text-gray-900 mb-2">{topAction.action_description}</h3>
            <p className="text-gray-600 mb-8 max-w-2xl">
              Targeting recurrence group: <span className="font-mono text-blue-600 font-semibold">{topAction.incident_group_id}</span>
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <MetricCard
                label="Implementation Cost"
                value={`$${topAction.estimated_cost.toLocaleString()}`}
                icon={Coins}
                color="bg-slate-500"
              />
              <MetricCard
                label="Annual Loss Exposure"
                value={`$${topAction.annual_loss_estimate.toLocaleString()}`}
                icon={TrendingUp}
                color="bg-red-500"
              />
              <MetricCard
                label="Projected Reduction"
                value={`${topAction.recurrence_reduction_percentage}%`}
                icon={Percent}
                color="bg-blue-500"
              />
              <MetricCard
                label="Projected ROI"
                value={`${topAction.calculated_roi.toFixed(0)}%`}
                icon={ArrowRightCircle}
                color="bg-emerald-600"
              />
            </div>
          </div>
        </div>
      )}

      <section className="bg-white border border-gray-200 rounded-xl shadow-sm p-6">
        <div className="flex items-center justify-between mb-8">
          <h3 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-gray-400" />
            ROI Comparative Ranking
          </h3>
          <div className="flex gap-4 text-xs text-gray-500">
            <div className="flex items-center"><div className="w-3 h-3 bg-emerald-600 rounded mr-2"></div> Excellent (>200%)</div>
            <div className="flex items-center"><div className="w-3 h-3 bg-blue-600 rounded mr-2"></div> Good (100-200%)</div>
            <div className="flex items-center"><div className="w-3 h-3 bg-amber-600 rounded mr-2"></div> Fair (50-100%)</div>
          </div>
        </div>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={actions} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
            <XAxis
              dataKey="incident_group_id"
              angle={-25}
              textAnchor="end"
              tick={{ fontSize: 11, fill: '#64748b' }}
              interval={0}
            />
            <YAxis
              tickFormatter={(val) => `${val}%`}
              tick={{ fontSize: 12, fill: '#94a3b8' }}
              axisLine={false}
              tickLine={false}
            />
            <Tooltip
              cursor={{ fill: '#f8fafc' }}
              contentStyle={{ borderRadius: '8px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
              formatter={(value) => [`${Number(value).toFixed(1)}%`, 'ROI']}
            />
            <ReferenceLine y={0} stroke="#cbd5e1" />
            <Bar dataKey="calculated_roi" radius={[4, 4, 0, 0]} barSize={50}>
              {actions.map((action) => (
                <Cell key={action.action_id} fill={ROI_COLORS[action.roi_category] || '#6b7280'} />
              ))}
              <LabelList dataKey="calculated_roi" position="top" formatter={(val) => `${val.toFixed(0)}%`} fontSize={11} fill="#64748b" />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </section>
    </div>
  );
}
