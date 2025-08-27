#!/usr/bin/env python3
"""
Simple IBKR Connection Test
Connects to IBKR Gateway and tests basic functionality.
"""

import sys
import os
import asyncio
import logging
from datetime import datetime
from ib_insync import IB, Stock, Contract, Ticker

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IBKRConnectionTest:
    def __init__(self):
        self.ib = IB()
        self.connected = False
        
    async def connect_to_gateway(self):
        """Connect to IBKR Gateway"""
        try:
            logger.info("🔄 Attempting to connect to IBKR Gateway...")
            
            # Connect to IBKR Gateway (paper trading port 4001, live trading port 4002)
            await self.ib.connectAsync('127.0.0.1', 4001, clientId=1)
            
            if self.ib.isConnected():
                self.connected = True
                logger.info("✅ Successfully connected to IBKR Gateway!")
                
                # Get account info
                accounts = self.ib.managedAccounts()
                logger.info(f"📊 Available accounts: {accounts}")
                
                return True
            else:
                logger.error("❌ Failed to connect to IBKR Gateway")
                return False
                
        except Exception as e:
            logger.error(f"❌ Connection error: {e}")
            return False
    
    async def test_market_data(self, symbol="SPY"):
        """Test market data retrieval"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return False
            
        try:
            logger.info(f"📈 Testing market data for {symbol}...")
            
            # Create contract
            contract = Stock(symbol, 'SMART', 'USD')
            
            # Request market data
            ticker = await self.ib.reqMktDataAsync(contract)
            
            # Wait a moment for data
            await asyncio.sleep(2)
            
            if ticker.marketPrice():
                logger.info(f"✅ Market data received for {symbol}:")
                logger.info(f"   Price: ${ticker.marketPrice()}")
                logger.info(f"   Bid: ${ticker.bid}")
                logger.info(f"   Ask: ${ticker.ask}")
                logger.info(f"   Volume: {ticker.volume}")
                return True
            else:
                logger.warning(f"⚠️ No market data received for {symbol}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Market data error: {e}")
            return False
    
    async def test_account_info(self):
        """Test account information retrieval"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return False
            
        try:
            logger.info("💰 Testing account information...")
            
            # Get account summary
            account = self.ib.managedAccounts()[0] if self.ib.managedAccounts() else None
            
            if account:
                # Request account summary
                summary = await self.ib.reqAccountSummaryAsync(account)
                
                logger.info(f"✅ Account information received:")
                for item in summary:
                    logger.info(f"   {item.tag}: {item.value}")
                return True
            else:
                logger.warning("⚠️ No account information available")
                return False
                
        except Exception as e:
            logger.error(f"❌ Account info error: {e}")
            return False
    
    async def disconnect(self):
        """Disconnect from IBKR"""
        if self.connected:
            await self.ib.disconnectAsync()
            logger.info("🔌 Disconnected from IBKR Gateway")
            self.connected = False

async def main():
    """Main test function"""
    logger.info("🚀 Starting IBKR Connection Test")
    logger.info("=" * 50)
    
    # Create connection test instance
    test = IBKRConnectionTest()
    
    try:
        # Test connection
        if await test.connect_to_gateway():
            logger.info("✅ Connection test PASSED")
            
            # Test market data
            if await test.test_market_data("SPY"):
                logger.info("✅ Market data test PASSED")
            else:
                logger.warning("⚠️ Market data test FAILED")
            
            # Test account info
            if await test.test_account_info():
                logger.info("✅ Account info test PASSED")
            else:
                logger.warning("⚠️ Account info test FAILED")
                
        else:
            logger.error("❌ Connection test FAILED")
            logger.info("💡 Make sure IBKR Gateway is running and configured properly")
            
    except Exception as e:
        logger.error(f"❌ Test failed with error: {e}")
        
    finally:
        # Always disconnect
        await test.disconnect()
        
    logger.info("=" * 50)
    logger.info("🏁 IBKR Connection Test Complete")

if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())
