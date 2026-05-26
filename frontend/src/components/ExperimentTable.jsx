import { Link } from 'react-router-dom';
import StatusBadge from './StatusBadge';

export default function ExperimentTable({ experiments, onDelete }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-gray-100 bg-gray-50">
            <th className="text-left px-4 py-3 font-medium text-gray-500">NAME</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">STATUS</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">LoRA r</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">LR</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">EPOCHS</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">DURATION</th>
            <th className="text-left px-4 py-3 font-medium text-gray-500">DATE</th>
            <th className="px-4 py-3"></th>
          </tr>
        </thead>
        <tbody>
          {experiments.map(exp => (
            <tr key={exp.id} className="border-b border-gray-50 hover:bg-gray-50 transition-colors">
              <td className="px-4 py-3">
                <Link to={`/experiment/${exp.id}`} className="text-indigo-600 font-medium hover:underline">
                  {exp.name}
                </Link>
              </td>
              <td className="px-4 py-3"><StatusBadge status={exp.status} /></td>
              <td className="px-4 py-3 text-gray-600">{exp.lora_r}</td>
              <td className="px-4 py-3 text-gray-600">{exp.learning_rate}</td>
              <td className="px-4 py-3 text-gray-600">{exp.num_epochs}</td>
              <td className="px-4 py-3 text-gray-600">
                {exp.train_duration_seconds ? `${(exp.train_duration_seconds / 60).toFixed(0)}m` : '—'}
              </td>
              <td className="px-4 py-3 text-gray-400">
                {new Date(exp.created_at).toLocaleDateString()}
              </td>
              <td className="px-4 py-3">
                {onDelete && (
                  <button onClick={() => onDelete(exp.id)} className="text-red-400 hover:text-red-600 text-xs">
                    Delete
                  </button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
