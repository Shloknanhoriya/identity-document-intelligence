# Identity Document Intelligence using Vision Language Models

> Status: Milestone 1 — architecture, dataset adapters, and environment setup.
> Full README (motivation, results, experiments) will be filled in as later
> milestones land — writing it now would describe results that don't exist yet.

## Project structure

```
identity-document-intelligence/
├── datasets/            # raw/cached dataset files (gitignored)
├── notebooks/           # Colab training notebooks
├── src/
│   ├── preprocessing/    # dataset adapters (FUNSD, CORD, later MIDV-500/2020)
│   ├── models/           # model wrappers (LayoutLMv3, later Donut)
│   ├── training/         # training loops, LoRA/full fine-tune configs
│   ├── inference/         # inference-time pipeline
│   ├── evaluation/        # metrics, experiment harnesses
│   ├── augmentation/      # Albumentations pipelines
│   ├── quality/            # OpenCV-based image quality module
│   ├── tampering/          # risk-score heuristics module
│   ├── api/                # FastAPI backend
│   └── utils/               # schema.py — canonical field/label definitions
├── experiments/           # experiment configs + result logs
├── outputs/               # exported predictions, reports
├── checkpoints/           # saved model weights (gitignored)
└── requirements.txt
```

## Why this structure

Every dataset adapter in `src/preprocessing/` targets one canonical schema
defined in `src/utils/schema.py`. Nothing in `src/training/` or
`src/models/` is dataset-specific. This is deliberate: it's what makes
"add MIDV-500 later" a one-file change instead of a rewrite, and it's the
detail worth walking an interviewer through — most tutorial clones hardcode
the training loop to one dataset's label format.

## Setup

```bash
pip install -r requirements.txt
```

Training happens on Google Colab (T4 GPU) — see
`notebooks/01_milestone1_setup_and_data.ipynb`.
