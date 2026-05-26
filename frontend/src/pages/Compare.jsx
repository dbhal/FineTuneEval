import { useState, useEffect } from 'react';
import { getExperiments, getComparison, getTrainingLogs } from '../services/experimentService';
import LossChart from '../components/LossChart';
import MetricsRadar from '../components/MetricsRadar';

export default function Compare() {
  const [experiments, setExperiments] = useState([]);
  const [selected, setSelected] = useState([]);
  const [comparison, setComparison] = useState([]);
  const [lossData, setLossData] = useState([]);

  useEffect(() => {
    getExperiments().then(r => setExperiments(r.data));
  }, []);

  useEffect(() => {
    if (selected.length < 2) { setComparison([]); setLossData([]); return; }
    getComparison(selected).then(r => setComparison(r.data));
    Promise.all(selected.map(id => getTrainingLogs(id))).then(results => {
      setLossData(results.map((r, i) => ({
        name: experiments.find(e => e.id === selected[i])?.name || selected[i],
        data: r.data,
      })));
    });
  }, [selected]);

  const toggle = (id) => {
    setSelected(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : prev.length >= 3 ? prev : [...prev, id]
    );
  };

  const ftEvals = comparison.filter(c => c.finetuned_eval).map(c => c.finetuned_eval);
  const ftLabels = comparison.filter(c => c.finetuned_eval).map(c => c.experiment_name);

  const metrics = ['bleu_score', 'rouge_l_score', 'bert_score_f1', 'judge_helpfulness', 'judge_accuracy', 'judge_tone', 'judge_overall'];
  const metricLabels = { bleu_score: 'BLEU', rouge_l_score: 'ROUGE-L', bert_score_f1: 'BERTScore', judge_helpfulness: 'Helpfulness', judge_accuracy: 'Accuracy', judge_tone: 'Tone', judge_overall: 'Overall' };

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">Compare Experiments</h1>

      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-6">
        <h3 className="text-sm font-semibold text-gray-500 mb-3">Select 2-3 experiments to compare</h3>
        <div className="flex flex-wrap gap-2">
          {experiments.map(exp => (
            <button key={exp.id} onClick={() => toggle(exp.id)}
              className={`px-3 py-1.5 rounded-lg text-sm font-medium border transition-colors ${
                selected.includes(exp.id)
                  ? 'bg-indigo-50 border-indigo-300 text-indigo-700'
                  : 'bg-white border-gray-200 text-gray-600 hover:border-gray-400'
              }`}
            >
              {exp.name}
            </button>
          ))}
        </div>
      </div>

      {selected.length < 2 && (
        <p className="text-gray-400 text-center py-12">Select at least 2 experiments to compare.</p>
      )}

      {lossData.length >= 2 && (
        <div className="grid grid-cols-2 gap-6 mb-6">
          <LossChart datasets={lossData} title="Training Loss Comparison" />
          {ftEvals.length >= 2 && <MetricsRadar evalResults={ftEvals} labels={ftLabels} />}
        </div>
      )}

      {comparison.length >= 2 && (
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Metrics Comparison (Fine-tuned)</h3>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="text-left py-2 text-gray-500 font-medium">Metric</th>
                {comparison.map(c => (
                  <th key={c.experiment_id} className="text-center py-2 text-gray-500 font-medium">{c.experiment_name}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {metrics.map(metric => {
                const values = comparison.map(c => c.finetuned_eval?.[metric] ?? 0);
                const best = Math.max(...values);
                return (
                  <tr key={metric} className="border-b border-gray-50">
                    <td className="py-2 text-gray-700">{metricLabels[metric]}</td>
                    {comparison.map((c, idx) => {
                      const val = c.finetuned_eval?.[metric] ?? 0;
                      const isBest = val === best && values.filter(v => v === best).length === 1;
                      return (
                        <td key={c.experiment_id} className={`py-2 text-center font-medium ${isBest ? 'text-green-600 bg-green-50' : 'text-gray-700'}`}>
                          {val.toFixed(metric.includes('judge') && !metric.includes('score') ? 1 : 4)}
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
