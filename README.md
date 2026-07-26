# Identity Document Intelligence using LayoutLMv3

AI-powered identity document understanding system that extracts structured information from scanned identity documents using **EasyOCR** and **LayoutLMv3**.

The system combines OCR, document layout understanding, token classification, and structured entity extraction to convert identity documents into machine-readable JSON.

---

## Features

- EasyOCR-based text extraction
- LayoutLMv3 document understanding
- Token-level Named Entity Recognition (NER)
- BIO label decoding
- Entity merging and confidence scoring
- Structured JSON generation
- FastAPI inference API
- Interactive API documentation with Swagger
- Evaluation on MIDV-2020 dataset
- React frontend (currently under development)

---

## Demo Pipeline

```
Identity Document
        │
        ▼
+----------------------+
|     EasyOCR          |
| Text + Bounding Box  |
+----------------------+
        │
        ▼
+----------------------+
| Normalize BBoxes     |
+----------------------+
        │
        ▼
+----------------------+
| LayoutLMv3           |
| Token Classification |
+----------------------+
        │
        ▼
+----------------------+
| BIO Decoding         |
+----------------------+
        │
        ▼
+----------------------+
| Entity Merging       |
+----------------------+
        │
        ▼
+----------------------+
| Structured JSON      |
+----------------------+
```

---

# Project Structure

```
identity-document-intelligence/
│
├── backend/
│   ├── __init__.py
│   └── app.py                     # FastAPI inference server
│
├── checkpoints/                   # Trained LayoutLMv3 weights (gitignored)
│
├── datasets/                      # Training & evaluation datasets (gitignored)
│
├── notebooks/
│   ├── train_layoutlmv3.ipynb
│   └── evaluate_midv2020.ipynb
│
├── outputs/                       # Prediction outputs & evaluation results
│
├── src/
│   │
│   ├── preprocessing/
│   │   ├── funsd_adapter.py
│   │   ├── midv_adapter.py
│   │   └── preprocessing.py
│   │
│   ├── inference/
│   │   ├── inference.py
│   │   ├── decoder.py
│   │   └── postprocessing.py
│   │
│   ├── evaluation/
│   │   └── evaluate_midv2020.py
│   │
│   └── utils/
│       ├── schema.py
│       └── helpers.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

# Technology Stack

### AI / Machine Learning

- Python
- PyTorch
- Hugging Face Transformers
- LayoutLMv3
- EasyOCR
- Scikit-learn

### Backend

- FastAPI
- Uvicorn

### Frontend (In Progress)

- React
- TypeScript
- Vite
- Tailwind CSS
- Framer Motion

---

# Model

Base model

```
microsoft/layoutlmv3-base
```

Fine-tuned on the **FUNSD** dataset for token classification.

Evaluation performed using **MIDV-2020** document images.

---

# Inference Pipeline

```
Input Image
      │
      ▼
EasyOCR
      │
      ▼
Extract Words + Bounding Boxes
      │
      ▼
Normalize Bounding Boxes
      │
      ▼
LayoutLMv3 Inference
      │
      ▼
BIO Label Decoding
      │
      ▼
Entity Merging
      │
      ▼
Deduplication
      │
      ▼
Structured JSON
```

---

# API

## Health Check

```
GET /health
```

Response

```json
{
    "status": "healthy",
    "device": "cpu"
}
```

---

## Predict

```
POST /api/predict
```

Request

```
multipart/form-data

file=<image>
```

Response

```json
{
    "entities": [
        {
            "type": "NAME",
            "text": "John Doe",
            "confidence": 0.97
        }
    ],
    "structured": {
        "name": "John Doe",
        "date_of_birth": "...",
        "document_number": "...",
        "expiry": "...",
        "address": "..."
    }
}
```

---

# Installation

Clone repository

```bash
git clone https://github.com/YOUR_USERNAME/identity-document-intelligence.git

cd identity-document-intelligence
```

Create virtual environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# Run Backend

```bash
python -m uvicorn backend.app:app --reload
```

Open

```
http://127.0.0.1:8000/docs
```

---

# Evaluation

The model has been evaluated on the MIDV-2020 dataset using the implemented inference pipeline.

Evaluation includes

- OCR extraction
- LayoutLMv3 inference
- Entity decoding
- Structured JSON generation

---

# Current Status

| Module | Status |
|---------|--------|
| Dataset Pipeline | ✅ |
| LayoutLMv3 Training | ✅ |
| EasyOCR Integration | ✅ |
| Inference Pipeline | ✅ |
| Entity Post-processing | ✅ |
| MIDV-2020 Evaluation | ✅ |
| FastAPI Backend | ✅ |
| React Frontend | 🚧 In Progress |
| Deployment | 🚧 Planned |

---

# Future Improvements

- Document perspective correction
- Better entity classification through domain-specific fine-tuning
- Multi-document support
- Document type classification
- Document tampering detection
- GPU deployment
- Docker deployment
- Cloud hosting

---

# License

This project is intended for educational and research purposes.