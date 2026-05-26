import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Dashboard from './pages/Dashboard'
import ExperimentDetail from './pages/ExperimentDetail'
import NewExperiment from './pages/NewExperiment'
import Compare from './pages/Compare'

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <main className="max-w-7xl mx-auto px-4 py-8">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/experiment/:id" element={<ExperimentDetail />} />
          <Route path="/new" element={<NewExperiment />} />
          <Route path="/compare" element={<Compare />} />
        </Routes>
      </main>
    </div>
  )
}
