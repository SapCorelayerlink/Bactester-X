# 🚀 IBKR Gateway Setup Guide

## 📋 Prerequisites
- Interactive Brokers account (paper trading recommended for testing)
- IBKR Gateway installed on your computer

## 🔧 Step-by-Step Setup

### Step 1: Download IBKR Gateway
1. Go to [Interactive Brokers API Download](https://www.interactivebrokers.com/en/trading/ib-api.php)
2. Download **IB Gateway** for your operating system
3. Install IB Gateway following the setup wizard

### Step 2: Launch IBKR Gateway
1. **Start IBKR Gateway**
2. **Login** with your IBKR credentials
3. **Select "Paper Trading"** mode (recommended for testing)

### Step 3: Configure API Settings
1. In IBKR Gateway, go to **Configure** → **Settings** → **API** → **Settings**
2. **Enable API Access**:
   - ✅ Check **"Enable ActiveX and Socket Clients"**
   - ✅ Set **Socket Port** to `4001` (paper trading) or `4002` (live trading)
   - ✅ Add `127.0.0.1` to **Trusted IPs**
   - ✅ Set **Master API Client ID** to `1000` (or any high number)
   - ✅ Uncheck **"Read-Only API"** (if you want to place orders)
3. **Click OK** and restart Gateway

### Step 4: Verify Connection
1. **Keep IBKR Gateway running**
2. **Run the connection test**:
   ```bash
   python ibkr/test_connection.py
   ```

## 🔍 Troubleshooting

### Connection Refused Error
- **Make sure IBKR Gateway is running**
- **Check the port number** (4001 for paper, 4002 for live)
- **Verify API settings** are enabled
- **Check firewall** isn't blocking the connection

### No Market Data
- **Ensure you have market data subscriptions** for the symbols you want to trade
- **Check if markets are open** (some data requires market hours)
- **Verify your account has proper permissions**

### Authentication Issues
- **Double-check your IBKR credentials**
- **Make sure your account is active**
- **Try logging into IBKR web portal** to verify account status

## 📊 Port Configuration

| Trading Mode | Port | Description |
|-------------|------|-------------|
| Paper Trading | 4001 | Virtual money trading (recommended for testing) |
| Live Trading | 4002 | Real money trading |

## 🔐 Security Notes

- **Never share your IBKR credentials**
- **Use paper trading for testing**
- **Keep IBKR Gateway updated**
- **Monitor your connections regularly**

## ✅ Success Indicators

When properly configured, you should see:
```
✅ Successfully connected to IBKR Gateway!
📊 Available accounts: ['DU1234567']
✅ Market data test PASSED
✅ Account info test PASSED
```

## 🆘 Need Help?

1. **Check IBKR Gateway logs** for error messages
2. **Verify your internet connection**
3. **Contact IBKR support** if account issues persist
4. **Test with a simple symbol** like SPY or AAPL first

## 🎯 Next Steps

Once connected successfully:
1. **Test market data** for different symbols
2. **Check account information**
3. **Try placing paper orders**
4. **Integrate with your trading strategies**

---

**Happy Trading! 📈**
