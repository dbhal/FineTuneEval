# FineTuneEval

A platform for fine-tuning Mistral-7B on customer support data using QLoRA, with a rigorous evaluation framework (automatic NLP metrics + LLM-as-judge) and a React dashboard for visualizing training curves, evaluation results, and multi-experiment comparison.

![Dashboard](screenshots/01_dashboard.png)

## Why This Project

Fine-tuning open-source LLMs is straightforward. Knowing whether the fine-tuning actually improved anything is the hard part. This project builds the evaluation infrastructure that answers: **"Did fine-tuning make the model better, and by how much?"**

It combines three evaluation approaches:
- **Automatic metrics** (BLEU, ROUGE-L, BERTScore) for reproducible numeric comparison
- **LLM-as-judge** (GPT-4o-mini) for subjective quality assessment (helpfulness, accuracy, tone)
- **Side-by-side comparison** of base vs. fine-tuned outputs on real customer support queries

## Architecture

```
React Dashboard (Vite + Tailwind + Recharts)
       |
       | REST API
       v
FastAPI Backend (async, uvicorn)
       |
  +---------+
  | SQLite  |
  | 4 tables|
  +----+----+
       |
  +----+--------+---------------+
  |             |               |
  v             v               v
Training    Eval Metrics    LLM-as-Judge
Pipeline    Engine          (GPT-4o-mini)
  |             |               |
  v             v               v
Mistral-7B  BLEU/ROUGE-L/   Helpfulness /
+ QLoRA     BERTScore       Accuracy / Tone
(GPU)       per-sample      1-5 rubric
```

### Data Flow

```
1. EXPERIMENT CREATION
   User submits hyperparams (LoRA rank, alpha, LR, epochs)
       --> POST /api/v1/experiments
       --> Stored in experiments table with status="pending"

2. TRAINING (GPU required - runs on Colab/cloud)
   scripts/run_training.py or notebooks/finetune_colab.ipynb
       --> Loads Bitext customer support dataset from HuggingFace
       --> Formats to instruction template:
           ### Instruction: You are a customer support agent
           ### Category: {intent}
           ### Input: {customer_query}
           ### Response: {agent_response}
       --> QLoRA config: 4-bit NF4 quantization, LoRA on q/k/v/o_proj
       --> SFTTrainer logs loss/LR/grad_norm per step
       --> POST /api/v1/experiments/{id}/training-logs (bulk insert)
       --> Saves LoRA adapter weights

3. EVALUATION
   scripts/run_evaluation.py
       --> Generates outputs from both base and fine-tuned models
       --> Computes automatic metrics per sample:
           - BLEU: n-gram precision with brevity penalty
           - ROUGE-L: LCS-based F1 score
           - BERTScore: token overlap with IDF weighting
       --> Runs LLM-as-judge (GPT-4o-mini) per sample:
           - Scores helpfulness (1-5)
           - Scores accuracy (1-5)
           - Scores tone (1-5)
           - Provides written reasoning
       --> Stores per-sample results in eval_samples table
       --> Aggregates to eval_results (base vs finetuned)

4. VISUALIZATION
   React dashboard fetches all data via REST API
       --> Dashboard: stats cards + experiment table
       --> Detail view: loss curve + radar chart + sample viewer
       --> Compare: overlaid curves + metrics table (best highlighted)
```

## Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| Fine-tuning | PEFT + trl + bitsandbytes | QLoRA with SFTTrainer, industry standard |
| Base Model | Mistral-7B-v0.1 | Strong open model, excellent LoRA support |
| Dataset | Bitext customer support | Real-world intent dataset, 8 categories |
| Auto Metrics | BLEU + ROUGE-L + BERTScore | Standard NLP evaluation metrics |
| LLM Judge | GPT-4o-mini | Scores helpfulness/accuracy/tone on 1-5 rubric |
| Backend | FastAPI + uvicorn | Async-first, OpenAPI docs auto-generated |
| Database | SQLite + aiosqlite | Zero config, portable, async |
| Frontend | React 19 + Vite + Tailwind v4 | Fast dev server, utility-first CSS |
| Charts | Recharts | LineChart for loss curves, RadarChart for metrics |
| Notebook | Google Colab | Free GPU for actual training runs |

## Screenshots

### Dashboard
Stats cards showing total experiments, best BLEU, best judge score, and average improvement. Sortable experiment table with hyperparams, training duration, and status.

![Dashboard](screenshots/01_dashboard.png)

### Experiment Detail
Full experiment view with hyperparameter grid, training loss curve (Recharts LineChart), evaluation metrics radar chart (base vs fine-tuned overlay), and metrics comparison table with improvement deltas.

![Experiment Detail](screenshots/02_experiment_detail.png)

### Evaluation Samples
Side-by-side comparison of base model (red) vs fine-tuned model (green) outputs on real customer support queries. Each sample shows category, judge overall score, and expandable reasoning.

![Eval Samples](screenshots/03_eval_samples.png)

### New Experiment
Configuration form with LoRA parameters (rank, alpha, dropout sliders), training settings (learning rate, epochs, batch size, quantization), and dataset size selection.

![New Experiment](screenshots/04_new_experiment.png)

### Compare Experiments
Multi-experiment comparison with overlaid training loss curves, radar chart overlay, and metrics comparison table highlighting the best value per metric in green.

![Compare](screenshots/05_compare.png)

### API Endpoints
REST API with health check, experiment CRUD, training log management, and evaluation endpoints.

![API Health](screenshots/06_api_health.png)
![API Experiments](screenshots/07_api_experiments.png)
![API Metrics](screenshots/08_api_metrics.png)

### Tests
27 tests covering API endpoints, evaluation metrics, LLM judge, and dataset preparation.

```
tests/test_api_experiments.py   — 7 tests (CRUD, health, metrics summary)
tests/test_api_evaluation.py    — 5 tests (training logs, eval results/samples)
tests/test_eval_metrics.py      — 9 tests (BLEU, ROUGE-L, BERTScore edge cases)
tests/test_llm_judge.py         — 3 tests (parse, clamp, fallback)
tests/test_dataset_prep.py      — 3 tests (format, missing fields, categories)

27 passed in 4.08s
```

## Database Schema

```sql
experiments         -- id, name, status, base_model, lora_r, lora_alpha,
                    -- lora_dropout, learning_rate, num_epochs, batch_size,
                    -- quantization, train_duration_seconds, created_at

training_logs       -- id, experiment_id (FK), step, epoch, loss,
                    -- learning_rate, grad_norm

eval_results        -- id, experiment_id (FK), model_type (base/finetuned),
                    -- bleu_score, rouge_l_score, bert_score_f1,
                    -- judge_helpfulness, judge_accuracy, judge_tone, judge_overall

eval_samples        -- id, experiment_id (FK), input_text, reference_output,
                    -- base_model_output, finetuned_output,
                    -- judge scores + reasoning, bleu, rouge_l, bert_score_f1, category
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/v1/health` | Health check |
| POST | `/api/v1/experiments` | Create experiment with hyperparams |
| GET | `/api/v1/experiments` | List all (paginated, filterable by status) |
| GET | `/api/v1/experiments/{id}` | Full experiment detail |
| DELETE | `/api/v1/experiments/{id}` | Delete experiment + cascading data |
| POST | `/api/v1/experiments/{id}/training-logs` | Bulk insert training logs |
| GET | `/api/v1/experiments/{id}/training-logs` | Get logs (supports step_interval downsampling) |
| GET | `/api/v1/experiments/{id}/eval-results` | Aggregate eval metrics (base vs finetuned) |
| GET | `/api/v1/experiments/{id}/eval-samples` | Per-sample results (filterable by category) |
| GET | `/api/v1/compare?ids=id1,id2` | Side-by-side experiment comparison |
| GET | `/api/v1/metrics/summary` | Global dashboard statistics |

## QLoRA Training Pipeline

The training pipeline fine-tunes Mistral-7B using QLoRA (Quantized Low-Rank Adaptation):

```python
# 4-bit quantization config
BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_use_double_quant=True,
)

# LoRA targets attention projections
LoraConfig(
    r=16,                              # rank (4-64)
    lora_alpha=32,                     # scaling factor
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    task_type="CAUSAL_LM",
)
```

Training runs on Google Colab (free T4 GPU). The notebook at `notebooks/finetune_colab.ipynb` handles the full pipeline: dataset preparation, model loading with 4-bit quantization, LoRA configuration, SFTTrainer training, and adapter saving.

## LLM-as-Judge Evaluation

GPT-4o-mini evaluates each response on three dimensions using a structured rubric:

| Dimension | 1 (Poor) | 3 (Average) | 5 (Excellent) |
|-----------|----------|-------------|---------------|
| **Helpfulness** | Ignores the question | Partially addresses it | Fully resolves with actionable steps |
| **Accuracy** | Incorrect information | Mostly correct | Precise and verifiable |
| **Tone** | Rude or robotic | Neutral | Warm, empathetic, professional |

The judge returns structured JSON with scores and written reasoning, enabling both quantitative comparison and qualitative analysis.

## Evaluation Metrics Implementation

All metrics are implemented without heavy ML dependencies:

- **BLEU**: N-gram precision (1-4 grams) with brevity penalty, following the original Papineni et al. formulation
- **ROUGE-L**: Longest Common Subsequence F1 score between reference and candidate
- **BERTScore (proxy)**: Token overlap with IDF weighting — approximates the semantic similarity of full BERTScore without requiring a BERT model at inference

## Project Structure

```
FineTuneEval/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI app with lifespan, CORS, 4 routers
│   │   ├── config.py                  # Pydantic Settings
│   │   ├── models/
│   │   │   ├── database.py            # 4 SQLAlchemy async models + init_db
│   │   │   └── schemas.py             # Pydantic request/response schemas
│   │   ├── api/
│   │   │   ├── experiments.py         # Experiment CRUD + metrics summary
│   │   │   ├── training.py            # Training log bulk insert + retrieval
│   │   │   ├── evaluation.py          # Eval results + samples endpoints
│   │   │   └── comparison.py          # Multi-experiment comparison
│   │   ├── services/
│   │   │   ├── dataset_prep.py        # Bitext dataset → instruction format
│   │   │   ├── training_pipeline.py   # QLoRA + SFTTrainer (lazy imports)
│   │   │   ├── eval_metrics.py        # BLEU, ROUGE-L, BERTScore
│   │   │   └── llm_judge.py           # GPT-4o-mini judge with rubric
│   │   └── utils/logging.py           # structlog configuration
│   ├── tests/                         # 27 tests
│   ├── scripts/
│   │   ├── seed_demo.py               # Seed 3 experiments with realistic data
│   │   ├── prepare_dataset.py         # Download + format Bitext dataset
│   │   ├── run_training.py            # CLI training script (Colab-ready)
│   │   └── run_evaluation.py          # Run LLM-as-judge evaluation
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── Dashboard.jsx          # Stats cards + experiment table
│       │   ├── ExperimentDetail.jsx   # Loss chart + radar + samples
│       │   ├── NewExperiment.jsx      # Hyperparameter configuration form
│       │   └── Compare.jsx            # Multi-experiment comparison
│       ├── components/
│       │   ├── LossChart.jsx          # Recharts LineChart (single + overlay)
│       │   ├── MetricsRadar.jsx       # Recharts RadarChart (6 axes)
│       │   ├── SampleComparison.jsx   # Base vs finetuned side-by-side
│       │   ├── ExperimentTable.jsx    # Sortable experiment table
│       │   └── ...                    # Navbar, StatsCard, badges
│       └── services/
│           ├── api.js                 # Axios instance
│           └── experimentService.js   # API call functions
├── notebooks/
│   └── finetune_colab.ipynb           # Google Colab training notebook
├── screenshots/                       # 8 screenshots
└── README.md
```

## Quick Start

```bash
# Backend
cd backend
pip install -r requirements.txt
python -m scripts.seed_demo          # Seed 3 demo experiments
uvicorn app.main:app --reload        # http://localhost:8000

# Frontend
cd frontend
npm install
npm run dev                          # http://localhost:5173

# Run tests
cd backend
pytest tests/ -v                     # 27 tests
```

## Key Design Decisions

1. **Lazy imports for GPU libraries** — `training_pipeline.py` imports torch/transformers/peft/trl inside functions, not at module level. The backend starts and serves the dashboard without requiring GPU libraries installed.

2. **Custom metric implementations** — BLEU, ROUGE-L, and BERTScore are implemented from scratch rather than pulling in `nltk`, `rouge-score`, or `bert-score` packages. This keeps the dependency footprint small and makes the evaluation math transparent.

3. **Structured judge output** — The LLM judge returns JSON with individual dimension scores plus reasoning. Scores are clamped to 1-5 range. If the judge returns invalid JSON, the system falls back to neutral scores (3) rather than crashing.

4. **Demo data tells a story** — Three seeded experiments (conservative baseline, optimized, and overly aggressive) demonstrate realistic scenarios: the optimized config outperforms, while the aggressive learning rate destabilizes training. This shows the platform's diagnostic value.
