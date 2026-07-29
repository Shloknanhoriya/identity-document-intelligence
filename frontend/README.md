# Identity Document Intelligence — Frontend

Frontend for an AI system that extracts structured data from identity documents via
**Perspective Correction → EasyOCR → LayoutLMv3 → Entity Extraction → Structured JSON**.
This repo is the frontend only; it talks to an existing FastAPI backend at `POST /api/predict`.

> **Current scope:** project structure, configuration, theme, routing, and the reusable
> component library are built. Route content currently renders `RouteScaffold` placeholders
> — the Landing and Document Analyzer pages are the next step and will replace them.

## Stack

- React 18 + TypeScript + Vite
- Tailwind CSS (custom design tokens, dark-first with a light theme)
- Hand-rolled shadcn-style UI primitives (Button, Card, Badge, Tabs, Progress, Skeleton)
- Framer Motion for animation
- lucide-react for icons
- React Router for routing

## Getting started

```bash
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL / VITE_USE_MOCK_API as needed
npm run dev
```

The dev server proxies `/api/*` to `http://localhost:8000` (see `vite.config.ts`), so it
expects the FastAPI backend running locally by default. Set `VITE_USE_MOCK_API=true` in
`.env` to run the UI standalone against a realistic fabricated response instead.

```bash
npm run build     # type-checks and builds to dist/
npm run preview   # preview the production build
npm run lint       # eslint
```

## Project structure

```
├── index.html
├── vite.config.ts          # dev server, /api proxy, "@" path alias
├── tailwind.config.ts      # design tokens: color, type, radius, motion
├── tsconfig.json / tsconfig.node.json
├── .env.example
└── src/
    ├── main.tsx             # ReactDOM root + BrowserRouter
    ├── App.tsx               # app shell: Navbar, routed outlet, Footer, AboutDialog
    ├── index.css             # CSS variables (dark + light themes), base styles
    ├── vite-env.d.ts         # import.meta.env typing
    │
    ├── components/
    │   ├── ui/                    # reusable primitives (shadcn-style)
    │   │   ├── button.tsx
    │   │   ├── card.tsx
    │   │   ├── badge.tsx
    │   │   ├── tabs.tsx
    │   │   ├── progress.tsx
    │   │   └── skeleton.tsx
    │   │
    │   ├── Navbar.tsx             # project name, GitHub, About, theme toggle
    │   ├── Hero.tsx                # landing hero (title, subtitle, Try Demo CTA)
    │   ├── ParticleField.tsx       # ambient floating-particle background
    │   ├── ThemeToggle.tsx         # dark/light switch
    │   ├── UploadArea.tsx          # drag & drop + browse + process trigger
    │   ├── ImagePreview.tsx        # image display with replace control
    │   ├── ScanOverlay.tsx         # viewfinder corners + laser scan-line motif
    │   ├── ProcessingTimeline.tsx  # animated pipeline step tracker
    │   ├── LoadingOverlay.tsx      # shimmer skeleton state while processing
    │   ├── ResultCards.tsx         # structured field cards (icon, confidence, copy)
    │   ├── JsonNode.tsx            # recursive collapsible JSON tree node
    │   ├── JsonViewer.tsx          # syntax-highlighted JSON panel (copy/download)
    │   ├── StatsCard.tsx           # processing time, OCR words, entities, confidence
    │   ├── CopyButton.tsx          # shared copy-to-clipboard control
    │   ├── AboutDialog.tsx         # modal describing the pipeline
    │   ├── RouteScaffold.tsx       # themed placeholder for not-yet-built routes
    │   └── Footer.tsx              # tech stack credits
    │
    ├── hooks/
    │   ├── useTheme.ts             # persisted dark/light theme
    │   ├── useFileUpload.ts        # drag/drop, validation, preview URL lifecycle
    │   └── useProcessDocument.ts   # drives the API call + step timeline
    │
    ├── services/
    │   └── api.ts                  # POST /api/predict client + mock mode
    │
    ├── lib/
    │   └── utils.ts                 # cn(), formatting helpers, confidence tone
    │
    └── types/
        └── index.ts                 # PredictResponse, DocumentResult, etc.
```

## Theme

Dark-first, futuristic-AI aesthetic (Vercel / Linear / Anthropic-adjacent), driven entirely
by CSS variables in `src/index.css` and consumed through `tailwind.config.ts`:

| Token | Role |
|---|---|
| `--background` / `--surface` / `--surface-raised` | layered near-black backgrounds |
| `--accent` (electric indigo) | primary actions, focus, active states |
| `--signal` (emerald) | success, confidence, the scan-line motif |
| `--danger` | errors |
| `--border`, `--muted`, `--card` | structure and secondary text |

Fonts: **Space Grotesk** (display), **Inter** (body), **JetBrains Mono** (data/JSON), loaded
via Google Fonts in `index.html`.

The signature visual motif is the **scan overlay** (`ScanOverlay.tsx`) — viewfinder corner
brackets with an animated laser line — used on the document image while it's being analyzed,
tying the UI directly to the "document scanner" subject matter.

## Backend contract

```
POST /api/predict
Content-Type: multipart/form-data
field: image

→ 200 OK
{
  "entities": [{ "label": "name", "text": "...", "confidence": 0.97 }, ...],
  "structured": {
    "name": "...",
    "date_of_birth": "...",
    "document_number": "...",
    "expiry": "...",
    "address": "..."
  },
  "processing_time": 2.31,
  "corrected_image": "<base64>"
}
```

See `src/types/index.ts` for the full typed contract and `src/services/api.ts` for the client.
