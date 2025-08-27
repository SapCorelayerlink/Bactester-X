# ⚡ Quick Start Guide

**Get Bactester running in 5 minutes!**

## 🚀 Super Quick Setup

### **Windows Users:**
```bash
# Double-click or run:
setup_guide/quick_start.bat
```

### **Linux/macOS Users:**
```bash
# Make executable and run:
chmod +x setup_guide/quick_start.sh
./setup_guide/quick_start.sh
```

### **Manual Setup:**
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test database connection
python setup_guide/test_database.py

# 3. Test strategy
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30

# 4. Start backend
python -m api.main
```

## ✅ What Just Happened?

After running the setup, you should see:
- ✅ **Database connected** to TimescaleDB cloud
- ✅ **Strategy tested** with SPY data
- ✅ **Backend ready** to start

## 🎯 Next Steps

### **1. Start the Backend**
```bash
python -m api.main
```
Then visit: http://localhost:8000/docs

### **2. Run a Strategy**
```bash
# Test with 30 days
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30

# Test with 90 days
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 90
```

### **3. Start Paper Trading**
```bash
python paper_trader.py
```

## 🔧 Available Strategies

| Strategy | Command |
|----------|---------|
| **Intraday ORB + VWAP** | `python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30` |
| **Bollinger + 5EMA** | `python strategies/Bollinger_5EMA.py --symbol SPY --days 30` |
| **RSI + VWAP** | `python strategies/rsi_vwap_strategy.py --symbol SPY --days 30` |
| **Supertrend** | `python strategies/Supertrend.py --symbol SPY --days 30` |

## 🆘 Need Help?

### **Quick Diagnostics**
```bash
# Check system status
python setup_guide/system_check.py

# Run all tests
python setup_guide/run_all_tests.py

# Test database only
python setup_guide/test_database.py
```

### **Common Issues**

**Database Connection Failed?**
- Check internet connection
- Try again: `python setup_guide/test_database.py`

**Strategy Not Working?**
- Check symbol exists: `python setup_guide/test_database.py`
- Try shorter period: `--days 7`

**Missing Packages?**
- Reinstall: `pip install -r requirements.txt --force-reinstall`

## 📊 System Status

Your system includes:
- ✅ **TimescaleDB Cloud** - 1-minute market data
- ✅ **10+ Trading Strategies** - Ready to backtest
- ✅ **FastAPI Backend** - REST API and WebSocket
- ✅ **Paper Trading** - Live simulation
- ✅ **Multi-timeframe** - 1m, 5m, 15m, 1h, 1d

## 🎉 You're Ready!

Your Bactester system is now set up and ready for:
- 📈 **Strategy Backtesting**
- 🔄 **Paper Trading**
- 🌐 **API Development**
- 📊 **Data Analysis**

**Happy Trading! 📈**
