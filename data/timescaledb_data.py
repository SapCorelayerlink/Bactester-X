import os
import pandas as pd
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Union
# Try to load .env file, but don't fail if it doesn't exist
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")

logger = logging.getLogger(__name__)

class TimescaleDBDataProvider:
    """
    Data provider that uses TimescaleDB for historical and real-time market data.
    Provides 1-minute data and calculates other timeframes on-demand.
    """
    
    def __init__(self):
        """Initialize the TimescaleDB data provider."""
        # Try to get from environment variables first, then fall back to config
        self.host = os.getenv('PG_HOST')
        self.port = os.getenv('PG_PORT')
        self.dbname = os.getenv('PG_DB')
        self.user = os.getenv('PG_USER')
        self.password = os.getenv('PG_PASS')
        self.sslmode = os.getenv('PG_SSLMODE')
        
        # If environment variables are not set, use config defaults
        if not all([self.host, self.port, self.dbname, self.user, self.password]):
            try:
                import config
                self.host = config.PG_HOST
                self.port = config.PG_PORT
                self.dbname = config.PG_DB
                self.user = config.PG_USER
                self.password = config.PG_PASS
                self.sslmode = config.PG_SSLMODE
                logger.info("Using configuration defaults for TimescaleDB connection")
            except ImportError:
                raise ValueError("TimescaleDB environment variables not properly configured and config module not available")
        
        # Create SQLAlchemy engine
        self.engine = self._create_engine()
        
        # Timeframe mapping for TimescaleDB
        self.timeframe_map = {
            "1min": "1 minute",
            "5min": "5 minutes", 
            "15min": "15 minutes",
            "30min": "30 minutes",
            "1h": "1 hour",
            "2h": "2 hours",
            "3h": "3 hours",
            "4h": "4 hours",
            "1d": "1 day",
            "1w": "1 week",
            "1m": "1 month"
        }
    
    def _create_engine(self):
        """Create SQLAlchemy engine for TimescaleDB connection."""
        try:
            from sqlalchemy import create_engine
            
            if self.sslmode == 'require':
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}?sslmode=require"
            else:
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}"
            
            engine = create_engine(connection_string)
            logger.info("✅ TimescaleDB data provider connected!")
            return engine
        except Exception as e:
            logger.error(f"❌ Error creating TimescaleDB engine: {e}")
            return None
    
    async def get_historical_bars(self, 
                                symbol: str,
                                from_date: datetime,
                                to_date: datetime,
                                interval: str = "1D") -> Optional[pd.DataFrame]:
        """
        Get historical OHLCV data from TimescaleDB.
        
        Args:
            symbol: Stock ticker symbol
            from_date: Start date
            to_date: End date
            interval: Time interval (1min, 5min, 15min, 30min, 1h, 4h, 1d, etc.)
        
        Returns:
            DataFrame with OHLCV data indexed by timestamp
        """
        if not self.engine:
            logger.error("❌ Database engine not available")
            return None
        
        try:
            # Convert interval to TimescaleDB format
            timeframe = self.timeframe_map.get(interval, "1 day")
            
            # Build query based on timeframe
            if interval == "1min" or interval == "1":
                # Raw 1-minute data
                query = """
                SELECT time, symbol, open, high, low, close, volume
                FROM ohlcv
                WHERE symbol = %(symbol)s
                  AND time >= %(from_date)s
                  AND time <= %(to_date)s
                ORDER BY time;
                """
            else:
                # Aggregated data using TimescaleDB time_bucket
                query = f"""
                SELECT time_bucket('{timeframe}', time) AS time,
                       symbol,
                       FIRST(open, time) AS open,
                       MAX(high) AS high,
                       MIN(low) AS low,
                       LAST(close, time) AS close,
                       SUM(volume) AS volume
                FROM ohlcv
                WHERE symbol = %(symbol)s
                  AND time >= %(from_date)s
                  AND time <= %(to_date)s
                GROUP BY time_bucket('{timeframe}', time), symbol
                ORDER BY time;
                """
            
            # Execute query
            df = pd.read_sql(query, self.engine, params={
                'symbol': symbol,
                'from_date': from_date,
                'to_date': to_date
            })
            
            if df.empty:
                logger.warning(f"⚠️  No data found for {symbol} from {from_date} to {to_date}")
                return None
            
            # Set time as index and standardize column names
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
            
            # Standardize column names to match expected format
            column_mapping = {
                'open': 'Open', 'high': 'High', 'low': 'Low', 
                'close': 'Close', 'volume': 'Volume'
            }
            df.rename(columns=column_mapping, inplace=True)
            
            logger.info(f"✅ Retrieved {len(df)} records for {symbol} ({interval})")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error fetching historical data: {e}")
            return None
    
    async def get_latest_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get the latest price for a symbol.
        
        Args:
            symbol: Stock ticker symbol
        
        Returns:
            Dictionary with latest price data
        """
        if not self.engine:
            return None
        
        try:
            query = """
            SELECT time, symbol, open, high, low, close, volume
            FROM ohlcv
            WHERE symbol = %(symbol)s
            ORDER BY time DESC
            LIMIT 1;
            """
            
            df = pd.read_sql(query, self.engine, params={'symbol': symbol})
            
            if df.empty:
                return None
            
            latest = df.iloc[0]
            return {
                'symbol': latest['symbol'],
                'price': float(latest['close']),
                'timestamp': latest['time'],
                'open': float(latest['open']),
                'high': float(latest['high']),
                'low': float(latest['low']),
                'close': float(latest['close']),
                'volume': int(latest['volume'])
            }
            
        except Exception as e:
            logger.error(f"❌ Error fetching latest price: {e}")
            return None
    
    async def get_available_symbols(self) -> List[str]:
        """Get list of available symbols in the database."""
        if not self.engine:
            return []
        
        try:
            query = "SELECT DISTINCT symbol FROM ohlcv ORDER BY symbol;"
            df = pd.read_sql(query, self.engine)
            return df['symbol'].tolist()
        except Exception as e:
            logger.error(f"❌ Error fetching symbols: {e}")
            return []
    
    async def stream_live_prices(self, 
                               symbols: List[str], 
                               on_price_callback) -> None:
        """
        Stream live prices for symbols.
        Note: This is a simplified implementation that polls the database.
        For real-time streaming, you would need to implement WebSocket or similar.
        
        Args:
            symbols: List of symbols to stream
            on_price_callback: Callback function for price updates
        """
        logger.info(f"🔄 Starting price streaming for {symbols}")
        
        try:
            while True:
                for symbol in symbols:
                    price_data = await self.get_latest_price(symbol)
                    if price_data:
                        await on_price_callback(price_data)
                
                # Poll every 1 minute (adjust as needed)
                await asyncio.sleep(60)
                
        except Exception as e:
            logger.error(f"❌ Error in price streaming: {e}")
    
    async def stop_streaming(self) -> None:
        """Stop price streaming."""
        logger.info("🛑 Price streaming stopped")
    
    def get_data_summary(self, symbol: str) -> Dict[str, Any]:
        """
        Get summary statistics for a symbol.
        
        Args:
            symbol: Stock ticker symbol
        
        Returns:
            Dictionary with data summary
        """
        if not self.engine:
            return {}
        
        try:
            query = """
            SELECT 
                COUNT(*) as total_records,
                MIN(time) as earliest_date,
                MAX(time) as latest_date,
                MIN(low) as all_time_low,
                MAX(high) as all_time_high,
                AVG(close) as avg_close
            FROM ohlcv
            WHERE symbol = %(symbol)s;
            """
            
            df = pd.read_sql(query, self.engine, params={'symbol': symbol})
            
            if df.empty:
                return {}
            
            result = df.iloc[0]
            return {
                'symbol': symbol,
                'total_records': int(result['total_records']),
                'earliest_date': result['earliest_date'],
                'latest_date': result['latest_date'],
                'all_time_low': float(result['all_time_low']),
                'all_time_high': float(result['all_time_high']),
                'avg_close': float(result['avg_close'])
            }
            
        except Exception as e:
            logger.error(f"❌ Error getting data summary: {e}")
            return {}

# Note: Create instances as needed rather than at module level
# Example: data_provider = TimescaleDBDataProvider()
