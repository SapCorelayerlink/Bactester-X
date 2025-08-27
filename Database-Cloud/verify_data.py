import requests
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

# Load environment variables
load_dotenv()

def fetch_polygon_15min_data():
    """Fetch 15-minute data directly from Polygon API"""
    
    api_key = os.getenv('POLYGON_API_KEY')
    if not api_key:
        print("❌ POLYGON_API_KEY not found")
        return None
    
    # Get data for the last 7 days
    end_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    
    url = f"https://api.polygon.io/v2/aggs/ticker/SPY/range/15/minute/{start_date}/{end_date}"
    
    params = {
        'apiKey': api_key,
        'adjusted': 'true',
        'sort': 'asc',
        'limit': 50000
    }
    
    try:
        print(f"📡 Fetching 15-minute data from Polygon API ({start_date} to {end_date})...")
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if data['status'] == 'OK' and data['resultsCount'] > 0:
            print(f"✅ Fetched {data['resultsCount']} records from Polygon")
            
            # Transform to pandas DataFrame
            records = []
            for record in data['results']:
                timestamp = datetime.fromtimestamp(record['t'] / 1000)
                records.append({
                    'time': timestamp,
                    'ticker': 'SPY',
                    'open': float(record['o']),
                    'high': float(record['h']),
                    'low': float(record['l']),
                    'close': float(record['c']),
                    'volume': int(record['v'])
                })
            
            df_polygon = pd.DataFrame(records)
            return df_polygon
        else:
            print("⚠️  No data found from Polygon API")
            return None
            
    except Exception as e:
        print(f"❌ Error fetching from Polygon API: {e}")
        return None

def fetch_timescaledb_15min_data():
    """Fetch 15-minute aggregated data from TimescaleDB"""
    
    # Create SQLAlchemy engine
    host = os.getenv('PG_HOST')
    port = os.getenv('PG_PORT')
    dbname = os.getenv('PG_DB')
    user = os.getenv('PG_USER')
    password = os.getenv('PG_PASS')
    sslmode = os.getenv('PG_SSLMODE')
    
    # Build connection string
    if sslmode == 'require':
        connection_string = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}?sslmode=require"
    else:
        connection_string = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}"
    
    engine = create_engine(connection_string)
    
    # Query for 15-minute aggregated data
    query = """
    SELECT time_bucket('15 minutes', time) AS bucket,
           ticker,
           FIRST(open, time)  AS open,
           MAX(high)          AS high,
           MIN(low)           AS low,
           LAST(close, time)  AS close,
           SUM(volume)        AS volume,
           COUNT(*)           AS data_points
    FROM ohlcv
    WHERE ticker = %(ticker)s
    GROUP BY bucket, ticker
    ORDER BY bucket;
    """
    
    params = {"ticker": "SPY"}
    
    try:
        print("📊 Fetching 15-minute aggregated data from TimescaleDB...")
        df_timescale = pd.read_sql(query, engine, params=params)
        print(f"✅ Retrieved {len(df_timescale)} records from TimescaleDB")
        return df_timescale
    except Exception as e:
        print(f"❌ Error fetching from TimescaleDB: {e}")
        return None

def compare_data(df_polygon, df_timescale):
    """Compare Polygon data with TimescaleDB aggregated data"""
    
    if df_polygon is None or df_timescale is None:
        print("❌ Cannot compare - missing data")
        return
    
    print("\n🔍 Data Comparison")
    print("=" * 60)
    
    # Basic statistics comparison
    print(f"📊 Record Counts:")
    print(f"  Polygon API: {len(df_polygon):,} records")
    print(f"  TimescaleDB: {len(df_timescale):,} records")
    
    # Date range comparison
    print(f"\n📅 Date Ranges:")
    print(f"  Polygon API: {df_polygon['time'].min()} to {df_polygon['time'].max()}")
    print(f"  TimescaleDB: {df_timescale['bucket'].min()} to {df_timescale['bucket'].max()}")
    
    # Price range comparison
    print(f"\n💰 Price Ranges:")
    print(f"  Polygon API: ${df_polygon['low'].min():.2f} - ${df_polygon['high'].max():.2f}")
    print(f"  TimescaleDB: ${df_timescale['low'].min():.2f} - ${df_timescale['high'].max():.2f}")
    
    # Volume comparison
    print(f"\n📈 Volume Statistics:")
    print(f"  Polygon API - Total: {df_polygon['volume'].sum():,}, Avg: {df_polygon['volume'].mean():,.0f}")
    print(f"  TimescaleDB - Total: {df_timescale['volume'].sum():,}, Avg: {df_timescale['volume'].mean():,.0f}")
    
    # Detailed comparison for overlapping time periods
    print(f"\n🔍 Detailed Comparison:")
    
    # Find overlapping time periods
    polygon_start = df_polygon['time'].min()
    polygon_end = df_polygon['time'].max()
    
    # Convert TimescaleDB timestamps to naive for comparison
    df_timescale['bucket_naive'] = df_timescale['bucket'].dt.tz_localize(None)
    
    # Filter TimescaleDB data to match Polygon date range
    df_timescale_filtered = df_timescale[
        (df_timescale['bucket_naive'] >= polygon_start) & 
        (df_timescale['bucket_naive'] <= polygon_end)
    ]
    
    print(f"  Overlapping period: {polygon_start} to {polygon_end}")
    print(f"  Polygon records in overlap: {len(df_polygon)}")
    print(f"  TimescaleDB records in overlap: {len(df_timescale_filtered)}")
    
    # Compare first few records
    print(f"\n📋 First 5 Records Comparison:")
    print("Polygon API:")
    print(df_polygon.head().to_string(index=False))
    print("\nTimescaleDB (Aggregated):")
    print(df_timescale_filtered.head().to_string(index=False))
    
    # Check for exact matches
    print(f"\n✅ Exact Matches Check:")
    
    # Round timestamps to 15-minute intervals for comparison
    df_polygon['time_rounded'] = df_polygon['time'].dt.floor('15min')
    df_timescale_filtered['bucket_rounded'] = df_timescale_filtered['bucket_naive'].dt.floor('15min')
    
    # Merge on time
    merged = pd.merge(
        df_polygon, 
        df_timescale_filtered, 
        left_on='time_rounded', 
        right_on='bucket_rounded', 
        how='inner',
        suffixes=('_polygon', '_timescale')
    )
    
    if len(merged) > 0:
        print(f"  Found {len(merged)} matching time periods")
        
        # Check price accuracy
        price_diff = abs(merged['close_polygon'] - merged['close_timescale'])
        max_price_diff = price_diff.max()
        avg_price_diff = price_diff.mean()
        
        print(f"  Max price difference: ${max_price_diff:.4f}")
        print(f"  Average price difference: ${avg_price_diff:.4f}")
        
        if max_price_diff < 0.01:  # Less than 1 cent difference
            print("  ✅ Price aggregation is ACCURATE!")
        else:
            print("  ⚠️  Price differences detected")
        
        # Check volume accuracy
        volume_diff = abs(merged['volume_polygon'] - merged['volume_timescale'])
        max_volume_diff = volume_diff.max()
        avg_volume_diff = volume_diff.mean()
        
        print(f"  Max volume difference: {max_volume_diff:,}")
        print(f"  Average volume difference: {avg_volume_diff:,.0f}")
        
        if max_volume_diff < 100:  # Less than 100 shares difference
            print("  ✅ Volume aggregation is ACCURATE!")
        else:
            print("  ⚠️  Volume differences detected")
            
    else:
        print("  ❌ No matching time periods found")

def main():
    """Main function to verify data accuracy"""
    print("🔍 SPY Data Verification Tool")
    print("=" * 60)
    
    # Fetch data from both sources
    df_polygon = fetch_polygon_15min_data()
    df_timescale = fetch_timescaledb_15min_data()
    
    # Compare the data
    compare_data(df_polygon, df_timescale)
    
    print("\n🎯 Verification Complete!")

if __name__ == "__main__":
    main()
