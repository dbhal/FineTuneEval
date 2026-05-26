import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Legend, ResponsiveContainer, Tooltip } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#ef4444', '#10b981'];

export default function MetricsRadar({ evalResults, labels }) {
  if (!evalResults || evalResults.length === 0) return null;

  const metrics = ['BLEU', 'ROUGE-L', 'BERTScore', 'Helpfulness', 'Accuracy', 'Tone'];

  const data = metrics.map(metric => {
    const point = { metric };
    evalResults.forEach((result, idx) => {
      const key = labels ? labels[idx] : result.model_type;
      switch (metric) {
        case 'BLEU': point[key] = (result.bleu_score || 0) * 10; break;
        case 'ROUGE-L': point[key] = (result.rouge_l_score || 0) * 10; break;
        case 'BERTScore': point[key] = (result.bert_score_f1 || 0) * 10; break;
        case 'Helpfulness': point[key] = (result.judge_helpfulness || 0) * 2; break;
        case 'Accuracy': point[key] = (result.judge_accuracy || 0) * 2; break;
        case 'Tone': point[key] = (result.judge_tone || 0) * 2; break;
      }
    });
    return point;
  });

  const keys = labels || evalResults.map(r => r.model_type);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">Evaluation Metrics</h3>
      <ResponsiveContainer width="100%" height={320}>
        <RadarChart data={data}>
          <PolarGrid stroke="#e5e7eb" />
          <PolarAngleAxis dataKey="metric" tick={{ fontSize: 11 }} />
          <PolarRadiusAxis domain={[0, 10]} tick={{ fontSize: 10 }} />
          <Tooltip />
          <Legend />
          {keys.map((key, idx) => (
            <Radar key={key} name={key} dataKey={key}
              stroke={COLORS[idx % COLORS.length]}
              fill={COLORS[idx % COLORS.length]}
              fillOpacity={0.15} strokeWidth={2} />
          ))}
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
