# TrustedFact - Testing & Validation Guide

## 🧪 Testing Strategy

This guide provides comprehensive testing instructions for the TrustedFact application.

---

## 1️⃣ Pre-Deployment Testing

### Backend Testing

#### Test 1: Verify Dependencies Installation

```bash
cd backend
pip list | findstr "fastapi transformers paddleocr"
```

**Expected Output:**
```
fastapi                    0.104.1
transformers               4.35.2
paddleocr                  2.7.0.3
```

#### Test 2: Check OCR Engine

```bash
python -m app.ocr
```

**Expected Output:**
```
✓ OCR engine available: paddleocr
```
or
```
✓ OCR engine available: tesseract
```

#### Test 3: Test Source Filtering

```bash
python -m app.source_filter
```

**Expected Output:**
```
Testing source filtering:

https://www.reuters.com/article/test
  Credible: True, Score: 0.90

https://www.bbc.com/news/test
  Credible: True, Score: 0.88

https://example.com/test
  Credible: False, Score: 0.40
...
```

#### Test 4: Start Backend Server

```bash
python -m uvicorn app.main:app --reload
```

**Expected Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

#### Test 5: Health Check Endpoint

In browser or curl:
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "app_name": "TrustedFact",
  "version": "1.0.0",
  "timestamp": "2025-11-28T..."
}
```

#### Test 6: API Documentation

Visit in browser:
- http://localhost:8000/docs (Swagger UI)
- http://localhost:8000/redoc (ReDoc)

**Expected**: Interactive API documentation loads successfully

---

### Frontend Testing

#### Test 1: Verify Dependencies Installation

```bash
cd frontend
npm list react vite tailwindcss axios
```

**Expected**: Lists installed versions

#### Test 2: Build Check (Optional)

```bash
npm run build
```

**Expected Output:**
```
vite v5.0.8 building for production...
✓ 1234 modules transformed.
dist/index.html                  1.10 kB
dist/assets/index-abc123.css     4.56 kB
dist/assets/index-def456.js    156.78 kB
✓ built in 3.45s
```

#### Test 3: Start Development Server

```bash
npm run dev
```

**Expected Output:**
```
  VITE v5.0.8  ready in 234 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h to show help
```

#### Test 4: Frontend Loads

Visit http://localhost:3000

**Expected**:
- Page loads without errors
- "TrustedFact" title visible
- Gradient background visible
- Input form displays
- Three tabs (Text/URL/Image) visible

---

## 2️⃣ Functional Testing

### Test Case 1: Text Claim Verification

**Steps:**
1. Navigate to http://localhost:3000
2. Select "Text" tab (should be default)
3. Enter claim: `The Earth orbits the Sun`
4. Click "Verify Claim"

**Expected Results:**
- Loading spinner appears
- Status messages rotate
- After 5-30 seconds, results display
- Verdict: **True** (green badge)
- Confidence: 80%+ 
- Sources listed (if API configured)
- Methodology shown

**Screenshot Checkpoint**: Verdict should be clearly visible with green badge

---

### Test Case 2: URL Processing

**Steps:**
1. Click "URL" tab
2. Enter URL: `https://www.reuters.com`
3. Click "Verify Claim"

**Expected Results:**
- Loading spinner appears
- Content extracted from URL
- Claim identified from page content
- Verification completes
- Sources displayed

**Note**: May vary based on URL content

---

### Test Case 3: Image OCR

**Preparation:**
- Create a simple image with text (use Paint, Canva, or screenshot)
- Add text: "Coffee reduces risk of heart disease"
- Save as JPG or PNG

**Steps:**
1. Click "Image" tab
2. Upload the image (drag-and-drop or browse)
3. Verify preview appears
4. Click "Verify Claim"

**Expected Results:**
- Image preview shows
- OCR extracts text correctly
- Text appears in verification
- Results display with verdict

**Common Issues**:
- If OCR fails: Text may be too small/blurry
- Solution: Use clear, high-contrast text

---

### Test Case 4: False Claim Detection

**Steps:**
1. Select "Text" tab
2. Enter claim: `The Earth is flat`
3. Click "Verify Claim"

**Expected Results:**
- Verdict: **False** (red badge)
- Confidence: Moderate to high
- Sources debunking the claim
- Evidence snippets contradicting claim

---

### Test Case 5: Uncertain Claim

**Steps:**
1. Select "Text" tab
2. Enter claim: `Coffee affects sleep quality`
3. Click "Verify Claim"

**Expected Results:**
- Verdict: **Uncertain** or **True** (yellow/green badge)
- Lower confidence score
- Mixed evidence sources
- Methodology: Web scraping + ML model

---

### Test Case 6: Unverifiable Claim

**Steps:**
1. Select "Text" tab
2. Enter claim: `I had a dream about flying`
3. Click "Verify Claim"

**Expected Results:**
- Verdict: **Unverifiable** (gray badge)
- Low confidence
- Few or no sources
- Explanation about lack of evidence

---

## 3️⃣ Error Handling Testing

### Test Case 7: Empty Input

**Steps:**
1. Select "Text" tab
2. Leave field empty
3. Click "Verify Claim"

**Expected**:
- Alert: "Please enter a claim"
- No API call made
- User remains on input screen

---

### Test Case 8: Invalid URL

**Steps:**
1. Select "URL" tab
2. Enter: `not-a-valid-url`
3. Click "Verify Claim"

**Expected**:
- Error message displays
- "Failed to extract claim from URL"
- User can retry

---

### Test Case 9: Invalid Image File

**Steps:**
1. Select "Image" tab
2. Try to upload a PDF or TXT file

**Expected**:
- Alert: "Please upload an image file"
- File not accepted
- No preview shown

---

### Test Case 10: Backend Offline

**Steps:**
1. Stop backend server (Ctrl+C)
2. Try to verify a claim from frontend

**Expected**:
- Loading spinner appears
- After timeout, error message:
  - "Could not connect to the server"
  - "Please ensure the backend is running"
- "Try Again" button appears

---

## 4️⃣ Performance Testing

### Test Case 11: Response Time

**Test different claim types and measure time:**

| Input Type | Expected Time | Actual Time |
|------------|---------------|-------------|
| Text (API available) | 5-10 sec | _____ |
| Text (no API) | 15-30 sec | _____ |
| URL | 10-20 sec | _____ |
| Image | 15-35 sec | _____ |

**Acceptable**: Within expected range ±5 seconds

---

### Test Case 12: Concurrent Requests

**Steps:**
1. Open 3 browser tabs with the app
2. Submit different claims simultaneously
3. Observe behavior

**Expected**:
- All requests process independently
- No errors
- Results display correctly in each tab

---

## 5️⃣ UI/UX Testing

### Test Case 13: Responsive Design

**Test on different screen sizes:**

**Desktop (1920x1080):**
- ✅ Full-width layout
- ✅ Three-column source grid
- ✅ All elements visible

**Tablet (768x1024):**
- ✅ Two-column source grid
- ✅ Readable text
- ✅ Touch-friendly buttons

**Mobile (375x667):**
- ✅ Single column layout
- ✅ Stack source cards
- ✅ No horizontal scrolling

---

### Test Case 14: Animations

**Verify smooth animations:**
- ✅ Fade-in on page load
- ✅ Scale-in on input form
- ✅ Slide-up on results
- ✅ Spinner rotation
- ✅ Progress bar fill
- ✅ Hover effects on cards

---

### Test Case 15: Accessibility

**Keyboard Navigation:**
- ✅ Tab through form fields
- ✅ Enter submits form
- ✅ Escape clears (if implemented)

**Screen Reader (Optional):**
- ✅ Alt text on icons
- ✅ Semantic HTML
- ✅ ARIA labels

---

## 6️⃣ API Testing (Manual)

### Test with Postman/curl

#### Test 1: Text Claim

```bash
curl -X POST http://localhost:8000/verify \
  -F "claim=COVID-19 vaccines are safe and effective" \
  -H "Accept: application/json"
```

**Expected**: JSON response with verdict and sources

#### Test 2: URL Claim

```bash
curl -X POST http://localhost:8000/verify \
  -F "url=https://www.reuters.com/world" \
  -H "Accept: application/json"
```

**Expected**: JSON response with extracted claim

#### Test 3: Image Upload

```bash
curl -X POST http://localhost:8000/verify \
  -F "image=@test_image.jpg" \
  -H "Accept: application/json"
```

**Expected**: JSON response with OCR-extracted claim

---

## 7️⃣ Integration Testing

### Google Fact Check API Integration

**With API Key Configured:**

**Test:**
```bash
# Add to backend/.env:
GOOGLE_FACT_CHECK_API_KEY=your_actual_key

# Restart backend
# Submit claim: "Joe Biden is the US President"
```

**Expected**:
- `"api_used": true`
- `"methodology": "Google Fact Check API"`
- Faster response time (5-10 sec)

**Without API Key:**

**Expected**:
- `"api_used": false`
- `"methodology": "Web Scraping + Local ML Model"`
- Slower response time (15-30 sec)

---

## 8️⃣ Security Testing

### Test Case 16: SQL Injection Attempt

**Steps:**
Enter claim: `'; DROP TABLE users; --`

**Expected**:
- No errors
- Treated as normal text
- Safe verification proceeds

---

### Test Case 17: XSS Attempt

**Steps:**
Enter claim: `<script>alert('XSS')</script>`

**Expected**:
- No script execution
- Treated as plain text
- Safely rendered in UI

---

### Test Case 18: Large File Upload

**Steps:**
Try to upload a 50MB image

**Expected**:
- File rejected (size limit)
- Error message
- No server crash

---

## 9️⃣ Stress Testing (Optional)

### Test Case 19: Long Claim Text

**Steps:**
Submit a claim with 5000+ characters (max allowed)

**Expected**:
- Accepted (within limit)
- Processes normally
- Results display

---

### Test Case 20: Special Characters

**Steps:**
Submit claim with emojis and special chars:
`COVID-19 vaccines 💉 are safe ✅ and effective 🎯`

**Expected**:
- Processes normally
- Emojis handled gracefully
- Results display

---

## 🐛 Known Issues & Limitations

### Current Limitations

1. **Web Scraping**
   - Some sites block scrapers
   - May fail for sites with heavy JavaScript
   - Rate limiting may slow results

2. **OCR Accuracy**
   - Handwritten text may fail
   - Low-quality images produce errors
   - Non-English text not supported

3. **ML Model**
   - First inference is slow (model loading)
   - May misinterpret complex claims
   - Confidence scores are estimates

4. **API Dependency**
   - Google API has rate limits
   - Requires internet connection
   - Free tier limitations

---

## ✅ Test Completion Checklist

### Before Production Deployment

- [ ] All backend tests pass
- [ ] All frontend tests pass
- [ ] Functional tests complete
- [ ] Error handling verified
- [ ] Performance acceptable
- [ ] UI/UX tested on multiple devices
- [ ] API integration working
- [ ] Security tests pass
- [ ] Documentation reviewed
- [ ] Environment variables configured

### Post-Deployment

- [ ] Health check endpoint returns 200
- [ ] Frontend loads without errors
- [ ] Sample claims verify successfully
- [ ] Error messages display correctly
- [ ] Logs show no critical errors

---

## 📊 Test Report Template

```markdown
# TrustedFact Test Report

**Date**: YYYY-MM-DD
**Tester**: Your Name
**Environment**: Development/Production

## Summary
- Total Tests: XX
- Passed: XX
- Failed: XX
- Skipped: XX

## Test Results

### Backend Tests
- [ ] Dependencies Installed
- [ ] OCR Working
- [ ] Server Starts
- [ ] Health Check Passes
- [ ] API Docs Load

### Frontend Tests
- [ ] Dependencies Installed
- [ ] Dev Server Starts
- [ ] Page Loads
- [ ] Components Render

### Functional Tests
- [ ] Text Claim
- [ ] URL Processing
- [ ] Image OCR
- [ ] Verdict Display
- [ ] Source Cards

### Error Handling
- [ ] Empty Input
- [ ] Invalid URL
- [ ] Invalid File
- [ ] Backend Offline

## Issues Found
1. Issue description
   - Severity: High/Medium/Low
   - Status: Open/Fixed

## Recommendations
- List any improvements or fixes needed

## Sign-off
Tested by: _______________
Date: _______________
```

---

**Testing Complete! 🎉**

Follow this guide to ensure TrustedFact is production-ready.
