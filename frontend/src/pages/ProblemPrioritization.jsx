import { useEffect, useMemo, useState } from 'react';
import { ArrowUpDown, AlertTriangle, ChevronDown, ChevronUp, Search, Filter } from 'lucide-react';
import { getProblemPriorityMatrix } from '../api';
import LoadingSpinner from '../components/LoadingSpinner';
import PriorityBadge from '../components/PriorityBadge';

export default function ProblemPrioritization() {
  const [loading, setLoading] = useState(true);
  const [rows, setRows] = useState([]);
  const [sortField, setSortField] = useState('avg_risk_score');
  const [sortDirection, setSortDirection] = useState('desc');
  const [filterText, setFilterText] = useState('');

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const response = await getProblemPriorityMatrix();
        setRows(response.data);
      } catch (error) {
        console.error('Failed to load problem matrix:', error);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, []);

  const sortedRows = useMemo(() => {
    let data = [...rows];

    if (filterText) {
      const lower = filterText.toLowerCase();
      data = data.filter(r =>
        r.service_name.toLowerCase().includes(lower) ||
        (r.recurrence_group_id && r.recurrence_group_id.toLowerCase().includes(lower))
      );
    }

    return data.sort((a, b) => {
      const aVal = a[sortField];
      const bVal = b[sortField];
      const compare = aVal > bVal ? 1 : -1;
      return sortDirection === 'asc' ? compare : -compare;
    });
  }, [rows, sortField, sortDirection, filterText]);

  const onSort = (field) => {
    if (field === sortField) {
      setSortDirection((current) => (current === 'asc' ? 'desc' : 'asc'));
      return;
    }
    setSortField(field);
    setSortDirection('desc');
  };

  const SortHeader = ({ field, label }) => (
    <th
      onClick={() => onSort(field)}
      className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-50 transition-colors group"
    >
      <div className="flex items-center gap-2">
        {label}
        <span className={`text-gray-400 ${sortField === field ? 'text-blue-500' : 'group-hover:text-gray-600'}`}>
          {sortField === field ? (
            sortDirection === 'asc' ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />
          ) : (
            <ArrowUpDown className="w-3 h-3 opacity-0 group-hover:opacity-100" />
          )}
        </span>
      </div>
    </th>
  );

  if (loading) return <LoadingSpinner />;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 tracking-tight">Problem Prioritization</h2>
          <p className="mt-1 text-sm text-gray-500">
            AI-driven ranking of recurrent operational issues based on holistic risk scoring.
          </p>
        </div>

        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
            <Search className="h-4 w-4 text-gray-400" />
          </div>
          <input
            type="text"
            placeholder="Filter problems..."
            className="pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent w-full md:w-64"
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
          />
        </div>
      </div>

      <div className="bg-white border border-gray-200 rounded-xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                  Service / Problem
                </th>
                <SortHeader field="frequency" label="Recurrence" />
                <SortHeader field="total_impact" label="Financial Impact" />
                <SortHeader field="sla_breach_percentage" label="SLA Breach %" />
                <SortHeader field="avg_risk_score" label="Risk Score" />
                <th className="px-6 py-4 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                  Priority
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {sortedRows.map((row, idx) => (
                <tr key={`${row.recurrence_group_id}-${idx}`} className="hover:bg-blue-50/50 transition-colors">
                  <td className="px-6 py-4">
                    <div className="flex flex-col">
                      <span className="text-sm font-medium text-gray-900">{row.service_name}</span>
                      <span className="text-xs text-gray-500 font-mono mt-0.5">{row.recurrence_group_id || 'Uncategorized'}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900 font-semibold">{row.frequency}</div>
                    <div className="text-xs text-gray-500">incidents</div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="text-sm text-gray-900">${row.total_impact.toLocaleString()}</div>
                  </td>
                  <td className="px-6 py-4">
                    <div className={`text-sm font-medium ${row.sla_breach_percentage > 20 ? 'text-red-600' : 'text-gray-900'}`}>
                      {row.sla_breach_percentage.toFixed(1)}%
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center">
                      <span className="text-sm font-bold text-gray-900 mr-2">{row.avg_risk_score.toFixed(2)}</span>
                      {row.avg_risk_score > 30 && <AlertTriangle className="w-4 h-4 text-amber-500" />}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <PriorityBadge priority={row.priority_category} />
                  </td>
                </tr>
              ))}
              {sortedRows.length === 0 && (
                <tr>
                  <td colSpan="6" className="px-6 py-10 text-center text-gray-500">
                    No problems found matching your filter.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
