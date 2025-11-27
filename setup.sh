#!/bin/bash
# TrustedFact - Automated Setup Script for Linux/Mac
# This script installs all dependencies for both backend and frontend

set -e  # Exit on error

echo "============================================"
echo "   TrustedFact - Automated Setup"
echo "============================================"
echo ""

# Check Python installation
echo "[1/4] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi
python3 --version
echo ""

# Check Node.js installation
echo "[2/4] Checking Node.js installation..."
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js 16+ from nodejs.org"
    exit 1
fi
node --version
echo ""

# Install backend dependencies
echo "[3/4] Installing backend dependencies..."
echo "This may take 5-10 minutes..."
cd backend

# Create virtual environment (optional but recommended)
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
echo "Backend dependencies installed successfully!"
echo ""

# Copy environment template
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "IMPORTANT: Edit backend/.env to add your Google Fact Check API key"
    echo "The app will work without it, but with reduced functionality."
    echo ""
fi

cd ..

# Install frontend dependencies
echo "[4/4] Installing frontend dependencies..."
echo "This may take 2-3 minutes..."
cd frontend
npm install
echo "Frontend dependencies installed successfully!"
echo ""

cd ..

echo "============================================"
echo "   Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo ""
echo "1. [OPTIONAL] Edit backend/.env to add Google Fact Check API key"
echo ""
echo "2. Start the backend server:"
echo "   cd backend"
echo "   source venv/bin/activate  # if using virtual environment"
echo "   python -m uvicorn app.main:app --reload"
echo ""
echo "3. In a new terminal, start the frontend:"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "For detailed instructions, see README.md or QUICKSTART.md"
echo ""
