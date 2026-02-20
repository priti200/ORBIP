import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import ExecutiveDashboard from './pages/ExecutiveDashboard';
import ServiceRiskAnalysis from './pages/ServiceRiskAnalysis';
import ProblemPrioritization from './pages/ProblemPrioritization';
import PreventiveROI from './pages/PreventiveROI';

function Navigation() {
  const location = useLocation();

  const isActive = (path) => {
    return location.pathname === path;
  };

  const linkClass = (path) => {
    const base = "inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium";
    if (isActive(path)) {
      return `${base} border-blue-500 text-gray-900`;
    }
    return `${base} border-transparent text-gray-600 hover:text-gray-900 hover:border-gray-300`;
  };

  return (
    <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex">
            <div className="flex-shrink-0 flex items-center">
              <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center mr-3">
                <span className="text-white font-bold text-lg">I</span>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900 tracking-tight">ORBIP</h1>
                <p className="text-[10px] text-gray-500 font-medium uppercase tracking-widest leading-none">Intelligence Platform</p>
              </div>
            </div>
            <div className="hidden sm:ml-10 sm:flex sm:space-x-8">
              <Link to="/" className={linkClass('/')}>
                Executive Overview
              </Link>
              <Link to="/service-risk" className={linkClass('/service-risk')}>
                Service Risk
              </Link>
              <Link to="/problem-priority" className={linkClass('/problem-priority')}>
                Problem Priority
              </Link>
              <Link to="/preventive-roi" className={linkClass('/preventive-roi')}>
                Preventive ROI
              </Link>
            </div>
          </div>
          <div className="flex items-center">
            <div className="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-semibold text-xs border border-blue-200">
              AD
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navigation />

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <Routes>
            <Route path="/" element={<ExecutiveDashboard />} />
            <Route path="/service-risk" element={<ServiceRiskAnalysis />} />
            <Route path="/problem-priority" element={<ProblemPrioritization />} />
            <Route path="/preventive-roi" element={<PreventiveROI />} />
          </Routes>
        </main>

        <footer className="bg-white border-t border-gray-200 mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
            <p className="text-center text-sm text-gray-500">
              ORBIP - Operational Risk & Business Impact Intelligence Platform
            </p>
          </div>
        </footer>
      </div>
    </Router>
  );
}

export default App;

