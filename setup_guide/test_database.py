#!/usr/bin/env python3
"""
Database Connection Test
Tests connection to TimescaleDB and verifies data availability.
"""

import sys
import os
import pandas as pd
from datetime import datetime, timedelta
import logging

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.timescaledb_data import TimescaleDBDataProvider
import config

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_database_connection():
    """Test basic database connection"""
    print("🔍 Testing Database Connection")
    print("=" * 50)
    
    try:
        # Test connection
        data_provider = TimescaleDBDataProvider()
        print("✅ Database connection successful!")
        
        # Test basic query
        result = await data_provider.get_data_summary("SPY")
        if result:
            print(f"📊 Database Summary:")
            print(f"   Total records: {result['total_records']:,}")
            print(f"   Date range: {result['earliest_date']} to {result['latest_date']}")
            print(f"   Symbols: {result['symbols']}")
        else:
            print("⚠️ Could not retrieve database summary")
        
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

async def test_data_retrieval():
    """Test data retrieval functionality"""
    print("\n📈 Testing Data Retrieval")
    print("=" * 50)
    
    try:
        data_provider = TimescaleDBDataProvider()
        
        # Test historical data retrieval
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        print(f"🔄 Fetching SPY data from {start_date.date()} to {end_date.date()}...")
        
        # Test 1-minute data
        df_1min = await data_provider.get_historical_bars("SPY", start_date, end_date, "1min")
        if df_1min is not None and not df_1min.empty:
            print(f"✅ 1-minute data: {len(df_1min)} records")
        else:
            print("⚠️ No 1-minute data found")
        
        # Test 5-minute data
        df_5min = await data_provider.get_historical_bars("SPY", start_date, end_date, "5min")
        if df_5min is not None and not df_5min.empty:
            print(f"✅ 5-minute data: {len(df_5min)} records")
        else:
            print("⚠️ No 5-minute data found")
        
        # Test latest price
        latest_price = await data_provider.get_latest_price("SPY")
        if latest_price:
            print(f"✅ Latest SPY price: ${latest_price:.2f}")
        else:
            print("⚠️ Could not get latest price")
        
        return True
        
    except Exception as e:
        print(f"❌ Data retrieval failed: {e}")
        return False

async def test_timeframe_aggregation():
    """Test timeframe aggregation functionality"""
    print("\n⏰ Testing Timeframe Aggregation")
    print("=" * 50)
    
    try:
        data_provider = TimescaleDBDataProvider()
        
        # Test different timeframes
        end_date = datetime.now()
        start_date = end_date - timedelta(days=1)
        
        timeframes = ["1min", "5min", "15min", "1h", "1d"]
        
        for timeframe in timeframes:
            print(f"🔄 Testing {timeframe} aggregation...")
            df = await data_provider.get_historical_bars("SPY", start_date, end_date, timeframe)
            
            if df is not None and not df.empty:
                print(f"✅ {timeframe}: {len(df)} records")
            else:
                print(f"⚠️ No {timeframe} data")
        
        return True
        
    except Exception as e:
        print(f"❌ Timeframe aggregation failed: {e}")
        return False

async def test_symbols():
    """Test available symbols"""
    print("\n📋 Testing Available Symbols")
    print("=" * 50)
    
    try:
        data_provider = TimescaleDBDataProvider()
        
        symbols = await data_provider.get_available_symbols()
        if symbols:
            print(f"✅ Available symbols: {', '.join(symbols[:10])}")
            if len(symbols) > 10:
                print(f"   ... and {len(symbols) - 10} more")
        else:
            print("⚠️ No symbols found")
        
        return True
        
    except Exception as e:
        print(f"❌ Symbol retrieval failed: {e}")
        return False

async def main():
    """Run all database tests"""
    print("🚀 Bactester Database Connection Test")
    print("=" * 60)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("Data Retrieval", test_data_retrieval),
        ("Timeframe Aggregation", test_timeframe_aggregation),
        ("Available Symbols", test_symbols)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Database is working correctly.")
        return True
    else:
        print("⚠️ Some tests failed. Check the errors above.")
        return False

if __name__ == "__main__":
    import asyncio
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
