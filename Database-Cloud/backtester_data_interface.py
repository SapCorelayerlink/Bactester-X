from sqlalchemy import create_engine, text
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os
from typing import Optional, List, Dict, Union

# Load environment variables
load_dotenv()

class BacktesterDataInterface:
    """
    Data interface for backtester integration with TimescaleDB
    Provides clean methods to fetch historical data for backtesting
    """
    
    def __init__(self):
        self.api_key = os.getenv('POLYGON_API_KEY')
        self.host = os.getenv('PG_HOST')
        self.port = os.getenv('PG_PORT')
        self.dbname = os.getenv('PG_DB')
        self.user = os.getenv('PG_USER')
        self.password = os.getenv('PG_PASS')
        self.sslmode = os.getenv('PG_SSLMODE')
        
        # Validate environment variables
        if not all([self.host, self.port, self.dbname, self.user, self.password]):
            raise ValueError("Database environment variables not properly configured")
        
        # Create SQLAlchemy engine
        self.engine = self._create_engine()
    
    def _create_engine(self):
        """Create SQLAlchemy engine"""
        try:
            if self.sslmode == 'require':
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}?sslmode=require"
            else:
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}"
            
            engine = create_engine(connection_string)
            print("✅ Backtester data interface connected!")
            return engine
        except Exception as e:
            print(f"❌ Error creating engine: {e}")
            return None
    
    def get_historical_data(self, 
                          ticker: str,
                          start_date: Union[str, datetime],
                          end_date: Union[str, datetime],
                          timeframe: str = '1m',
                          columns: Optional[List[str]] = None) -> Optional[pd.DataFrame]:
        """
        Get historical OHLCV data for backtesting
        
        Args:
            ticker: Stock ticker symbol
            start_date: Start date (YYYY-MM-DD or datetime)
            end_date: End date (YYYY-MM-DD or datetime)
            timeframe: Data timeframe ('1m', '5m', '15m', '30m', '1h', '4h', '1d')
            columns: Specific columns to return (default: all OHLCV)
        
        Returns:
            DataFrame with OHLCV data indexed by timestamp
        """
        if not self.engine:
            print("❌ Database engine not available")
            return None
        
        # Convert dates to proper format
        if isinstance(start_date, str):
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if isinstance(end_date, str):
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
        
        # Set default columns
        if columns is None:
            columns = ['time', 'ticker', 'open', 'high', 'low', 'close', 'volume']
        
        try:
            # Build query based on timeframe
            if timeframe == '1m':
                # Raw 1-minute data
                query = f"""
                SELECT {', '.join(columns)}
                FROM ohlcv
                WHERE ticker = %(ticker)s
                  AND time >= %(start_date)s
                  AND time <= %(end_date)s
                ORDER BY time;
                """
            else:
                # Aggregated data using TimescaleDB time_bucket
                query = f"""
                SELECT time_bucket('{timeframe}', time) AS time,
                       ticker,
                       FIRST(open, time) AS open,
                       MAX(high) AS high,
                       MIN(low) AS low,
                       LAST(close, time) AS close,
                       SUM(volume) AS volume
                FROM ohlcv
                WHERE ticker = %(ticker)s
                  AND time >= %(start_date)s
                  AND time <= %(end_date)s
                GROUP BY time_bucket('{timeframe}', time), ticker
                ORDER BY time;
                """
            
            # Execute query
            df = pd.read_sql(query, self.engine, params={
                'ticker': ticker,
                'start_date': start_date,
                'end_date': end_date
            })
            
            if df.empty:
                print(f"⚠️  No data found for {ticker} from {start_date} to {end_date}")
                return None
            
            # Set time as index
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
            
            print(f"✅ Retrieved {len(df)} records for {ticker} ({timeframe})")
            return df
            
        except Exception as e:
            print(f"❌ Error fetching historical data: {e}")
            return None
    
    def get_latest_data(self, ticker: str, timeframe: str = '1m', limit: int = 100) -> Optional[pd.DataFrame]:
        """
        Get the most recent data for a ticker
        
        Args:
            ticker: Stock ticker symbol
            timeframe: Data timeframe
            limit: Number of records to return
        
        Returns:
            DataFrame with latest OHLCV data
        """
        if not self.engine:
            return None
        
        try:
            if timeframe == '1m':
                query = f"""
                SELECT time, ticker, open, high, low, close, volume
                FROM ohlcv
                WHERE ticker = %(ticker)s
                ORDER BY time DESC
                LIMIT %(limit)s;
                """
            else:
                query = f"""
                SELECT time_bucket('{timeframe}', time) AS time,
                       ticker,
                       FIRST(open, time) AS open,
                       MAX(high) AS high,
                       MIN(low) AS low,
                       LAST(close, time) AS close,
                       SUM(volume) AS volume
                FROM ohlcv
                WHERE ticker = %(ticker)s
                GROUP BY time_bucket('{timeframe}', time), ticker
                ORDER BY time DESC
                LIMIT %(limit)s;
                """
            
            df = pd.read_sql(query, self.engine, params={'ticker': ticker, 'limit': limit})
            
            if df.empty:
                return None
            
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
            df = df.sort_index()  # Sort by time ascending
            
            return df
            
        except Exception as e:
            print(f"❌ Error fetching latest data: {e}")
            return None
    
    def get_available_tickers(self) -> List[str]:
        """Get list of available tickers in the database"""
        if not self.engine:
            return []
        
        try:
            query = "SELECT DISTINCT ticker FROM ohlcv ORDER BY ticker;"
            df = pd.read_sql(query, self.engine)
            return df['ticker'].tolist()
        except Exception as e:
            print(f"❌ Error fetching tickers: {e}")
            return []
    
    def get_data_range(self, ticker: str) -> Optional[Dict]:
        """Get the date range of available data for a ticker"""
        if not self.engine:
            return None
        
        try:
            query = """
            SELECT MIN(time) as start_date, MAX(time) as end_date, COUNT(*) as total_records
            FROM ohlcv
            WHERE ticker = %(ticker)s;
            """
            
            df = pd.read_sql(query, self.engine, params={'ticker': ticker})
            
            if df.empty or df.iloc[0]['start_date'] is None:
                return None
            
            return {
                'start_date': df.iloc[0]['start_date'],
                'end_date': df.iloc[0]['end_date'],
                'total_records': df.iloc[0]['total_records']
            }
            
        except Exception as e:
            print(f"❌ Error fetching data range: {e}")
            return None
    
    def validate_data_quality(self, ticker: str, start_date: str, end_date: str) -> Dict:
        """
        Validate data quality for backtesting
        
        Returns:
            Dictionary with data quality metrics
        """
        if not self.engine:
            return {'error': 'Database not connected'}
        
        try:
            # Get data
            df = self.get_historical_data(ticker, start_date, end_date, '1m')
            
            if df is None or df.empty:
                return {'error': 'No data available'}
            
            # Calculate quality metrics
            total_periods = len(df)
            missing_periods = 0
            zero_volume_periods = len(df[df['volume'] == 0])
            
            # Check for gaps (assuming 1-minute data)
            expected_periods = (pd.to_datetime(end_date) - pd.to_datetime(start_date)).total_seconds() / 60
            data_coverage = total_periods / expected_periods if expected_periods > 0 else 0
            
            return {
                'ticker': ticker,
                'start_date': start_date,
                'end_date': end_date,
                'total_periods': total_periods,
                'data_coverage': round(data_coverage * 100, 2),
                'zero_volume_periods': zero_volume_periods,
                'avg_volume': df['volume'].mean(),
                'price_range': {
                    'min': df['low'].min(),
                    'max': df['high'].max()
                }
            }
            
        except Exception as e:
            return {'error': str(e)}

# Example usage for backtester integration
def example_backtester_usage():
    """Example of how to use the data interface in a backtester"""
    
    # Initialize data interface
    data_interface = BacktesterDataInterface()
    
    # Get historical data for backtesting
    spy_data = data_interface.get_historical_data(
        ticker='SPY',
        start_date='2024-01-01',
        end_date='2024-01-31',
        timeframe='5m'
    )
    
    if spy_data is not None:
        print("📊 Data ready for backtesting:")
        print(f"Shape: {spy_data.shape}")
        print(f"Date range: {spy_data.index.min()} to {spy_data.index.max()}")
        print("\nFirst 5 records:")
        print(spy_data.head())
        
        # Example backtester loop structure
        print("\n🔄 Example backtester loop structure:")
        for timestamp, row in spy_data.iterrows():
            # Your backtester logic here
            # row['open'], row['high'], row['low'], row['close'], row['volume']
            pass
    
    # Validate data quality
    quality = data_interface.validate_data_quality('SPY', '2024-01-01', '2024-01-31')
    print(f"\n📋 Data Quality Report:")
    for key, value in quality.items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    example_backtester_usage()
