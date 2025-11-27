# TrustedFact - AI-Powered Fact Verification

![TrustedFact](https://img.shields.io/badge/version-1.0.0-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![React](https://img.shields.io/badge/react-18.2-blue.svg)

A full-stack web application that enables users to submit claims (text, URLs, or images with text) and receive automated fact-checking verdicts with evidence, source links, and confidence scores.

## 🌟 Features

- **Multi-Input Support**: Submit claims via text, URL, or image upload
- **OCR Text Extraction**: Extract text from images using PaddleOCR or Tesseract
- **Fact-Check API Integration**: Primary verification using Google Fact Check API
- **ML-Based Verification**: Fallback to local NLI models (DistilBERT) for claims not in API
- **Web Scraping**: Retrieve evidence from credible sources via DuckDuckGo search
- **Source Credibility Filtering**: Hardcoded whitelist of reliable news, government, and academic sources
- **Confidence Scoring**: Transparent confidence metrics based on evidence quality
- **No Authentication Required**: Minimal friction for users
- **Beautiful UI**: Modern, responsive design with glassmorphism and smooth animations

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## 🏗️ Architecture

```
┌─────────────┐
│   Frontend  │  React + Vite + Tailwind
│  (Port 3000)│
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────┐
│   Backend   │  FastAPI
│  (Port 8000)│
└──────┬──────┘
       │
       ├─────► Google Fact Check API
       │
       ├─────► Web Scraper (DuckDuckGo)
       │
       ├─────► OCR Engine (PaddleOCR/Tesseract)
       │
       └─────► ML Model (HuggingFace NLI)
```

### Verification Pipeline

1. **Input Processing**: Extract claim from text, URL, or image (OCR)
2. **Primary Verification**: Query Google Fact Check API
3. **Fallback (if API unavailable)**:
   - Search claim via DuckDuckGo
   - Scrape top-3 credible sources
   - Extract evidence snippets
   - Run local NLI model for verification
4. **Result Compilation**: Combine verdicts, calculate confidence, return sources

## 📦 Prerequisites

### Backend

- Python 3.8 or higher
- pip (Python package manager)
- (Optional) CUDA-capable GPU for faster ML inference

### Frontend

- Node.js 16 or higher
- npm or yarn

### Optional

- Google Cloud Platform account (for Fact Check API key)
- Tesseract OCR installed (if not using PaddleOCR)

## 🚀 Installation

### 1. Clone / Navigate to Project

```bash
cd trustedfact
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

**Note**: Installing PaddleOCR and PyTorch may take several minutes depending on your internet connection.

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install
```

## ⚙️ Configuration

### Backend Configuration

1. Copy the example environment file:

```bash
cd backend
copy .env.example .env
```

2. Edit `.env` and configure settings:

```env
# Google Fact Check API (optional but recommended)
# Get your API key from: https://console.cloud.google.com/
GOOGLE_FACT_CHECK_API_KEY=your_api_key_here

# Model Configuration
NLI_MODEL_NAME=typeform/distilbert-base-uncased-mnli
USE_GPU=false

# OCR Engine (paddleocr or tesseract)
OCR_ENGINE=paddleocr

# Application Settings
DEBUG=false
```

### Google Fact Check API Setup (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Fact Check Tools API**
4. Create credentials (API Key)
5. Copy the API key to your `.env` file

**Note**: The application will work without the API key by using the local ML model fallback.

### Frontend Configuration

Create `.env` in the frontend directory (optional):

```env
VITE_API_URL=http://localhost:8000
```

## 🏃 Running the Application

### Start Backend

```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`

You can view the auto-generated API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Start Frontend

In a new terminal:

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

### Access the Application

Open your browser and navigate to `http://localhost:3000`

## 📚 API Documentation

### Endpoints

#### `GET /health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "app_name": "TrustedFact",
  "version": "1.0.0",
  "timestamp": "2025-11-28T01:08:15+05:30"
}
```

#### `POST /verify`

Verify a claim from text, URL, or image.

**Request (multipart/form-data):**

- `claim` (string, optional): Text claim to verify
- `url` (string, optional): URL containing claim
- `image` (file, optional): Image file with text claim

**Example using curl:**

```bash
# Text claim
curl -X POST http://localhost:8000/verify \
  -F "claim=COVID-19 vaccines are effective"

# URL
curl -X POST http://localhost:8000/verify \
  -F "url=https://www.reuters.com/article/example"

# Image
curl -X POST http://localhost:8000/verify \
  -F "image=@claim_image.jpg"
```

**Response:**
```json
{
  "claim": "COVID-19 vaccines are effective",
  "verdict": "True",
  "confidence": 0.89,
  "sources": [
    {
      "title": "CDC: COVID-19 Vaccines Effectiveness",
      "url": "https://www.cdc.gov/coronavirus/vaccines",
      "domain": "cdc.gov",
      "reliability_score": 0.95,
      "snippet": "COVID-19 vaccines are effective at preventing severe illness...",
      "publisher": "CDC"
    }
  ],
  "methodology": "Google Fact Check API",
  "timestamp": "2025-11-28T01:08:15+05:30",
  "input_type": "text",
  "api_used": true
}
```

**Verdict Types:**
- `True`: Claim is factually accurate
- `False`: Claim is factually incorrect
- `Uncertain`: Mixed evidence or partial truth
- `Unverifiable`: Insufficient evidence to determine

## 🛠️ Technology Stack

### Backend

- **Framework**: FastAPI 0.104.1
- **ML Library**: HuggingFace Transformers 4.35.2
- **ML Model**: DistilBERT-MNLI (~250M parameters)
- **OCR**: PaddleOCR 2.7.0 (primary), Tesseract (fallback)
- **Web Scraping**: BeautifulSoup4, Requests
- **Validation**: Pydantic 2.5.0

### Frontend

- **Framework**: React 18.2
- **Build Tool**: Vite 5.0
- **Styling**: Tailwind CSS 3.3
- **HTTP Client**: Axios 1.6
- **Font**: Inter (Google Fonts)

## 📁 Project Structure

```
trustedfact/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app & endpoints
│   │   ├── config.py            # Configuration management
│   │   ├── models.py            # Pydantic models
│   │   ├── ocr.py               # OCR text extraction
│   │   ├── fact_check.py        # Google Fact Check API
│   │   ├── model_inference.py   # HuggingFace NLI model
│   │   ├── serp_scraper.py      # Web scraping
│   │   └── source_filter.py     # Credibility filtering
│   ├── requirements.txt
│   ├── .env.example
│   └── README.md
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ClaimInput.jsx       # Multi-input form
│   │   │   ├── VerdictDisplay.jsx   # Results display
│   │   │   ├── EvidenceSources.jsx  # Source cards
│   │   │   └── LoadingSpinner.jsx   # Loading state
│   │   ├── App.jsx                  # Main component
│   │   ├── main.jsx                 # Entry point
│   │   └── index.css                # Global styles
│   ├── public/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
│
└── README.md                        # This file
```

## 🐛 Troubleshooting

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'paddleocr'`

Solution:
```bash
pip install paddleocr paddlepaddle
```

**Issue**: `RuntimeError: No OCR engine available`

Solution: Install Tesseract OCR
- Windows: Download from https://github.com/tesseract-ocr/tesseract
- Linux: `sudo apt-get install tesseract-ocr`
- Mac: `brew install tesseract`

Then set environment variable:
```env
OCR_ENGINE=tesseract
```

**Issue**: `torch.cuda.OutOfMemoryError`

Solution: Disable GPU inference:
```env
USE_GPU=false
```

**Issue**: Google Fact Check API returns 403

Solution: Verify your API key is correct and the Fact Check Tools API is enabled in Google Cloud Console.

### Frontend Issues

**Issue**: `Cannot connect to backend`

Solution: Ensure backend is running on port 8000:
```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Issue**: CORS errors

Solution: The backend already has CORS configured for development. If issues persist, check the `CORSMiddleware` configuration in `backend/app/main.py`.

### Model Download Issues

**Issue**: HuggingFace model download is slow or fails

Solution:
1. Ensure you have a stable internet connection
2. The model (~270MB) will be cached after first download
3. Set a custom cache directory:
```env
MODEL_CACHE_DIR=/path/to/cache
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## ⚠️ Disclaimer

TrustedFact is provided as a tool to assist with fact-checking, but results should not be considered definitive proof of truth or falsehood. Always:

- Verify critical information from multiple authoritative sources
- Consider the context and nuance of claims
- Use human judgment in conjunction with automated tools
- Be aware that ML models can make mistakes

## 🙏 Acknowledgments

- Google Fact Check Tools API
- HuggingFace Transformers
- PaddleOCR team
- Open-source community

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Built with ❤️ for truth and transparency**
