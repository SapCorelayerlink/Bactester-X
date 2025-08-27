#!/usr/bin/env python3
"""
IBKR Broker Integration
Provides IBKR connectivity for live trading and data access.
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from ib_insync import IB, Stock, Contract, Order, Trade, Ticker
import pandas as pd

logger = logging.getLogger(__name__)

class IBKRBroker:
    """Interactive Brokers broker implementation"""
    
    def __init__(self, host='127.0.0.1', port=4001, client_id=1):
        self.host = host
        self.port = port
        self.client_id = client_id
        self.ib = IB()
        self.connected = False
        self.orders = {}
        self.positions = {}
        
    async def connect(self):
        """Connect to IBKR Gateway"""
        try:
            logger.info(f"🔄 Connecting to IBKR Gateway at {self.host}:{self.port}")
            await self.ib.connectAsync(self.host, self.port, clientId=self.client_id)
            
            if self.ib.isConnected():
                self.connected = True
                logger.info("✅ Successfully connected to IBKR Gateway")
                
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
    
    async def disconnect(self):
        """Disconnect from IBKR"""
        if self.connected:
            await self.ib.disconnectAsync()
            self.connected = False
            logger.info("🔌 Disconnected from IBKR Gateway")
    
    async def get_account_info(self) -> Dict[str, Any]:
        """Get account information"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return {}
            
        try:
            account = self.ib.managedAccounts()[0] if self.ib.managedAccounts() else None
            if not account:
                return {}
            
            summary = await self.ib.reqAccountSummaryAsync(account)
            account_info = {}
            
            for item in summary:
                account_info[item.tag] = item.value
                
            logger.info(f"💰 Account info retrieved: {account_info}")
            return account_info
            
        except Exception as e:
            logger.error(f"❌ Error getting account info: {e}")
            return {}
    
    async def get_market_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get real-time market data for a symbol"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return None
            
        try:
            contract = Stock(symbol, 'SMART', 'USD')
            ticker = await self.ib.reqMktDataAsync(contract)
            
            # Wait for data
            await asyncio.sleep(1)
            
            if ticker.marketPrice():
                data = {
                    'symbol': symbol,
                    'price': ticker.marketPrice(),
                    'bid': ticker.bid,
                    'ask': ticker.ask,
                    'volume': ticker.volume,
                    'timestamp': datetime.now()
                }
                logger.info(f"📈 Market data for {symbol}: ${data['price']}")
                return data
            else:
                logger.warning(f"⚠️ No market data for {symbol}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting market data for {symbol}: {e}")
            return None
    
    async def get_historical_data(self, symbol: str, duration: str = '1 D', 
                                bar_size: str = '1 min') -> Optional[pd.DataFrame]:
        """Get historical data from IBKR"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return None
            
        try:
            contract = Stock(symbol, 'SMART', 'USD')
            
            # Request historical data
            bars = await self.ib.reqHistoricalDataAsync(
                contract,
                endDateTime='',
                durationStr=duration,
                barSizeSetting=bar_size,
                whatToShow='TRADES',
                useRTH=True
            )
            
            if bars:
                # Convert to DataFrame
                data = []
                for bar in bars:
                    data.append({
                        'time': bar.date,
                        'open': bar.open,
                        'high': bar.high,
                        'low': bar.low,
                        'close': bar.close,
                        'volume': bar.volume
                    })
                
                df = pd.DataFrame(data)
                df.set_index('time', inplace=True)
                
                logger.info(f"📊 Retrieved {len(df)} bars for {symbol}")
                return df
            else:
                logger.warning(f"⚠️ No historical data for {symbol}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error getting historical data for {symbol}: {e}")
            return None
    
    async def place_order(self, symbol: str, action: str, quantity: int, 
                         order_type: str = 'MKT') -> Optional[str]:
        """Place an order"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return None
            
        try:
            contract = Stock(symbol, 'SMART', 'USD')
            order = Order()
            order.action = action  # 'BUY' or 'SELL'
            order.totalQuantity = quantity
            order.orderType = order_type
            
            # Submit order
            trade = self.ib.placeOrder(contract, order)
            await self.ib.sleep(1)  # Wait for order to be processed
            
            if trade.orderStatus.status == 'Submitted':
                order_id = str(trade.order.orderId)
                self.orders[order_id] = trade
                logger.info(f"✅ Order placed: {action} {quantity} {symbol} (ID: {order_id})")
                return order_id
            else:
                logger.error(f"❌ Order failed: {trade.orderStatus.status}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error placing order: {e}")
            return None
    
    async def get_positions(self) -> Dict[str, int]:
        """Get current positions"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return {}
            
        try:
            positions = await self.ib.reqPositionsAsync()
            position_dict = {}
            
            for position in positions:
                if position.contract.secType == 'STK':
                    symbol = position.contract.symbol
                    position_dict[symbol] = position.position
                    
            logger.info(f"📋 Current positions: {position_dict}")
            return position_dict
            
        except Exception as e:
            logger.error(f"❌ Error getting positions: {e}")
            return {}
    
    async def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        if not self.connected:
            logger.error("❌ Not connected to IBKR")
            return False
            
        try:
            if order_id in self.orders:
                trade = self.orders[order_id]
                self.ib.cancelOrder(trade.order)
                await self.ib.sleep(1)
                
                logger.info(f"✅ Order {order_id} cancelled")
                return True
            else:
                logger.error(f"❌ Order {order_id} not found")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error cancelling order: {e}")
            return False

# Example usage
async def main():
    """Example usage of IBKRBroker"""
    broker = IBKRBroker()
    
    try:
        # Connect
        if await broker.connect():
            # Get account info
            account_info = await broker.get_account_info()
            print(f"Account info: {account_info}")
            
            # Get market data
            market_data = await broker.get_market_data("SPY")
            print(f"Market data: {market_data}")
            
            # Get positions
            positions = await broker.get_positions()
            print(f"Positions: {positions}")
            
    except Exception as e:
        logger.error(f"Error: {e}")
        
    finally:
        await broker.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
