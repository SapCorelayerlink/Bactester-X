from db import get_db_connection
from datetime import datetime

def analyze_spy_data():
    db = get_db_connection()
    
    if db.connect():
        print("📊 SPY Data Analysis")
        print("=" * 50)
        
        # Total records
        count_query = "SELECT COUNT(*) as total FROM ohlcv WHERE ticker = 'SPY';"
        result = db.execute_query(count_query)
        total_records = result[0]['total'] if result else 0
        print(f"Total SPY records: {total_records:,}")
        
        # Date range
        range_query = """
        SELECT 
            MIN(time) as earliest, 
            MAX(time) as latest,
            COUNT(DISTINCT DATE(time)) as trading_days
        FROM ohlcv 
        WHERE ticker = 'SPY';
        """
        result = db.execute_query(range_query)
        if result:
            earliest = result[0]['earliest']
            latest = result[0]['latest']
            trading_days = result[0]['trading_days']
            print(f"Date range: {earliest} to {latest}")
            print(f"Trading days: {trading_days}")
        
        # Daily breakdown
        print("\n📅 Daily Data Breakdown:")
        daily_query = """
        SELECT 
            DATE(time) as date,
            COUNT(*) as records,
            MIN(time) as first_record,
            MAX(time) as last_record,
            MIN(open) as day_low,
            MAX(high) as day_high,
            AVG(volume) as avg_volume
        FROM ohlcv 
        WHERE ticker = 'SPY'
        GROUP BY DATE(time)
        ORDER BY date;
        """
        result = db.execute_query(daily_query)
        if result:
            for row in result:
                print(f"  {row['date']}: {row['records']:,} records | "
                      f"Range: ${row['day_low']:.2f}-${row['day_high']:.2f} | "
                      f"Avg Volume: {row['avg_volume']:,.0f}")
        
        # Market hours analysis (assuming 9:30 AM - 4:00 PM ET)
        print("\n🕐 Market Hours Analysis:")
        market_hours_query = """
        SELECT 
            COUNT(*) as total_records,
            COUNT(CASE WHEN EXTRACT(HOUR FROM time AT TIME ZONE 'UTC') BETWEEN 13 AND 20 THEN 1 END) as market_hours,
            COUNT(CASE WHEN EXTRACT(HOUR FROM time AT TIME ZONE 'UTC') NOT BETWEEN 13 AND 20 THEN 1 END) as after_hours
        FROM ohlcv 
        WHERE ticker = 'SPY';
        """
        result = db.execute_query(market_hours_query)
        if result:
            total = result[0]['total_records']
            market_hours = result[0]['market_hours']
            after_hours = result[0]['after_hours']
            print(f"  Market hours (9:30 AM - 4:00 PM ET): {market_hours:,} records ({market_hours/total*100:.1f}%)")
            print(f"  After hours: {after_hours:,} records ({after_hours/total*100:.1f}%)")
        
        # Price statistics
        print("\n💰 Price Statistics:")
        price_query = """
        SELECT 
            MIN(low) as all_time_low,
            MAX(high) as all_time_high,
            AVG(close) as avg_close,
            STDDEV(close) as price_volatility
        FROM ohlcv 
        WHERE ticker = 'SPY';
        """
        result = db.execute_query(price_query)
        if result:
            print(f"  All-time low: ${result[0]['all_time_low']:.2f}")
            print(f"  All-time high: ${result[0]['all_time_high']:.2f}")
            print(f"  Average close: ${result[0]['avg_close']:.2f}")
            print(f"  Price volatility: ${result[0]['price_volatility']:.2f}")
        
        # Volume analysis
        print("\n📈 Volume Analysis:")
        volume_query = """
        SELECT 
            MIN(volume) as min_volume,
            MAX(volume) as max_volume,
            AVG(volume) as avg_volume,
            SUM(volume) as total_volume
        FROM ohlcv 
        WHERE ticker = 'SPY';
        """
        result = db.execute_query(volume_query)
        if result:
            print(f"  Min volume: {result[0]['min_volume']:,}")
            print(f"  Max volume: {result[0]['max_volume']:,}")
            print(f"  Average volume: {result[0]['avg_volume']:,.0f}")
            print(f"  Total volume: {result[0]['total_volume']:,}")
        
        db.disconnect()
    else:
        print("Failed to connect to database")

if __name__ == "__main__":
    analyze_spy_data()
