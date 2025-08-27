#!/bin/bash

echo "========================================"
echo "Bactester Quick Setup (Linux/macOS)"
echo "========================================"
echo

echo "Step 1: Installing Python dependencies..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo
echo "Step 2: Testing database connection..."
python setup_guide/test_database.py
if [ $? -ne 0 ]; then
    echo "WARNING: Database test failed, but continuing..."
fi

echo
echo "Step 3: Testing strategy execution..."
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 7
if [ $? -ne 0 ]; then
    echo "WARNING: Strategy test failed, but continuing..."
fi

echo
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo
echo "Next steps:"
echo "1. Start backend: python -m api.main"
echo "2. Test strategy: python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30"
echo "3. Start paper trading: python paper_trader.py"
echo
echo "For detailed testing, run: python setup_guide/run_all_tests.py"
echo
