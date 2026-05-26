import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const COLORS = ['#6366f1', '#f59e0b', '#ef4444', '#10b981'];

export default function LossChart({ datasets, title = 'Training Loss' }) {
  if (!datasets || datasets.length === 0) return null;

  if (datasets.length === 1) {
    const data = datasets[0].data;
    return (
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <h3 className="text-sm font-semibold text-gray-700 mb-4">{title}</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
            <XAxis dataKey="step" tick={{ fontSize: 11 }} label={{ value: 'Step', position: 'bottom', fontSize: 12 }} />
            <YAxis tick={{ fontSize: 11 }} label={{ value: 'Loss', angle: -90, position: 'insideLeft', fontSize: 12 }} />
            <Tooltip contentStyle={{ fontSize: 12 }} />
            <Line type="monotone" dataKey="loss" stroke="#6366f1" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    );
  }

  const merged = {};
  datasets.forEach((ds, idx) => {
    ds.data.forEach(point => {
      if (!merged[point.step]) merged[point.step] = { step: point.step };
      merged[point.step][`loss_${idx}`] = point.loss;
    });
  });
  const data = Object.values(merged).sort((a, b) => a.step - b.step);

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-5">
      <h3 className="text-sm font-semibold text-gray-700 mb-4">{title}</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis dataKey="step" tick={{ fontSize: 11 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip contentStyle={{ fontSize: 12 }} />
          <Legend />
          {datasets.map((ds, idx) => (
            <Line key={idx} type="monotone" dataKey={`loss_${idx}`} name={ds.name}
              stroke={COLORS[idx % COLORS.length]} dot={false} strokeWidth={2} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
