@echo off
REM EY Techathon 6.0 - RFP Multi-Agent System Setup Script
REM For Windows

echo ================================================================
echo    EY Techathon 6.0 - RFP Multi-Agent System Setup
echo ================================================================
echo.

REM Check Python installation
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.8 or higher.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo SUCCESS: Python found
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)
echo SUCCESS: Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo SUCCESS: Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1
echo SUCCESS: Pip upgraded
echo.

REM Install dependencies
echo Installing dependencies...
echo This may take a few minutes...
pip install streamlit pandas numpy scikit-learn >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo SUCCESS: Dependencies installed
echo.

REM Create .env file
echo Setting up environment variables...
if not exist .env (
    (
        echo # OpenAI API Key ^(optional^)
        echo OPENAI_API_KEY=your-api-key-here
        echo.
        echo # Database Configuration
        echo DATABASE_NAME=rfp_system.db
        echo.
        echo # Application Settings
        echo DEBUG_MODE=True
        echo LOG_LEVEL=INFO
    ) > .env
    echo SUCCESS: .env file created
) else (
    echo INFO: .env file already exists
)
echo.

REM Create directory structure
echo Creating directory structure...
if not exist data mkdir data
if not exist outputs mkdir outputs
if not exist outputs\rfp_responses mkdir outputs\rfp_responses
if not exist logs mkdir logs
echo SUCCESS: Directories created
echo.

REM Initialize database
echo Initializing database...
python database.py >nul 2>&1
if %errorlevel% equ 0 (
    echo SUCCESS: Database initialized
) else (
    echo WARNING: Database initialization incomplete ^(this is okay if files are missing^)
)
echo.

echo ================================================================
echo                   SETUP COMPLETE!
echo ================================================================
echo.
echo Next steps:
echo.
echo 1. Activate virtual environment:
echo    venv\Scripts\activate
echo.
echo 2. Configure your API key in .env file ^(if needed^)
echo.
echo 3. Run the application:
echo    streamlit run app.py
echo.
echo 4. Open browser at: http://localhost:8501
echo.
echo Happy coding!
echo.
pause