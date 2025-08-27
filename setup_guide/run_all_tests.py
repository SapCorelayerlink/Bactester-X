#!/usr/bin/env python3
"""
Comprehensive Test Runner
Runs all tests to verify the Bactester system is working correctly.
"""

import sys
import os
import subprocess
import time
from datetime import datetime

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n🔄 {description}")
    print("-" * 50)
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ SUCCESS")
            if result.stdout:
                print("Output:", result.stdout.strip())
            return True
        else:
            print("❌ FAILED")
            if result.stderr:
                print("Error:", result.stderr.strip())
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ TIMEOUT - Command took too long")
        return False
    except Exception as e:
        print(f"❌ ERROR - {e}")
        return False

def test_python_imports():
    """Test Python package imports"""
    print("🐍 Testing Python Package Imports")
    print("=" * 50)
    
    packages = [
        ("pandas", "Data manipulation"),
        ("numpy", "Numerical computing"),
        ("ib_insync", "IBKR integration"),
        ("fastapi", "Web framework"),
        ("sqlalchemy", "Database ORM"),
        ("psycopg2", "PostgreSQL driver"),
        ("matplotlib", "Plotting"),
        ("python-dotenv", "Environment variables")
    ]
    
    results = []
    
    for package, description in packages:
        try:
            __import__(package)
            print(f"✅ {package:<15} - {description}")
            results.append(True)
        except ImportError:
            print(f"❌ {package:<15} - {description} (MISSING)")
            results.append(False)
    
    return all(results)

def test_database():
    """Test database connection"""
    return run_command(
        "python setup_guide/test_database.py",
        "Testing Database Connection"
    )

def test_strategy():
    """Test strategy execution"""
    return run_command(
        "python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 7",
        "Testing Strategy Backtesting"
    )

def test_api_imports():
    """Test API imports"""
    return run_command(
        "python -c \"from api.main import app; print('✅ API imports successful')\"",
        "Testing API Imports"
    )

def test_config():
    """Test configuration loading"""
    return run_command(
        "python -c \"import config; print(f'✅ Config loaded: {config.PG_HOST}')\"",
        "Testing Configuration"
    )

def test_ibkr_imports():
    """Test IBKR imports"""
    return run_command(
        "python -c \"from ibkr.test_connection import IBKRConnectionTest; print('✅ IBKR imports successful')\"",
        "Testing IBKR Imports"
    )

def main():
    """Run all tests"""
    print("🚀 Bactester Comprehensive Test Suite")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Python Package Imports", test_python_imports),
        ("Configuration Loading", test_config),
        ("Database Connection", test_database),
        ("Strategy Backtesting", test_strategy),
        ("API Imports", test_api_imports),
        ("IBKR Imports", test_ibkr_imports)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"🧪 Running: {test_name}")
        print(f"{'='*60}")
        
        start_time = time.time()
        try:
            result = test_func()
            end_time = time.time()
            duration = end_time - start_time
            
            results.append((test_name, result, duration))
            
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"\n📊 {test_name}: {status} ({duration:.2f}s)")
            
        except Exception as e:
            end_time = time.time()
            duration = end_time - start_time
            results.append((test_name, False, duration))
            print(f"\n❌ {test_name}: FAILED with exception ({duration:.2f}s)")
            print(f"Error: {e}")
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 FINAL TEST RESULTS")
    print(f"{'='*60}")
    
    passed = 0
    total = len(results)
    
    for test_name, result, duration in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status:<8} ({duration:.2f}s)")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Your Bactester system is ready to use.")
        print("\n🚀 Next steps:")
        print("   1. Start the backend: python -m api.main")
        print("   2. Run a strategy: python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30")
        print("   3. Start paper trading: python paper_trader.py")
        return True
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
        print("\n🔧 Troubleshooting:")
        print("   1. Install missing packages: pip install -r requirements.txt")
        print("   2. Check database connection: python setup_guide/test_database.py")
        print("   3. Verify configuration: python -c \"import config; print(config.PG_HOST)\"")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
