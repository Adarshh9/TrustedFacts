@echo off
REM TrustedFact - Automated Setup Script for Windows
REM This script installs all dependencies for both backend and frontend

echo ============================================
echo    TrustedFact - Automated Setup
echo ============================================
echo.

REM Check Python installation
echo [1/4] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)
python --version
echo.

REM Check Node.js installation
echo [2/4] Checking Node.js installation...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 16+ from nodejs.org
    pause
    exit /b 1
)
node --version
echo.

REM Install backend dependencies
echo [3/4] Installing backend dependencies...
echo This may take 5-10 minutes...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install backend dependencies
    pause
    exit /b 1
)
echo Backend dependencies installed successfully!
echo.

REM Copy environment template
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Edit backend\.env to add your Google Fact Check API key
    echo The app will work without it, but with reduced functionality.
    echo.
)

cd ..

REM Install frontend dependencies
echo [4/4] Installing frontend dependencies...
echo This may take 2-3 minutes...
cd frontend
call npm install
if errorlevel 1 (
    echo ERROR: Failed to install frontend dependencies
    pause
    exit /b 1
)
echo Frontend dependencies installed successfully!
echo.

cd ..

echo ============================================
echo    Setup Complete!
echo ============================================
echo.
echo Next steps:
echo.
echo 1. [OPTIONAL] Edit backend\.env to add Google Fact Check API key
echo.
echo 2. Start the backend server:
echo    cd backend
echo    python -m uvicorn app.main:app --reload
echo.
echo 3. In a new terminal, start the frontend:
echo    cd frontend
echo    npm run dev
echo.
echo 4. Open http://localhost:3000 in your browser
echo.
echo For detailed instructions, see README.md or QUICKSTART.md
echo.
pause
