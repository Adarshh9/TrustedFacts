# TrustedFact

TrustedFact is a lightweight fact-verification assistant that accepts free-form claims, URLs, or images. The FastAPI backend orchestrates OCR, fact-check lookups, SERP evidence gathering, and a compact HuggingFace NLI model (≤1B params). The React + Tailwind frontend guides users through submitting content and reviewing verdicts, evidence links, and confidence scores.

## Features
- **Multi-modal intake** – Text, URLs (auto-scraped summary), and images (PaddleOCR) are unified into a normalized claim.
- **Layered verification** – First attempts Google Fact Check Claim Search (free tier). If no verdict, falls back to a local `cross-encoder/nli-deberta-v3-small` entailment model.
- **Evidence gathering** – Scrapes DuckDuckGo SERPs, filters by a curated whitelist (Reuters, WHO, PIB, etc.), and extracts high-signal snippets.
- **Transparent output** – Verdict (True/False/Uncertain), aggregated confidence, evidence cards with reliability scores, entailment metrics, timestamps, and request IDs.
- **Privacy-aware** – No persistence layer; only minimal structured logs with request IDs.

## Project structure
```
trustedfact/
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── fact_check.py
│   │   ├── main.py
│   │   ├── model_inference.py
│   │   ├── ocr.py
│   │   ├── serp_scraper.py
│   │   └── source_filter.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   ├── pages/
│   │   ├── utils/
│   │   └── index.css
│   └── .env.example
├── tests/
│   ├── backend/
│   │   ├── test_main.py
│   │   └── test_source_filter.py
│   └── frontend/
│       ├── ClaimForm.test.jsx
│       ├── ResultPanel.test.jsx
│       └── setupTests.js
└── README.md
```

## Requirements
- Python 3.10+
- Node.js 18+
- For OCR: PaddleOCR requires PaddlePaddle; pip installs both CPU wheels. No external binaries.

## Backend setup
```bash
cd trustedfact/backend
python -m venv .venv
. .venv/Scripts/activate  # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# edit FACT_CHECK_API_KEY or leave blank to skip external API
python -m nltk.downloader punkt  # needed by newspaper3k
uvicorn app.main:app --reload --port 8000
```

### Environment variables (`backend/.env`)
| Name | Description |
| -- | -- |
| `FACT_CHECK_API_KEY` | Google FactCheckTools API key (optional but recommended). |
| `FACT_CHECK_LANGUAGE` | ISO language code, default `en`. |
| `FACT_CHECK_PUBLISHER_FILTER` | Optional domain to restrict reviews (passes `reviewPublisherSiteFilter`). |
| `HUGGINGFACE_MODEL_NAME` | Small entailment model. Defaults to `cross-encoder/nli-deberta-v3-small`. |
| `ALLOWED_ORIGINS` | Override default CORS list by editing `config.py` if needed. |

### API contract
- **Endpoint**: `POST /api/claims/analyze`
- **Content-Type**: `multipart/form-data`
- **Fields**:
  - `claim_text` (optional string)
  - `claim_url` (optional URL string)
  - `image` (optional image file)
- **Response example**:
```json
{
  "requestId": "f2cf...",
  "claim": "WHO declared ...",
  "verdict": "True",
  "confidence": 0.91,
  "notes": "Google Fact Check verdict",
  "timestamp": "2025-11-28T09:02:00.123456+00:00",
  "evidence": [
    {
      "title": "WHO statement",
      "source": "who.int",
      "url": "https://who.int/...",
      "snippet": "WHO director-general ...",
      "reliability": 0.94,
      "fromFactCheck": true
    }
  ]
}
```

## Frontend setup
```bash
cd trustedfact/frontend
npm install
cp .env.example .env  # optional: customize VITE_API_BASE_URL
npm run dev
```
The dev server runs on `http://localhost:5173` and proxies requests directly to the backend URL configured in `VITE_API_BASE_URL`.

## Automated testing

- **Backend (pytest)**
  ```bash
  cd trustedfact
  python -m venv .venv && . .venv/Scripts/activate  # if not already active
  pip install -r backend/requirements.txt
  pytest tests/backend
  ```
  The suite stubs external services (FactCheck API, SERP scraping, OCR, HuggingFace models) so it runs quickly and deterministically. Add `-vv --maxfail=1` for verbose output or `--cov=app` to inspect coverage.

- **Frontend (Vitest + Testing Library)**
  ```bash
  cd trustedfact/frontend
  npm install
  npm run test          # watch mode
  npm run test:run      # single run with coverage summary
  ```
  Vitest is configured to locate shared tests under `../tests/frontend` and uses jsdom plus `@testing-library/jest-dom` assertions.

## Manual end-to-end scenario
1. Start the backend (`uvicorn app.main:app --reload --port 8000`) and ensure `.env` carries your FactCheck API key (optional) plus HuggingFace model name.
2. Launch the frontend dev server (`npm run dev`) and visit `http://localhost:5173`.
3. Submit a short textual claim (e.g., "WHO says heat waves will intensify") and confirm:
   - Loader displays while the request is running.
   - Verdict card fills with model or fact-check results.
   - Evidence cards show reliability, entailment/contradiction chips, and outbound links.
4. Repeat with an image or URL. Observe OCR extraction (claim field auto-populates) and SERP evidence from whitelisted domains.
5. Inspect browser dev tools for the network call to `/api/claims/analyze` to validate payload and response latency.

## Verification pipeline
1. **Input normalization** – Merge user text, extracted text from a provided URL, and OCR output (PaddleOCR with angle classification). Reject empty submissions.
2. **Fact-check lookup** – Call Google Fact Check API when `FACT_CHECK_API_KEY` is configured. Map textual ratings to discrete verdicts and confidence weights.
3. **Evidence scraping** – Use DuckDuckGo HTML SERPs; filter results via `source_filter.CREDIBLE_SOURCES`. Fetch article previews (requests + BeautifulSoup) and extract relevant sentences.
4. **Model inference** – Score claim vs. snippet pairs using `cross-encoder/nli-deberta-v3-small` ( ~184M params). Aggregate entailment minus contradiction to produce fallback verdicts.
5. **Response packaging** – Combine fact-check evidence (if any), SERP cards, reliability scores, entailment metrics, UTC timestamp, and request IDs for the UI.

## Security and privacy considerations
- No user data persistence; evidence and OCR text live only in memory per request.
- Minimal logs (request IDs + verdict path) help troubleshooting without storing content.
- Input validation ensures at least one modality is provided before invoking downstream services.
- Source whitelist prevents low-quality sites from influencing conclusions.

## Extensibility ideas
1. Add light-rate limiting (e.g., FastAPI dependencies) to protect public deployments.
2. Expand the whitelist or integrate transparent scoring using Media Bias/Fact Check datasets.
3. Include optional browser extension for one-click claim submission.

## Testing the pipeline
With both servers running:
1. Navigate to `http://localhost:5173`.
2. Provide a short claim or paste a URL.
3. Watch the verdict, evidence cards, and entailment metrics update live.

Enjoy building with TrustedFact!
