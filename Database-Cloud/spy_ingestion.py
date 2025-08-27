import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from db import get_db_connection
import time
import logging

# Load environment variables
load_dotenv()

# Set up logging without emojis to avoid encoding issues
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('spy_ingestion.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SPYDataIngestion:
    def __init__(self):
        self.api_key = os.getenv('POLYGON_API_KEY')
        self.db = get_db_connection()
        self.ticker = 'SPY'
        
        if not self.api_key:
            raise ValueError("POLYGON_API_KEY not found in environment variables")
    
    def connect_db(self):
        """Connect to TimescaleDB"""
        if not self.db.connect():
            logger.error("Failed to connect to database")
            return False
        logger.info("Connected to TimescaleDB")
        return True
    
    def fetch_polygon_data(self, start_date, end_date, multiplier=1, timespan='minute'):
        """
        Fetch data from Polygon API
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            multiplier: Time multiplier (1 for 1 minute)
            timespan: Time span ('minute', 'hour', 'day', etc.)
        """
        url = f"https://api.polygon.io/v2/aggs/ticker/{self.ticker}/range/{multiplier}/{timespan}/{start_date}/{end_date}"
        
        params = {
            'apiKey': self.api_key,
            'adjusted': 'true',
            'sort': 'asc',
            'limit': 50000  # Maximum limit
        }
        
        try:
            logger.info(f"Fetching {self.ticker} data from {start_date} to {end_date}")
            response = requests.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            if data['status'] == 'OK' and data['resultsCount'] > 0:
                logger.info(f"Fetched {data['resultsCount']} records for {self.ticker}")
                return data['results']
            else:
                logger.warning(f"No data found for {self.ticker} from {start_date} to {end_date}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from Polygon API: {e}")
            return []
    
    def transform_data(self, polygon_data):
        """
        Transform Polygon API data to our database format
        """
        transformed_data = []
        
        for record in polygon_data:
            # Convert timestamp from milliseconds to datetime
            timestamp = datetime.fromtimestamp(record['t'] / 1000)
            
            transformed_record = {
                'time': timestamp,
                'symbol': self.ticker,
                'open': float(record['o']),
                'high': float(record['h']),
                'low': float(record['l']),
                'close': float(record['c']),
                'volume': int(record['v'])
            }
            transformed_data.append(transformed_record)
        
        return transformed_data
    
    def insert_data(self, data):
        """
        Insert data into TimescaleDB
        """
        if not data:
            logger.warning("No data to insert")
            return 0
        
        insert_query = """
        INSERT INTO ohlcv (time, symbol, open, high, low, close, volume)
        VALUES (%(time)s, %(symbol)s, %(open)s, %(high)s, %(low)s, %(close)s, %(volume)s)
        ON CONFLICT (time, symbol) DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            volume = EXCLUDED.volume;
        """
        
        try:
            rows_affected = self.db.execute_many(insert_query, data)
            logger.info(f"Inserted/Updated {rows_affected} records for {self.ticker}")
            return rows_affected
        except Exception as e:
            logger.error(f"Error inserting data: {e}")
            return 0
    
    def ingest_historical_data(self, start_date, end_date):
        """
        Ingest historical data for a date range
        """
        logger.info(f"Starting historical data ingestion for {self.ticker}")
        
        if not self.connect_db():
            return False
        
        try:
            # Fetch data from Polygon
            polygon_data = self.fetch_polygon_data(start_date, end_date)
            
            if polygon_data:
                # Transform data
                transformed_data = self.transform_data(polygon_data)
                
                # Insert into database
                rows_inserted = self.insert_data(transformed_data)
                
                logger.info(f"Historical ingestion completed: {rows_inserted} records processed")
                return True
            else:
                logger.warning("No data to process")
                return False
                
        except Exception as e:
            logger.error(f"Error during historical ingestion: {e}")
            return False
        finally:
            self.db.disconnect()
    
    def ingest_recent_data(self, days_back=7):
        """
        Ingest recent data (last N days)
        """
        # Use yesterday as end date to avoid future dates
        end_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
        
        logger.info(f"Ingesting recent data for {self.ticker} from {start_date} to {end_date}")
        return self.ingest_historical_data(start_date, end_date)
    
    def get_latest_data(self):
        """
        Get the latest data point from the database
        """
        query = """
        SELECT time, symbol, open, high, low, close, volume
        FROM ohlcv
        WHERE symbol = %s
        ORDER BY time DESC
        LIMIT 1;
        """
        
        try:
            if not self.db.connection or self.db.connection.closed:
                self.connect_db()
            
            result = self.db.execute_query(query, (self.ticker,))
            if result:
                return result[0]
            return None
        except Exception as e:
            logger.error(f"Error getting latest data: {e}")
            return None
    
    def check_data_gaps(self, start_date, end_date):
        """
        Check for data gaps in the specified date range
        """
        query = """
        SELECT 
            time_bucket('1 day', time) AS day,
            COUNT(*) as record_count,
            MIN(time) as first_record,
            MAX(time) as last_record
        FROM ohlcv
        WHERE symbol = %s
          AND time >= %s
          AND time <= %s
        GROUP BY day
        ORDER BY day;
        """
        
        try:
            if not self.db.connection or self.db.connection.closed:
                self.connect_db()
            
            result = self.db.execute_query(query, (self.ticker, start_date, end_date))
            return result
        except Exception as e:
            logger.error(f"Error checking data gaps: {e}")
            return []

def main():
    """Main function to run the ingestion"""
    try:
        # Initialize ingestion
        ingestion = SPYDataIngestion()
        
        print("SPY Data Ingestion Tool")
        print("=" * 50)
        
        # Check latest data
        latest = ingestion.get_latest_data()
        if latest:
            print(f"Latest data point: {latest['time']} - Close: ${latest['close']}")
        else:
            print("No existing data found")
        
        # Ingest historical data (last 90 days for better backtesting)
        print("\nIngesting historical data (last 90 days)...")
        success = ingestion.ingest_recent_data(days_back=90)
        
        if success:
            print("Historical data ingestion completed!")
            
            # Check data quality
            end_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
            
            gaps = ingestion.check_data_gaps(start_date, end_date)
            if gaps:
                print(f"\nData summary for last 90 days:")
                total_records = 0
                for gap in gaps:
                    print(f"  {gap['day']}: {gap['record_count']} records")
                    total_records += gap['record_count']
                print(f"  Total records: {total_records:,}")
        
        else:
            print("Historical data ingestion failed!")
        
    except Exception as e:
        logger.error(f"Main execution error: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
