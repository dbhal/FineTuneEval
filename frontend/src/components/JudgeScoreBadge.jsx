export default function JudgeScoreBadge({ score, label }) {
  let color = 'bg-gray-100 text-gray-700';
  if (score >= 4) color = 'bg-green-100 text-green-700';
  else if (score >= 3) color = 'bg-yellow-100 text-yellow-700';
  else if (score >= 2) color = 'bg-orange-100 text-orange-700';
  else color = 'bg-red-100 text-red-700';

  return (
    <div className={`${color} px-3 py-1 rounded-lg text-center`}>
      <p className="text-xs font-medium opacity-70">{label}</p>
      <p className="text-lg font-bold">{typeof score === 'number' ? score.toFixed(1) : score}</p>
    </div>
  );
}
