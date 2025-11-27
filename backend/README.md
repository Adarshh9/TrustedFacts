# TrustedFact Backend

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
copy .env.example .env
# Edit .env with your settings
```

3. Run the server:
```bash
python -m uvicorn app.main:app --reload
```

## API Endpoints

- `GET /health` - Health check
- `POST /verify` - Verify claim (accepts text, URL, or image)

## Configuration

See `.env.example` for all available configuration options.

### Google Fact Check API

1. Visit https://console.cloud.google.com/
2. Enable Fact Check Tools API
3. Create API key
4. Add to `.env`:
```env
GOOGLE_FACT_CHECK_API_KEY=your_key_here
```

## Testing Individual Modules

```bash
# Test OCR
python -m app.ocr

# Test Fact Check API
python -m app.fact_check

# Test Web Scraping
python -m app.serp_scraper

# Test ML Model
python -m app.model_inference

# Test Source Filtering
python -m app.source_filter
```

## Dependencies

- FastAPI: Web framework
- Transformers: ML models
- PaddleOCR: Text extraction from images
- BeautifulSoup4: Web scraping

See `requirements.txt` for full list.
