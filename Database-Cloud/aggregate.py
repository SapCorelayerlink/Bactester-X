from sqlalchemy import create_engine
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

class DataAggregator:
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
        self.engine = self.create_engine()
    
    def create_engine(self):
        """Create SQLAlchemy engine"""
        try:
            # Build connection string
            if self.sslmode == 'require':
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}?sslmode=require"
            else:
                connection_string = f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.dbname}"
            
            engine = create_engine(connection_string)
            print("✅ SQLAlchemy engine created successfully!")
            return engine
        except Exception as e:
            print(f"❌ Error creating SQLAlchemy engine: {e}")
            return None
    
    def get_available_timeframes(self):
        """Return available timeframe options"""
        return {
            '1m': '1 minute',
            '5m': '5 minutes', 
            '15m': '15 minutes',
            '30m': '30 minutes',
            '1h': '1 hour',
            '4h': '4 hours',
            '1d': '1 day',
            '1w': '1 week'
        }
    
    def validate_timeframe(self, timeframe):
        """Validate user input timeframe"""
        available = self.get_available_timeframes()
        if timeframe.lower() in available:
            return available[timeframe.lower()]
        else:
            print(f"❌ Invalid timeframe. Available options: {', '.join(available.keys())}")
            return None
    
    def get_time_range_input(self):
        """Get time range from user"""
        print("\n📅 Time Range Options:")
        print("1. Last 1 day")
        print("2. Last 7 days") 
        print("3. Last 30 days")
        print("4. Custom date range")
        print("5. All available data")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            return "NOW() - INTERVAL '1 day'", "NOW()"
        elif choice == '2':
            return "NOW() - INTERVAL '7 days'", "NOW()"
        elif choice == '3':
            return "NOW() - INTERVAL '30 days'", "NOW()"
        elif choice == '4':
            start_date = input("Enter start date (YYYY-MM-DD): ").strip()
            end_date = input("Enter end date (YYYY-MM-DD): ").strip()
            return f"'{start_date}'", f"'{end_date}'"
        elif choice == '5':
            return "NULL", "NULL"
        else:
            print("❌ Invalid choice. Using last 7 days as default.")
            return "NOW() - INTERVAL '7 days'", "NOW()"
    
    def aggregate_data(self, timeframe, ticker='SPY', start_time=None, end_time=None):
        """
        Aggregate OHLCV data for specified timeframe
        
        Args:
            timeframe: Time bucket (e.g., '5 minutes', '1 hour')
            ticker: Stock ticker symbol
            start_time: Start time filter (SQL expression)
            end_time: End time filter (SQL expression)
        """
        if not self.engine:
            print("❌ SQLAlchemy engine not available")
            return None
        
        try:
            # Build the query
            query = f"""
            SELECT time_bucket('{timeframe}', time) AS bucket,
                   ticker,
                   FIRST(open, time)  AS open,
                   MAX(high)          AS high,
                   MIN(low)           AS low,
                   LAST(close, time)  AS close,
                   SUM(volume)        AS volume,
                   COUNT(*)           AS data_points
            FROM ohlcv
            WHERE ticker = %(ticker)s
            """
            
            params = {"ticker": ticker}
            
            # Add time filters if provided
            if start_time and start_time != "NULL":
                query += f" AND time >= {start_time}"
            if end_time and end_time != "NULL":
                query += f" AND time <= {end_time}"
            
            query += """
            GROUP BY bucket, ticker
            ORDER BY bucket;
            """
            
            print(f"📊 Aggregating {ticker} data into {timeframe} buckets...")
            
            # Execute query and load into pandas using SQLAlchemy
            df = pd.read_sql(query, self.engine, params=params)
            
            if df.empty:
                print("⚠️  No data found for the specified criteria.")
                return None
            
            print(f"✅ Retrieved {len(df)} aggregated records")
            return df
            
        except Exception as e:
            print(f"❌ Error aggregating data: {e}")
            return None
    
    def display_results(self, df, timeframe):
        """Display aggregation results"""
        if df is None or df.empty:
            return
        
        print(f"\n📈 {timeframe} Aggregation Results:")
        print("=" * 60)
        
        # Basic statistics
        print(f"Total records: {len(df):,}")
        print(f"Date range: {df['bucket'].min()} to {df['bucket'].max()}")
        print(f"Average volume: {df['volume'].mean():,.0f}")
        print(f"Price range: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
        
        # Ask user what they want to see
        print(f"\n📋 Data Display Options:")
        print("1. First 5 records only")
        print("2. Last 5 records only")
        print("3. First 10 records")
        print("4. Last 10 records")
        print("5. All records")
        print("6. Custom number of records")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            print(f"\n📋 First 5 {timeframe} candles:")
            print(df.head().to_string(index=False))
        elif choice == '2':
            print(f"\n📋 Last 5 {timeframe} candles:")
            print(df.tail().to_string(index=False))
        elif choice == '3':
            print(f"\n📋 First 10 {timeframe} candles:")
            print(df.head(10).to_string(index=False))
        elif choice == '4':
            print(f"\n📋 Last 10 {timeframe} candles:")
            print(df.tail(10).to_string(index=False))
        elif choice == '5':
            print(f"\n📋 All {len(df)} {timeframe} candles:")
            print(df.to_string(index=False))
        elif choice == '6':
            try:
                num_records = int(input("Enter number of records to display: "))
                if num_records > 0:
                    print(f"\n📋 First {num_records} {timeframe} candles:")
                    print(df.head(num_records).to_string(index=False))
                else:
                    print("❌ Invalid number. Showing first 5 records.")
                    print(df.head().to_string(index=False))
            except ValueError:
                print("❌ Invalid input. Showing first 5 records.")
                print(df.head().to_string(index=False))
        else:
            print("❌ Invalid choice. Showing first 5 records.")
            print(df.head().to_string(index=False))
        
        # Save to CSV option
        save_choice = input(f"\n💾 Save {timeframe} data to CSV? (y/n): ").strip().lower()
        if save_choice == 'y':
            filename = f"spy_{timeframe.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False)
            print(f"✅ Data saved to {filename}")
    
    def run_interactive(self):
        """Run interactive aggregation tool"""
        print("🚀 SPY Data Aggregation Tool")
        print("=" * 50)
        
        # Show available timeframes
        timeframes = self.get_available_timeframes()
        print("\n⏰ Available Timeframes:")
        for key, value in timeframes.items():
            print(f"  {key}: {value}")
        
        # Get user input
        timeframe_input = input("\nEnter timeframe (e.g., 5m, 1h, 1d): ").strip()
        timeframe = self.validate_timeframe(timeframe_input)
        
        if not timeframe:
            return
        
        # Get ticker (default to SPY)
        ticker = input("Enter ticker symbol (default: SPY): ").strip().upper()
        if not ticker:
            ticker = 'SPY'
        
        # Get time range
        start_time, end_time = self.get_time_range_input()
        
        # Aggregate data
        df = self.aggregate_data(timeframe, ticker, start_time, end_time)
        
        # Display results
        self.display_results(df, timeframe)

def main():
    """Main function"""
    try:
        aggregator = DataAggregator()
        aggregator.run_interactive()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
