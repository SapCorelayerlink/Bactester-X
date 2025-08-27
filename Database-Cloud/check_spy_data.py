from db import get_db_connection
from datetime import datetime

def check_spy_data():
    db = get_db_connection()
    
    if db.connect():
        print("Checking SPY data in database...")
        
        # Check total count
        count_query = "SELECT COUNT(*) as total FROM ohlcv WHERE ticker = 'SPY';"
        result = db.execute_query(count_query)
        if result:
            print(f"Total SPY records: {result[0]['total']}")
        
        # Check latest data
        latest_query = """
        SELECT time, ticker, open, high, low, close, volume
        FROM ohlcv 
        WHERE ticker = 'SPY'
        ORDER BY time DESC 
        LIMIT 5;
        """
        result = db.execute_query(latest_query)
        if result:
            print("\nLatest 5 SPY records:")
            for row in result:
                print(f"  {row['time']} - O:{row['open']} H:{row['high']} L:{row['low']} C:{row['close']} V:{row['volume']}")
        
        # Check date range
        range_query = """
        SELECT MIN(time) as earliest, MAX(time) as latest
        FROM ohlcv 
        WHERE ticker = 'SPY';
        """
        result = db.execute_query(range_query)
        if result:
            print(f"\nDate range: {result[0]['earliest']} to {result[0]['latest']}")
        
        db.disconnect()
    else:
        print("Failed to connect to database")

if __name__ == "__main__":
    check_spy_data()
