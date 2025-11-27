# TrustedFact - Quick Setup Guide

## 🚀 Super Quick Start (3 Steps)

### Step 1: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**Time**: ~5-10 minutes (depending on internet speed)

### Step 2: Install Frontend Dependencies

```bash
cd ../frontend
npm install
```

**Time**: ~2-3 minutes

### Step 3: Run Both Servers

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```
✅ Backend running at http://localhost:8000

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```
✅ Frontend running at http://localhost:3000

---

## 🎯 First Time Use

1. Open http://localhost:3000 in your browser
2. Try submitting a test claim: "The Earth orbits the Sun"
3. Watch the verification process!

---

## ⚙️ Optional: Google Fact Check API

For better results, add a Google Fact Check API key:

1. Visit https://console.cloud.google.com/
2. Enable "Fact Check Tools API"
3. Create an API key
4. Create `backend/.env` and add:
   ```env
   GOOGLE_FACT_CHECK_API_KEY=your_key_here
   ```

Without the API key, the app will use local ML models (still works great!).

---

## 📱 Usage

### Text Claim
1. Select "Text" tab
2. Enter a claim like "COVID-19 vaccines are safe"
3. Click "Verify Claim"

### URL
1. Select "URL" tab
2. Paste a news article URL
3. Click "Verify Claim"

### Image
1. Select "Image" tab
2. Upload an image containing text
3. Click "Verify Claim"

---

## 🔧 Troubleshooting

**Backend won't start?**
- Make sure you're in the `backend` directory
- Activate virtual environment if you created one

**Frontend won't start?**
- Make sure Node.js 16+ is installed
- Delete `node_modules` and run `npm install` again

**OCR not working?**
- PaddleOCR will auto-install
- If it fails, the app will try Tesseract
- Install Tesseract: https://github.com/tesseract-ocr/tesseract

---

## 📊 What to Expect

**Verification Time**: 5-30 seconds
- With API: ~5-10 seconds
- Without API: ~15-30 seconds (needs to search web + run ML model)

**Verdict Types**:
- ✅ **True**: Claim is accurate
- ❌ **False**: Claim is inaccurate
- ⚠️ **Uncertain**: Mixed or unclear evidence
- ❓ **Unverifiable**: Not enough information

---

## 🎨 Features You'll Love

- ✨ Beautiful glassmorphism UI
- 🎭 Smooth animations
- 📱 Fully responsive (mobile-friendly)
- 🔍 Evidence source cards with credibility scores
- 📊 Confidence percentage
- 🔗 Direct links to sources

---

## 💡 Pro Tips

1. **For best results**: Provide specific, factual claims
2. **For faster results**: Enable Google Fact Check API
3. **For images**: Use clear, high-contrast text
4. **For URLs**: News articles work best

---

## 🆘 Need Help?

Check the full [README.md](README.md) for detailed documentation.

---

**Happy Fact-Checking! 🎉**
