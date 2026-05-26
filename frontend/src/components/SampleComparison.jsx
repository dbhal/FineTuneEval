import { useState } from 'react';
import JudgeScoreBadge from './JudgeScoreBadge';

export default function SampleComparison({ samples, categories }) {
  const [filter, setFilter] = useState('all');
  const [expanded, setExpanded] = useState(null);

  const filtered = filter === 'all' ? samples : samples.filter(s => s.category === filter);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold text-gray-700">Sample Comparisons</h3>
        <select value={filter} onChange={e => setFilter(e.target.value)}
          className="text-sm border border-gray-300 rounded-lg px-3 py-1">
          <option value="all">All Categories</option>
          {categories.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
      </div>

      <div className="space-y-4">
        {filtered.map((sample, idx) => (
          <div key={sample.id || idx} className="border border-gray-100 rounded-lg p-4">
            <div className="flex items-start justify-between mb-3">
              <div>
                <span className="text-xs font-medium text-indigo-600 bg-indigo-50 px-2 py-0.5 rounded">
                  {sample.category}
                </span>
                <p className="text-sm font-medium text-gray-800 mt-1">{sample.input_text}</p>
              </div>
              <div className="flex gap-2">
                <JudgeScoreBadge score={sample.judge_overall} label="Overall" />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="bg-red-50 rounded-lg p-3 border border-red-100">
                <p className="text-xs font-semibold text-red-600 mb-1">Base Model</p>
                <p className="text-sm text-gray-700">{sample.base_model_output}</p>
              </div>
              <div className="bg-green-50 rounded-lg p-3 border border-green-100">
                <p className="text-xs font-semibold text-green-600 mb-1">Fine-tuned</p>
                <p className="text-sm text-gray-700">{sample.finetuned_output}</p>
              </div>
            </div>

            {sample.judge_reasoning && (
              <button onClick={() => setExpanded(expanded === idx ? null : idx)}
                className="text-xs text-indigo-600 mt-2 hover:underline">
                {expanded === idx ? 'Hide' : 'Show'} judge reasoning
              </button>
            )}
            {expanded === idx && (
              <div className="mt-2 bg-gray-50 rounded-lg p-3">
                <div className="flex gap-2 mb-2">
                  <JudgeScoreBadge score={sample.judge_helpfulness} label="Help" />
                  <JudgeScoreBadge score={sample.judge_accuracy} label="Accuracy" />
                  <JudgeScoreBadge score={sample.judge_tone} label="Tone" />
                </div>
                <p className="text-xs text-gray-600">{sample.judge_reasoning}</p>
              </div>
            )}
          </div>
        ))}
        {filtered.length === 0 && (
          <p className="text-sm text-gray-400 text-center py-8">No samples found.</p>
        )}
      </div>
    </div>
  );
}
