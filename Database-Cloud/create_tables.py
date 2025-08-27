import os
from dotenv import load_dotenv
from db import get_db_connection

# Load environment variables
load_dotenv()

def create_ohlcv_tables():
    """Create OHLCV tables and hypertables for time-series data"""
    
    db = get_db_connection()
    
    if not db.connect():
        print("❌ Failed to connect to database")
        return False
    
    try:
        # Create the main OHLCV table
        create_table_query = """
        CREATE TABLE IF NOT EXISTS ohlcv (
            time TIMESTAMPTZ NOT NULL,
            ticker VARCHAR(10) NOT NULL,
            open DECIMAL(10,4) NOT NULL,
            high DECIMAL(10,4) NOT NULL,
            low DECIMAL(10,4) NOT NULL,
            close DECIMAL(10,4) NOT NULL,
            volume BIGINT NOT NULL,
            PRIMARY KEY (time, ticker)
        );
        """
        
        print("📊 Creating OHLCV table...")
        db.execute_query(create_table_query)
        print("✅ OHLCV table created successfully!")
        
        # Convert to hypertable for time-series optimization
        hypertable_query = """
        SELECT create_hypertable('ohlcv', 'time', 
            if_not_exists => TRUE,
            chunk_time_interval => INTERVAL '1 day'
        );
        """
        
        print("⚡ Converting to hypertable...")
        result = db.execute_query(hypertable_query)
        if result:
            print("✅ Hypertable created successfully!")
        else:
            print("ℹ️  Hypertable already exists or creation skipped")
        
        # Create indexes for better query performance
        print("🔍 Creating indexes...")
        
        # Index on ticker for filtering
        ticker_index = """
        CREATE INDEX IF NOT EXISTS idx_ohlcv_ticker 
        ON ohlcv (ticker, time DESC);
        """
        db.execute_query(ticker_index)
        
        # Index on time for time-based queries
        time_index = """
        CREATE INDEX IF NOT EXISTS idx_ohlcv_time 
        ON ohlcv (time DESC);
        """
        db.execute_query(time_index)
        
        print("✅ Indexes created successfully!")
        
        # Test the table structure
        print("\n📋 Table structure:")
        table_info = db.get_table_info('ohlcv')
        if table_info:
            for column in table_info:
                print(f"  - {column['column_name']}: {column['data_type']}")
        
        # Test with sample data
        print("\n🧪 Testing with sample data...")
        test_insert = """
        INSERT INTO ohlcv (time, ticker, open, high, low, close, volume)
        VALUES ('2025-08-25 09:31:00', 'AAPL', 182.3, 182.5, 182.1, 182.4, 1200)
        ON CONFLICT (time, ticker) DO NOTHING;
        """
        
        db.execute_query(test_insert)
        print("✅ Sample data inserted successfully!")
        
        # Test the 5-minute aggregation query
        print("\n📈 Testing 5-minute aggregation query...")
        test_query = """
        SELECT time_bucket('5 minutes', time) AS bucket,
               ticker,
               FIRST(open, time) AS open,
               MAX(high) AS high,
               MIN(low) AS low,
               LAST(close, time) AS close,
               SUM(volume) AS volume
        FROM ohlcv
        WHERE ticker = 'AAPL'
          AND time > NOW() - INTERVAL '1 day'
        GROUP BY bucket, ticker
        ORDER BY bucket;
        """
        
        result = db.execute_query(test_query)
        if result:
            print("✅ Aggregation query working!")
            print(f"📊 Found {len(result)} aggregated records")
            for row in result:
                print(f"  {row['bucket']} - {row['ticker']}: O:{row['open']} H:{row['high']} L:{row['low']} C:{row['close']} V:{row['volume']}")
        else:
            print("ℹ️  No data found for the test query (expected for new table)")
        
        print("\n🎉 OHLCV table setup completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False
    
    finally:
        db.disconnect()

def show_table_info():
    """Show information about the created tables"""
    db = get_db_connection()
    
    if db.connect():
        print("\n📊 Database Tables:")
        tables = db.list_tables()
        if tables:
            for table in tables:
                print(f"  - {table['table_name']}")
        
        print("\n📋 OHLCV Table Structure:")
        table_info = db.get_table_info('ohlcv')
        if table_info:
            for column in table_info:
                print(f"  - {column['column_name']}: {column['data_type']}")
        
        db.disconnect()

if __name__ == "__main__":
    print("🚀 Setting up OHLCV tables and hypertables...")
    print("=" * 60)
    
    success = create_ohlcv_tables()
    
    if success:
        show_table_info()
        print("\n✅ Setup completed! You can now:")
        print("  - Insert 1-minute OHLCV data")
        print("  - Query aggregated time buckets (5m, 15m, 1h, etc.)")
        print("  - Use TimescaleDB's time-series optimizations")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
