@echo off
echo ========================================
echo Bactester Quick Setup (Windows)
echo ========================================
echo.

echo Step 1: Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Step 2: Testing database connection...
python setup_guide/test_database.py
if errorlevel 1 (
    echo WARNING: Database test failed, but continuing...
)

echo.
echo Step 3: Testing strategy execution...
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 7
if errorlevel 1 (
    echo WARNING: Strategy test failed, but continuing...
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Start backend: python -m api.main
echo 2. Test strategy: python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30
echo 3. Start paper trading: python paper_trader.py
echo.
echo For detailed testing, run: python setup_guide/run_all_tests.py
echo.
pause
