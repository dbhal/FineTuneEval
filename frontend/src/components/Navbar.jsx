import { Link, useLocation } from 'react-router-dom';

const links = [
  { to: '/', label: 'Dashboard' },
  { to: '/new', label: 'New Experiment' },
  { to: '/compare', label: 'Compare' },
];

export default function Navbar() {
  const { pathname } = useLocation();
  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <Link to="/" className="text-xl font-bold text-gray-800 flex items-center gap-2">
        <span className="text-2xl">🧪</span> FineTuneEval
      </Link>
      <div className="flex gap-1">
        {links.map(l => (
          <Link
            key={l.to}
            to={l.to}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-colors ${
              pathname === l.to
                ? 'bg-indigo-50 text-indigo-700 border border-indigo-200'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            {l.label}
          </Link>
        ))}
      </div>
    </nav>
  );
}
