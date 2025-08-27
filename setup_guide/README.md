# 🚀 Bactester Setup Guide

**Complete setup guide for the Bactester trading backtesting system with TimescaleDB and IBKR integration**

## 📋 Table of Contents

1. [Quick Start](#-quick-start)
2. [System Overview](#-system-overview)
3. [Prerequisites](#-prerequisites)
4. [Installation](#-installation)
5. [Configuration](#-configuration)
6. [Testing](#-testing)
7. [Usage Examples](#-usage-examples)
8. [Troubleshooting](#-troubleshooting)

## ⚡ Quick Start

### 5-Minute Setup (Recommended)
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test database connection
python setup_guide/test_database.py

# 3. Test strategy
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30

# 4. Start backend server
python -m api.main
```

## 🏗️ System Overview

### **What is Bactester?**
Bactester is a comprehensive trading backtesting system that provides:

- ✅ **TimescaleDB Integration** - Cloud-hosted time-series database
- ✅ **Multiple Data Sources** - TimescaleDB + IBKR Gateway
- ✅ **Advanced Strategies** - 10+ pre-built trading strategies
- ✅ **Real-time Backtesting** - Live paper trading capabilities
- ✅ **FastAPI Backend** - REST API and WebSocket support
- ✅ **Multi-timeframe Support** - 1m, 5m, 15m, 1h, 1d aggregation

### **Architecture**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   TimescaleDB   │    │   IBKR Gateway  │    │   FastAPI       │
│   (Cloud DB)    │◄──►│   (Live Data)   │◄──►│   (Backend)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Strategies    │    │   Paper Trader  │    │   Frontend      │
│   (Backtesting) │    │   (Live Trading)│    │   (Web UI)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

### **Required Software**
- ✅ **Python 3.8+** (3.13 recommended)
- ✅ **pip** (Python package manager)
- ✅ **Git** (for version control)

### **Optional (For Live Trading)**
- 🔄 **IBKR Gateway** (for live market data and trading)
- 🔄 **IBKR Account** (paper trading recommended)

### **System Requirements**
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 1GB free space
- **Internet**: Stable broadband connection

## 🛠️ Installation

### **Step 1: Clone/Download Project**
```bash
# If using Git
git clone <repository-url>
cd Bactester

# Or download and extract ZIP file
# Navigate to project directory
```

### **Step 2: Install Python Dependencies**
```bash
# Install all required packages
pip install -r requirements.txt

# Verify installation
python -c "import pandas, numpy, ib_insync, fastapi; print('✅ All packages installed!')"
```

### **Step 3: Verify Database Connection**
```bash
# Test TimescaleDB connection
python setup_guide/test_database.py
```

## ⚙️ Configuration

### **Database Configuration (Automatic)**
The system automatically uses TimescaleDB cloud credentials:
- **Host**: `jqls0duk6w.q1pp1hc6b9.tsdb.cloud.timescale.com`
- **Port**: `34698`
- **Database**: `tsdb`
- **Username**: `tsdbadmin`

### **Environment Variables (Optional)**
Create a `.env` file for custom settings:
```env
# Database (optional - defaults are already set)
PG_HOST=jqls0duk6w.q1pp1hc6b9.tsdb.cloud.timescale.com
PG_PORT=34698
PG_DB=tsdb
PG_USER=tsdbadmin
PG_PASS=ur1lzasbpv78ponh
PG_SSLMODE=require

# Trading Settings
PAPER_MODE=True
PAPER_STARTING_CASH=100000

# Logging
LOG_LEVEL=INFO
LOG_FILE=paper_trader.log
```

### **IBKR Configuration (Optional)**
For live trading with IBKR Gateway:

1. **Download IBKR Gateway** from [Interactive Brokers](https://www.interactivebrokers.com/en/trading/ib-api.php)
2. **Configure API Settings**:
   - Enable "ActiveX and Socket Clients"
   - Set Socket Port to `4001` (paper) or `4002` (live)
   - Add `127.0.0.1` to Trusted IPs
3. **Test Connection**:
   ```bash
   python ibkr/test_connection.py
   ```

## 🧪 Testing

### **Test Database Connection**
```bash
python setup_guide/test_database.py
```

### **Test Strategy Backtesting**
```bash
# Test with 30 days of data
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30

# Test with 90 days of data
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 90
```

### **Test Backend API**
```bash
# Start the FastAPI server
python -m api.main

# In another terminal, test the API
curl http://localhost:8000/docs
```

### **Test IBKR Connection (Optional)**
```bash
# Make sure IBKR Gateway is running first
python ibkr/test_connection.py
```

## 📊 Usage Examples

### **1. Run Strategy Backtest**
```bash
# Basic backtest
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30

# Custom parameters
python strategies/intraday_orb_vwap_strategy.py \
  --symbol SPY \
  --days 90 \
  --session-start 09:30 \
  --session-end 16:00 \
  --or-end 10:00
```

### **2. Start Paper Trading**
```bash
# Start paper trading system
python paper_trader.py
```

### **3. Use Trading Dashboard**
```bash
# Start historical dashboard
python historical_trading_dashboard.py

# Start live trading dashboard
python trading_dashboard.py
```

### **4. Access API Endpoints**
```bash
# Start API server
python -m api.main

# Access endpoints
curl http://localhost:8000/data/SPY/5min
curl http://localhost:8000/strategies
curl http://localhost:8000/brokers
```

## 🔧 Available Strategies

| Strategy | File | Description |
|----------|------|-------------|
| **Intraday ORB + VWAP** | `intraday_orb_vwap_strategy.py` | Opening Range Breakout with VWAP filter |
| **Bollinger + 5EMA** | `Bollinger_5EMA.py` | Bollinger Bands with 5-period EMA |
| **RSI + VWAP** | `rsi_vwap_strategy.py` | RSI oscillator with VWAP |
| **Supertrend** | `Supertrend.py` | Supertrend indicator strategy |
| **Turtle Trading** | `Turtle.py` | Classic Turtle trading system |
| **Support/Resistance** | `Support_Resiatance.py` | Support and resistance levels |
| **Fibonacci** | `Fibonnaci.py` | Fibonacci retracement levels |
| **Pivot Points** | `Pivot.py` | Pivot point trading |
| **Swing Failure** | `SwingFailure.py` | Swing failure pattern |

## 🚨 Troubleshooting

### **Common Issues**

#### **1. Database Connection Failed**
```bash
# Error: Connection refused
# Solution: Check internet connection and try again
python setup_guide/test_database.py
```

#### **2. Missing Dependencies**
```bash
# Error: ModuleNotFoundError
# Solution: Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

#### **3. IBKR Connection Issues**
```bash
# Error: Connection refused on port 4001
# Solution: 
# 1. Start IBKR Gateway
# 2. Configure API settings
# 3. Test connection
python ibkr/test_connection.py
```

#### **4. Strategy Not Working**
```bash
# Error: No data found
# Solution: Check symbol and date range
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 7
```

### **Log Files**
- **Main logs**: `paper_trader.log`
- **API logs**: `fastapi_server.log`
- **Strategy logs**: Console output

### **Debug Mode**
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30
```

## 📁 Project Structure

```
Bactester/
├── api/                    # FastAPI backend
├── brokers/               # Broker integrations
├── core/                  # Core framework
├── data/                  # Data management
├── strategies/            # Trading strategies
├── ibkr/                  # IBKR integration
├── setup_guide/           # This setup guide
├── config.py             # Configuration
├── requirements.txt      # Dependencies
└── paper_trader.py       # Main entry point
```

## 🆘 Getting Help

### **Quick Diagnostics**
```bash
# Run all tests
python setup_guide/run_all_tests.py

# Check system status
python setup_guide/system_check.py
```

### **Support Resources**
- 📖 **Documentation**: Check `docs/` folder
- 🐛 **Issues**: Check log files for errors
- 🔧 **Configuration**: Review `config.py` and `.env`
- 📊 **Data**: Verify database connection

## 🎯 Next Steps

After successful setup:

1. **Explore Strategies**: Try different trading strategies
2. **Customize Parameters**: Adjust strategy parameters
3. **Add IBKR Integration**: Set up live trading
4. **Build Custom Strategies**: Create your own strategies
5. **Deploy to Production**: Set up monitoring and alerts

---

**Happy Trading! 📈**

*For more detailed documentation, check the `docs/` folder.*
