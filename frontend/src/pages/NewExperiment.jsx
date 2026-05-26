import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { createExperiment } from '../services/experimentService';
import toast from 'react-hot-toast';

export default function NewExperiment() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    name: '', description: '',
    base_model: 'mistralai/Mistral-7B-v0.1',
    lora_r: 16, lora_alpha: 32, lora_dropout: 0.05,
    learning_rate: 0.0002, num_epochs: 3, batch_size: 4,
    max_seq_length: 512, warmup_steps: 10, weight_decay: 0.01,
    quantization: '4bit', dataset_size: 1000,
  });

  const update = (key, val) => setForm(f => ({ ...f, [key]: val }));

  const submit = async (e) => {
    e.preventDefault();
    if (!form.name.trim()) { toast.error('Name is required'); return; }
    const res = await createExperiment(form);
    toast.success('Experiment created');
    navigate(`/experiment/${res.data.id}`);
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-800 mb-6">New Experiment</h1>

      <form onSubmit={submit} className="space-y-6">
        <div className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-500 uppercase">Basic Info</h3>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Experiment Name</label>
            <input value={form.name} onChange={e => update('name', e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" placeholder="e.g., LoRA r=16 optimized" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
            <textarea value={form.description} onChange={e => update('description', e.target.value)}
              className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" rows={2} placeholder="Optional description" />
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-500 uppercase">LoRA Configuration</h3>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Rank (r): {form.lora_r}</label>
              <input type="range" min="4" max="64" step="4" value={form.lora_r}
                onChange={e => update('lora_r', Number(e.target.value))} className="w-full accent-indigo-600" />
              <div className="flex justify-between text-xs text-gray-400"><span>4</span><span>64</span></div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Alpha: {form.lora_alpha}</label>
              <input type="range" min="8" max="128" step="8" value={form.lora_alpha}
                onChange={e => update('lora_alpha', Number(e.target.value))} className="w-full accent-indigo-600" />
              <div className="flex justify-between text-xs text-gray-400"><span>8</span><span>128</span></div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Dropout: {form.lora_dropout}</label>
              <input type="range" min="0" max="0.3" step="0.01" value={form.lora_dropout}
                onChange={e => update('lora_dropout', Number(e.target.value))} className="w-full accent-indigo-600" />
              <div className="flex justify-between text-xs text-gray-400"><span>0.0</span><span>0.3</span></div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
          <h3 className="text-sm font-semibold text-gray-500 uppercase">Training Configuration</h3>
          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Learning Rate</label>
              <input type="number" step="0.00001" value={form.learning_rate}
                onChange={e => update('learning_rate', Number(e.target.value))}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Epochs: {form.num_epochs}</label>
              <input type="range" min="1" max="10" value={form.num_epochs}
                onChange={e => update('num_epochs', Number(e.target.value))} className="w-full accent-indigo-600" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Batch Size</label>
              <select value={form.batch_size} onChange={e => update('batch_size', Number(e.target.value))}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm">
                {[2, 4, 8, 16].map(v => <option key={v} value={v}>{v}</option>)}
              </select>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Quantization</label>
              <div className="flex gap-3">
                {['4bit', '8bit', 'none'].map(q => (
                  <label key={q} className="flex items-center gap-1.5 text-sm">
                    <input type="radio" name="quant" value={q} checked={form.quantization === q}
                      onChange={() => update('quantization', q)} className="accent-indigo-600" /> {q}
                  </label>
                ))}
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Dataset Samples</label>
              <input type="number" value={form.dataset_size}
                onChange={e => update('dataset_size', Number(e.target.value))}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm" />
            </div>
          </div>
        </div>

        <p className="text-xs text-gray-400 text-center">
          Training requires a GPU. Use the Colab notebook or run <code className="bg-gray-100 px-1 rounded">scripts/run_training.py</code>
        </p>

        <button type="submit" className="w-full bg-indigo-600 text-white py-3 rounded-lg font-medium hover:bg-indigo-700 transition-colors">
          Create Experiment
        </button>
      </form>
    </div>
  );
}
