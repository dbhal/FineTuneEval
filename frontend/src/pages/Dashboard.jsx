import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getExperiments, getMetrics, deleteExperiment } from '../services/experimentService';
import StatsCard from '../components/StatsCard';
import ExperimentTable from '../components/ExperimentTable';
import toast from 'react-hot-toast';

export default function Dashboard() {
  const [experiments, setExperiments] = useState([]);
  const [metrics, setMetrics] = useState(null);

  const load = () => {
    getExperiments().then(r => setExperiments(r.data)).catch(() => {});
    getMetrics().then(r => setMetrics(r.data)).catch(() => {});
  };

  useEffect(load, []);

  const handleDelete = async (id) => {
    await deleteExperiment(id);
    toast.success('Experiment deleted');
    load();
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-800">Dashboard</h1>
        <Link to="/new" className="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700">
          + New Experiment
        </Link>
      </div>

      <div className="grid grid-cols-4 gap-4 mb-8">
        <StatsCard label="Total Experiments" value={metrics?.total_experiments} color="text-indigo-600" />
        <StatsCard label="Best BLEU" value={metrics?.best_bleu?.toFixed(4)} color="text-blue-600" />
        <StatsCard label="Best Judge Score" value={metrics?.best_judge_overall?.toFixed(1)} color="text-green-600" />
        <StatsCard label="Avg Improvement" value={metrics?.avg_improvement ? `+${metrics.avg_improvement}` : null} color="text-orange-600" />
      </div>

      <ExperimentTable experiments={experiments} onDelete={handleDelete} />
    </div>
  );
}
