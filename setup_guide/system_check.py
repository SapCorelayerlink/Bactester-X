#!/usr/bin/env python3
"""
System Status Check
Checks the overall health and status of the Bactester system.
"""

import sys
import os
import platform
import psutil
import subprocess
from datetime import datetime

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def check_python_version():
    """Check Python version"""
    print("🐍 Python Environment")
    print("-" * 30)
    
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    print(f"Platform: {platform.platform()}")
    print(f"Architecture: {platform.architecture()[0]}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✅ Python version is compatible")
        return True
    else:
        print("❌ Python 3.8+ required")
        return False

def check_system_resources():
    """Check system resources"""
    print("\n💻 System Resources")
    print("-" * 30)
    
    # Memory
    memory = psutil.virtual_memory()
    print(f"RAM Total: {memory.total / (1024**3):.1f} GB")
    print(f"RAM Available: {memory.available / (1024**3):.1f} GB")
    print(f"RAM Usage: {memory.percent:.1f}%")
    
    # Disk
    disk = psutil.disk_usage('.')
    print(f"Disk Total: {disk.total / (1024**3):.1f} GB")
    print(f"Disk Free: {disk.free / (1024**3):.1f} GB")
    print(f"Disk Usage: {disk.percent:.1f}%")
    
    # CPU
    cpu_count = psutil.cpu_count()
    cpu_percent = psutil.cpu_percent(interval=1)
    print(f"CPU Cores: {cpu_count}")
    print(f"CPU Usage: {cpu_percent:.1f}%")
    
    # Check if resources are sufficient
    memory_ok = memory.available > 2 * (1024**3)  # 2GB available
    disk_ok = disk.free > 1 * (1024**3)  # 1GB free
    cpu_ok = cpu_count >= 2
    
    if memory_ok and disk_ok and cpu_ok:
        print("✅ System resources are sufficient")
        return True
    else:
        print("⚠️ System resources may be limited")
        return False

def check_network_connectivity():
    """Check network connectivity"""
    print("\n🌐 Network Connectivity")
    print("-" * 30)
    
    # Test basic internet connectivity
    try:
        import urllib.request
        urllib.request.urlopen('http://www.google.com', timeout=5)
        print("✅ Internet connectivity: OK")
        internet_ok = True
    except:
        print("❌ Internet connectivity: FAILED")
        internet_ok = False
    
    # Test database connectivity
    try:
        import config
        print(f"✅ Database host: {config.PG_HOST}")
        db_ok = True
    except:
        print("❌ Database configuration: FAILED")
        db_ok = False
    
    return internet_ok and db_ok

def check_python_packages():
    """Check required Python packages"""
    print("\n📦 Python Packages")
    print("-" * 30)
    
    required_packages = [
        'pandas', 'numpy', 'ib_insync', 'fastapi', 
        'sqlalchemy', 'psycopg2', 'matplotlib', 'python-dotenv'
    ]
    
    missing_packages = []
    installed_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            installed_packages.append(package)
            print(f"✅ {package}")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} (MISSING)")
    
    if not missing_packages:
        print("✅ All required packages are installed")
        return True
    else:
        print(f"⚠️ Missing packages: {', '.join(missing_packages)}")
        return False

def check_project_structure():
    """Check project file structure"""
    print("\n📁 Project Structure")
    print("-" * 30)
    
    required_files = [
        'config.py',
        'requirements.txt',
        'paper_trader.py',
        'data/timescaledb_data.py',
        'api/main.py',
        'strategies/intraday_orb_vwap_strategy.py',
        'brokers/paper_broker.py'
    ]
    
    missing_files = []
    existing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            existing_files.append(file_path)
            print(f"✅ {file_path}")
        else:
            missing_files.append(file_path)
            print(f"❌ {file_path} (MISSING)")
    
    if not missing_files:
        print("✅ All required files are present")
        return True
    else:
        print(f"⚠️ Missing files: {len(missing_files)}")
        return False

def check_database_connection():
    """Check database connection"""
    print("\n🗄️ Database Connection")
    print("-" * 30)
    
    try:
        from data.timescaledb_data import TimescaleDBDataProvider
        data_provider = TimescaleDBDataProvider()
        
        # Test basic connection
        summary = data_provider.get_data_summary()
        if summary:
            print("✅ Database connection: OK")
            print(f"   Records: {summary['total_records']:,}")
            print(f"   Symbols: {len(summary['symbols'])}")
            return True
        else:
            print("⚠️ Database connection: NO DATA")
            return False
            
    except Exception as e:
        print(f"❌ Database connection: FAILED - {e}")
        return False

def check_strategy_execution():
    """Check if strategies can be executed"""
    print("\n📊 Strategy Execution")
    print("-" * 30)
    
    try:
        # Test strategy import
        from strategies.intraday_orb_vwap_strategy import IntradayORBVWAPStrategy
        print("✅ Strategy import: OK")
        
        # Test strategy instantiation
        strategy = IntradayORBVWAPStrategy()
        print("✅ Strategy instantiation: OK")
        
        return True
        
    except Exception as e:
        print(f"❌ Strategy execution: FAILED - {e}")
        return False

def main():
    """Run all system checks"""
    print("🔍 Bactester System Status Check")
    print("=" * 50)
    print(f"Checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    checks = [
        ("Python Environment", check_python_version),
        ("System Resources", check_system_resources),
        ("Network Connectivity", check_network_connectivity),
        ("Python Packages", check_python_packages),
        ("Project Structure", check_project_structure),
        ("Database Connection", check_database_connection),
        ("Strategy Execution", check_strategy_execution)
    ]
    
    results = []
    
    for check_name, check_func in checks:
        print(f"\n{'='*50}")
        print(f"🔍 Checking: {check_name}")
        print(f"{'='*50}")
        
        try:
            result = check_func()
            results.append((check_name, result))
            
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"\n📊 {check_name}: {status}")
            
        except Exception as e:
            results.append((check_name, False))
            print(f"\n❌ {check_name}: FAILED with exception")
            print(f"Error: {e}")
    
    # Summary
    print(f"\n{'='*50}")
    print("📊 SYSTEM STATUS SUMMARY")
    print(f"{'='*50}")
    
    passed = 0
    total = len(results)
    
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{check_name:<20} {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 SYSTEM IS HEALTHY! Ready for trading.")
        print("\n🚀 Recommended next steps:")
        print("   1. Run comprehensive tests: python setup_guide/run_all_tests.py")
        print("   2. Test strategy: python strategies/intraday_orb_vwap_strategy.py --symbol SPY --days 30")
        print("   3. Start backend: python -m api.main")
        return True
    elif passed >= total * 0.8:
        print("⚠️ SYSTEM HAS MINOR ISSUES. Most functionality should work.")
        print("\n🔧 Recommended fixes:")
        print("   1. Install missing packages: pip install -r requirements.txt")
        print("   2. Check network connection")
        print("   3. Verify database credentials")
        return False
    else:
        print("❌ SYSTEM HAS MAJOR ISSUES. Please fix before proceeding.")
        print("\n🔧 Critical fixes needed:")
        print("   1. Check Python version (3.8+ required)")
        print("   2. Install all dependencies")
        print("   3. Verify project structure")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
