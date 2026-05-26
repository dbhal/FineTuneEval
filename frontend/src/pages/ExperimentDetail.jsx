import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { getExperiment, getTrainingLogs, getEvalResults, getEvalSamples } from '../services/experimentService';
import StatusBadge from '../components/StatusBadge';
import LossChart from '../components/LossChart';
import MetricsRadar from '../components/MetricsRadar';
import SampleComparison from '../components/SampleComparison';

export default function ExperimentDetail() {
  const { id } = useParams();
  const [exp, setExp] = useState(null);
  const [logs, setLogs] = useState([]);
  const [evals, setEvals] = useState([]);
  const [samples, setSamples] = useState([]);

  useEffect(() => {
    getExperiment(id).then(r => setExp(r.data));
    getTrainingLogs(id).then(r => setLogs(r.data));
    getEvalResults(id).then(r => setEvals(r.data));
    getEvalSamples(id, { limit: 100 }).then(r => setSamples(r.data));
  }, [id]);

  if (!exp) return <p className="text-gray-400 text-center py-12">Loading...</p>;

  const baseEval = evals.find(e => e.model_type === 'base');
  const ftEval = evals.find(e => e.model_type === 'finetuned');

  const categories = [...new Set(samples.map(s => s.category).filter(Boolean))];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-800">{exp.name}</h1>
          {exp.description && <p className="text-sm text-gray-500 mt-1">{exp.description}</p>}
        </div>
        <StatusBadge status={exp.status} />
      </div>

      <div className="bg-white rounded-xl border border-gray-200 p-5 mb-6">
        <h3 className="text-sm font-semibold text-gray-500 uppercase mb-3">Hyperparameters</h3>
        <div className="grid grid-cols-5 gap-4 text-sm">
          {[
            ['Base Model', exp.base_model],
            ['LoRA r', exp.lora_r],
            ['LoRA Alpha', exp.lora_alpha],
            ['Dropout', exp.lora_dropout],
            ['Quantization', exp.quantization],
            ['Learning Rate', exp.learning_rate],
            ['Epochs', exp.num_epochs],
            ['Batch Size', exp.batch_size],
            ['Max Seq Length', exp.max_seq_length],
            ['Duration', exp.train_duration_seconds ? `${(exp.train_duration_seconds / 60).toFixed(1)}min` : '—'],
          ].map(([label, val]) => (
            <div key={label}>
              <p className="text-gray-400 text-xs">{label}</p>
              <p className="font-medium text-gray-800">{val}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-6 mb-6">
        <LossChart datasets={[{ name: exp.name, data: logs }]} />
        <MetricsRadar evalResults={evals} />
      </div>

      {baseEval && ftEval && (
        <div className="bg-white rounded-xl border border-gray-200 p-5 mb-6">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Metrics Comparison</h3>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-100">
                <th className="text-left py-2 text-gray-500 font-medium">Metric</th>
                <th className="text-center py-2 text-gray-500 font-medium">Base</th>
                <th className="text-center py-2 text-gray-500 font-medium">Fine-tuned</th>
                <th className="text-center py-2 text-gray-500 font-medium">Delta</th>
              </tr>
            </thead>
            <tbody>
              {[
                ['BLEU', baseEval.bleu_score, ftEval.bleu_score],
                ['ROUGE-L', baseEval.rouge_l_score, ftEval.rouge_l_score],
                ['BERTScore F1', baseEval.bert_score_f1, ftEval.bert_score_f1],
                ['Judge Helpfulness', baseEval.judge_helpfulness, ftEval.judge_helpfulness],
                ['Judge Accuracy', baseEval.judge_accuracy, ftEval.judge_accuracy],
                ['Judge Tone', baseEval.judge_tone, ftEval.judge_tone],
                ['Judge Overall', baseEval.judge_overall, ftEval.judge_overall],
              ].map(([name, base, ft]) => {
                const delta = ft - base;
                return (
                  <tr key={name} className="border-b border-gray-50">
                    <td className="py-2 text-gray-700">{name}</td>
                    <td className="py-2 text-center text-gray-500">{base.toFixed(2)}</td>
                    <td className="py-2 text-center font-medium text-gray-800">{ft.toFixed(2)}</td>
                    <td className={`py-2 text-center font-medium ${delta > 0 ? 'text-green-600' : 'text-red-500'}`}>
                      {delta > 0 ? '+' : ''}{delta.toFixed(2)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {samples.length > 0 && (
        <SampleComparison samples={samples} categories={categories} />
      )}
    </div>
  );
}
