# TrustedFact - Architecture & Flow Diagram

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER BROWSER                         │
│                    (http://localhost:3000)                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTP Request (multipart/form-data)
                      │ POST /verify
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ ClaimInput   │  │VerdictDisplay│  │EvidenceSources│     │
│  │  Component   │  │  Component   │  │  Component   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
│                                                             │
│  • Tailwind CSS (Glassmorphism)                            │
│  • Axios (HTTP Client)                                      │
│  • State Management (React Hooks)                           │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ Axios POST Request
                      │ (claim/url/image)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                         │
│                 (http://localhost:8000)                     │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              main.py (Orchestrator)                  │   │
│  │  • CORS Middleware                                   │   │
│  │  • Input Validation (Pydantic)                       │   │
│  │  • Error Handling                                    │   │
│  │  • Response Formatting                               │   │
│  └────────┬─────────────────────────────────────────────┘   │
│           │                                                  │
│           ├─────► ocr.py (Image ➜ Text)                    │
│           │       ├─ PaddleOCR (Primary)                   │
│           │       └─ Tesseract (Fallback)                  │
│           │                                                  │
│           ├─────► fact_check.py (Google API)               │
│           │       └─ Fact Check Tools API                  │
│           │                                                  │
│           ├─────► serp_scraper.py (Web Search)             │
│           │       ├─ DuckDuckGo HTML Search                │
│           │       ├─ BeautifulSoup Scraping                │
│           │       └─ Evidence Extraction                   │
│           │                                                  │
│           ├─────► source_filter.py (Credibility)           │
│           │       ├─ Domain Whitelist                      │
│           │       ├─ Reliability Scoring                   │
│           │       └─ Source Ranking                        │
│           │                                                  │
│           └─────► model_inference.py (ML Verification)     │
│                   ├─ HuggingFace Transformers              │
│                   ├─ DistilBERT-MNLI Model                 │
│                   └─ Zero-Shot Classification               │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              models.py (Pydantic)                    │   │
│  │  • Request Validation                                │   │
│  │  • Response Schemas                                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  ┌─────────────────────────────────────────────────────┐   │
│  │            config.py (Settings)                      │   │
│  │  • Environment Variables                             │   │
│  │  • API Keys                                          │   │
│  │  • Credible Domains List                             │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Verification Flow

```
START
  ↓
┌─────────────────────┐
│ User Submits Claim  │
│  • Text / URL /     │
│    Image            │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Input Processing   │
│                     │
│ Text? ─────────────►│ Use as-is
│                     │
│ URL?  ──────────────►│ Scrape & extract main content
│                     │
│ Image? ─────────────►│ OCR (PaddleOCR/Tesseract)
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Extracted Claim    │
│  "COVID vaccines    │
│   are effective"    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────┐
│  Google Fact Check API Query    │
└──────────┬─────────────┬────────┘
           │             │
     Found │             │ Not Found / Error
           ▼             ▼
    ┌───────────┐  ┌─────────────────┐
    │  Return   │  │  Web Scraping   │
    │  API      │  │  • DuckDuckGo   │
    │  Result   │  │    Search       │
    └─────┬─────┘  │  • Top 3 URLs   │
          │        │  • Extract      │
          │        │    Snippets     │
          │        └────────┬────────┘
          │                 │
          │                 ▼
          │        ┌─────────────────┐
          │        │ Source Filtering│
          │        │ • Check Whitelist│
          │        │ • Score Reliability│
          │        └────────┬────────┘
          │                 │
          │                 ▼
          │        ┌─────────────────┐
          │        │  ML Inference   │
          │        │  • DistilBERT   │
          │        │  • NLI Model    │
          │        │  • Claim vs.    │
          │        │    Evidence     │
          │        └────────┬────────┘
          │                 │
          │                 ▼
          │        ┌─────────────────┐
          │        │ Combine Results │
          │        │ • Weighted Vote │
          │        │ • Consensus     │
          │        └────────┬────────┘
          │                 │
          └─────────────┬───┘
                        ▼
              ┌──────────────────┐
              │ Final Result     │
              │ • Verdict        │
              │ • Confidence     │
              │ • Sources        │
              │ • Methodology    │
              └────────┬─────────┘
                       │
                       ▼
              ┌──────────────────┐
              │  Display to User │
              │  • Verdict Badge │
              │  • Confidence %  │
              │  • Source Cards  │
              └──────────────────┘
                       ↓
                      END
```

## 🎨 UI Component Hierarchy

```
App.jsx
  ├─ Header
  │   └─ Title + Description
  │
  ├─ ClaimInput.jsx (Conditional)
  │   ├─ Tab Navigation
  │   │   ├─ Text Tab
  │   │   ├─ URL Tab
  │   │   └─ Image Tab
  │   │
  │   └─ Form
  │       ├─ Textarea (Text)
  │       ├─ Input (URL)
  │       ├─ Upload (Image)
  │       └─ Buttons
  │
  ├─ LoadingSpinner.jsx (Conditional)
  │   ├─ Animated Rings
  │   ├─ Status Message
  │   └─ Progress Bar
  │
  ├─ Error Display (Conditional)
  │   └─ Error Message + Retry
  │
  ├─ VerdictDisplay.jsx (Conditional)
  │   ├─ Verdict Badge
  │   │   ├─ Icon
  │   │   └─ Label
  │   │
  │   ├─ Confidence Score
  │   │   ├─ Percentage
  │   │   └─ Progress Bar
  │   │
  │   ├─ Claim Box
  │   │
  │   └─ Metadata
  │       ├─ Methodology
  │       ├─ Timestamp
  │       ├─ Input Type
  │       └─ Source Count
  │
  ├─ EvidenceSources.jsx (Conditional)
  │   ├─ Source Card 1
  │   │   ├─ Title (Link)
  │   │   ├─ Domain
  │   │   ├─ Reliability Bar
  │   │   ├─ Snippet
  │   │   └─ Publisher
  │   │
  │   ├─ Source Card 2
  │   │   └─ ...
  │   │
  │   ├─ Source Card 3
  │   │   └─ ...
  │   │
  │   └─ Summary Stats
  │
  └─ Footer
      └─ Disclaimer
```

## 📊 Data Flow

```
┌───────────────────────────────────────────────────────┐
│                   REQUEST PAYLOAD                     │
├───────────────────────────────────────────────────────┤
│  FormData:                                            │
│    claim:  "COVID-19 vaccines are effective"         │
│    OR                                                 │
│    url:    "https://example.com/article"             │
│    OR                                                 │
│    image:  <binary file>                             │
└────────────────────┬──────────────────────────────────┘
                     │
                     ▼
┌───────────────────────────────────────────────────────┐
│              BACKEND PROCESSING                       │
├───────────────────────────────────────────────────────┤
│  1. Extract claim from input                          │
│  2. Query APIs / Search web                           │
│  3. Run ML model inference                            │
│  4. Calculate confidence                              │
└────────────────────┬──────────────────────────────────┘
                     │
                     ▼
┌───────────────────────────────────────────────────────┐
│                  RESPONSE PAYLOAD                     │
├───────────────────────────────────────────────────────┤
│  {                                                    │
│    "claim": "COVID-19 vaccines are effective",       │
│    "verdict": "True",                                 │
│    "confidence": 0.89,                                │
│    "sources": [                                       │
│      {                                                │
│        "title": "CDC: Vaccine Effectiveness",         │
│        "url": "https://cdc.gov/...",                  │
│        "domain": "cdc.gov",                           │
│        "reliability_score": 0.95,                     │
│        "snippet": "Vaccines reduce severe illness..." │
│      }                                                │
│    ],                                                 │
│    "methodology": "Google Fact Check API",            │
│    "timestamp": "2025-11-28T01:08:15+05:30",         │
│    "input_type": "text",                             │
│    "api_used": true                                   │
│  }                                                    │
└────────────────────┬──────────────────────────────────┘
                     │
                     ▼
┌───────────────────────────────────────────────────────┐
│                 FRONTEND DISPLAY                      │
├───────────────────────────────────────────────────────┤
│  • Verdict badge (green/red/yellow/gray)              │
│  • Confidence bar (89%)                               │
│  • Source cards with links                            │
│  • Evidence snippets                                  │
│  • Methodology label                                  │
└───────────────────────────────────────────────────────┘
```

## 🔐 Security & Privacy

```
┌─────────────────────────────────────────┐
│         Security Measures               │
├─────────────────────────────────────────┤
│  ✓ Input validation (Pydantic)          │
│  ✓ File type checking (images only)     │
│  ✓ Size limits (10MB max)               │
│  ✓ CORS configuration                   │
│  ✓ API key protection (.env)            │
│  ✓ No user authentication required      │
│  ✓ No data storage (stateless)          │
│  ✓ Timeout handling                     │
│  ✓ Error sanitization                   │
└─────────────────────────────────────────┘
```

## 📦 Deployment Options

```
Development:
  Frontend: Vite Dev Server (port 3000)
  Backend:  Uvicorn (port 8000)

Production Options:
  
  1. Traditional VPS
     Frontend: Nginx + React build
     Backend:  Gunicorn + Uvicorn workers
  
  2. Docker Containers
     Frontend: nginx:alpine + build
     Backend:  python:3.9-slim + deps
  
  3. Cloud Platforms
     Frontend: Vercel, Netlify, AWS S3
     Backend:  AWS EC2, GCP, Heroku
  
  4. Serverless
     Frontend: CDN (Cloudflare, AWS CloudFront)
     Backend:  AWS Lambda (with layers for ML)
```

---

**Visual Guide Complete! 🎨**

This diagram provides a comprehensive view of:
- System architecture
- Data flow
- Component hierarchy
- Security measures
- Deployment options
