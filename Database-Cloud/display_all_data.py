from sqlalchemy import create_engine
import pandas as pd
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def display_all_data_examples():
    """Show different ways to display all aggregated data"""
    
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
    
    # Query to get 5-minute aggregated data
    query = """
    SELECT time_bucket('5 minutes', time) AS bucket,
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
    
    # Load data into pandas
    df = pd.read_sql(query, engine, params=params)
    
    print("📊 SPY 5-Minute Aggregated Data Examples")
    print("=" * 60)
    print(f"Total records: {len(df):,}")
    
    # Example 1: Display all data
    print("\n1️⃣ Display ALL data:")
    print("=" * 40)
    print(df.to_string(index=False))
    
    # Example 2: Display with pandas display options
    print("\n2️⃣ Display with pandas options:")
    print("=" * 40)
    # Set pandas to display all rows
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', None)
    print(df)
    
    # Example 3: Display in chunks
    print("\n3️⃣ Display in chunks of 20:")
    print("=" * 40)
    chunk_size = 20
    for i in range(0, len(df), chunk_size):
        chunk = df.iloc[i:i+chunk_size]
        print(f"\n--- Records {i+1} to {min(i+chunk_size, len(df))} ---")
        print(chunk.to_string(index=False))
        
        # Ask user if they want to continue
        if i + chunk_size < len(df):
            continue_choice = input("\nPress Enter to continue, 'q' to quit: ").strip().lower()
            if continue_choice == 'q':
                break
    
    # Example 4: Save to file and display summary
    print("\n4️⃣ Save to file and show summary:")
    print("=" * 40)
    filename = "spy_5min_all_data.csv"
    df.to_csv(filename, index=False)
    print(f"✅ All data saved to {filename}")
    
    # Show summary statistics
    print(f"\n📈 Summary Statistics:")
    print(f"  Total records: {len(df):,}")
    print(f"  Date range: {df['bucket'].min()} to {df['bucket'].max()}")
    print(f"  Average volume: {df['volume'].mean():,.0f}")
    print(f"  Price range: ${df['low'].min():.2f} - ${df['high'].max():.2f}")
    
    # Example 5: Display specific date ranges
    print("\n5️⃣ Display specific date ranges:")
    print("=" * 40)
    
    # Get unique dates
    df['date'] = df['bucket'].dt.date
    unique_dates = df['date'].unique()
    
    print(f"Available dates: {len(unique_dates)}")
    for i, date in enumerate(unique_dates[:5]):  # Show first 5 dates
        day_data = df[df['date'] == date]
        print(f"  {date}: {len(day_data)} records")
    
    # Ask user to select a date
    if len(unique_dates) > 0:
        selected_date = input(f"\nEnter date to view (YYYY-MM-DD) or press Enter to skip: ").strip()
        if selected_date:
            try:
                selected_data = df[df['date'] == selected_date]
                if not selected_data.empty:
                    print(f"\n📅 Data for {selected_date}:")
                    print(selected_data.to_string(index=False))
                else:
                    print(f"❌ No data found for {selected_date}")
            except:
                print("❌ Invalid date format")

if __name__ == "__main__":
    display_all_data_examples()
