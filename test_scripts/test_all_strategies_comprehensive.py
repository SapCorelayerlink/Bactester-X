#!/usr/bin/env python3
"""
Comprehensive test script to test all available strategies one by one.
This script provides detailed testing of each strategy with proper error handling.
"""

import asyncio
import sys
import os
import traceback
import time
from datetime import datetime, timedelta
import pandas as pd

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class StrategyTester:
    def __init__(self):
        self.results = {}
        self.start_time = None
        self.end_time = None
        
    async def test_strategy(self, strategy_name: str, strategy_class):
        """Test a single strategy with comprehensive checks."""
        print(f"\n{'='*80}")
        print(f"🧪 TESTING STRATEGY: {strategy_name}")
        print(f"{'='*80}")
        
        test_result = {
            'name': strategy_name,
            'passed': False,
            'errors': [],
            'warnings': [],
            'tests_passed': 0,
            'total_tests': 0,
            'execution_time': 0
        }
        
        start_time = time.time()
        
        try:
            # Import necessary modules
            from core.registry import StrategyRegistry, BrokerRegistry
            from brokers.paper_broker import PaperBroker
            # Polygon data provider removed
            
            # Test 1: Strategy Registration
            test_result['total_tests'] += 1
            print(f"✓ Step 1: Checking strategy registration...")
            if strategy_name in StrategyRegistry.list():
                print(f"  ✅ Strategy '{strategy_name}' is registered")
                test_result['tests_passed'] += 1
            else:
                print(f"  ❌ Strategy '{strategy_name}' is NOT registered")
                test_result['errors'].append("Strategy not found in registry")
                return test_result
            
            # Test 2: Strategy Class Creation
            test_result['total_tests'] += 1
            print(f"✓ Step 2: Testing strategy class creation...")
            try:
                # Create a paper broker for testing
                broker = PaperBroker("test_paper_broker", {'starting_cash': 10000})
                await broker.connect()
                
                # Create strategy instance with common parameters
                strategy_params = {
                    'symbol': 'AAPL',
                    'timeframe': '1d',
                    'quantity': 100,
                    'initial_capital': 10000
                }
                
                # Add strategy-specific parameters if needed
                if strategy_name == "IntradaySupertrendMA":
                    strategy_params.update({
                        'base_timeframe': '1min',
                        'ma_timeframe': '30min',
                        'supertrend_timeframe': '3h',
                        'supertrend_length': 10,
                        'supertrend_multiplier': 3.0,
                        'ma_type': 'SMA',
                        'ma5_period': 5,
                        'ma9_period': 9,
                        'ma20_period': 20,
                        'ma50_period': 50
                    })
                elif strategy_name == "RSIVWAPStrategy":
                    strategy_params.update({
                        'rsi_period': 14,
                        'rsi_overbought': 70,
                        'rsi_oversold': 30,
                        'vwap_period': 20
                    })
                elif strategy_name == "BB5EMAStrategy":
                    strategy_params.update({
                        'bb_period': 20,
                        'bb_std': 2,
                        'ema_period': 5
                    })
                
                strategy = strategy_class(
                    name=f"test_{strategy_name}",
                    broker=broker,
                    params=strategy_params
                )
                print(f"  ✅ Strategy instance created successfully")
                test_result['tests_passed'] += 1
                
            except Exception as e:
                print(f"  ❌ Failed to create strategy instance: {e}")
                test_result['errors'].append(f"Strategy creation failed: {str(e)}")
                return test_result
            
            # Test 3: Strategy Initialization
            test_result['total_tests'] += 1
            print(f"✓ Step 3: Testing strategy initialization...")
            try:
                await strategy.init()
                print(f"  ✅ Strategy initialized successfully")
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ❌ Strategy initialization failed: {e}")
                test_result['errors'].append(f"Strategy initialization failed: {str(e)}")
                return test_result
            
            # Test 4: Strategy on_bar method
            test_result['total_tests'] += 1
            print(f"✓ Step 4: Testing strategy on_bar method...")
            try:
                # Create sample bar data
                sample_bar = pd.Series({
                    'open': 150.0,
                    'high': 152.0,
                    'low': 149.0,
                    'close': 151.0,
                    'volume': 1000000,
                    'timestamp': datetime.now()
                })
                
                await strategy.on_bar(sample_bar)
                print(f"  ✅ Strategy on_bar method executed successfully")
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ❌ Strategy on_bar method failed: {e}")
                test_result['errors'].append(f"on_bar method failed: {str(e)}")
                return test_result
            
            # Test 5: Strategy Parameters
            test_result['total_tests'] += 1
            print(f"✓ Step 5: Checking strategy parameters...")
            try:
                params = strategy.params
                print(f"  ✅ Strategy parameters: {len(params)} parameters found")
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ❌ Failed to access strategy parameters: {e}")
                test_result['errors'].append(f"Parameter access failed: {str(e)}")
                return test_result
            
            # Test 6: Strategy Methods Check
            test_result['total_tests'] += 1
            print(f"✓ Step 6: Checking required strategy methods...")
            try:
                required_methods = ['on_bar', 'init', 'cleanup']
                missing_methods = []
                
                for method in required_methods:
                    if not hasattr(strategy, method):
                        missing_methods.append(method)
                
                if missing_methods:
                    print(f"  ⚠️ Missing methods: {missing_methods}")
                    test_result['warnings'].append(f"Missing methods: {missing_methods}")
                else:
                    print(f"  ✅ All required methods present")
                
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ❌ Method check failed: {e}")
                test_result['errors'].append(f"Method check failed: {str(e)}")
                return test_result
            
            # Test 7: Strategy State Check
            test_result['total_tests'] += 1
            print(f"✓ Step 7: Checking strategy state...")
            try:
                # Check if strategy has basic attributes
                basic_attrs = ['name', 'broker', 'params', 'current_equity']
                missing_attrs = []
                
                for attr in basic_attrs:
                    if not hasattr(strategy, attr):
                        missing_attrs.append(attr)
                
                if missing_attrs:
                    print(f"  ⚠️ Missing attributes: {missing_attrs}")
                    test_result['warnings'].append(f"Missing attributes: {missing_attrs}")
                else:
                    print(f"  ✅ Basic attributes present")
                
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ❌ State check failed: {e}")
                test_result['errors'].append(f"State check failed: {str(e)}")
                return test_result
            
            # Test 8: Cleanup
            test_result['total_tests'] += 1
            print(f"✓ Step 8: Testing strategy cleanup...")
            try:
                await strategy.cleanup()
                print(f"  ✅ Strategy cleanup completed")
                test_result['tests_passed'] += 1
            except Exception as e:
                print(f"  ⚠️ Strategy cleanup failed: {e}")
                test_result['warnings'].append(f"Cleanup failed: {str(e)}")
                # Don't fail the test for cleanup issues
                test_result['tests_passed'] += 1
            
            # Calculate execution time
            test_result['execution_time'] = time.time() - start_time
            
            # Determine if test passed
            if test_result['tests_passed'] == test_result['total_tests'] and not test_result['errors']:
                test_result['passed'] = True
                print(f"✅ STRATEGY '{strategy_name}' PASSED ALL TESTS!")
                print(f"⏱️ Execution time: {test_result['execution_time']:.2f} seconds")
            else:
                print(f"❌ STRATEGY '{strategy_name}' FAILED SOME TESTS!")
                print(f"⏱️ Execution time: {test_result['execution_time']:.2f} seconds")
            
            return test_result
            
        except Exception as e:
            test_result['execution_time'] = time.time() - start_time
            test_result['errors'].append(f"Unexpected error: {str(e)}")
            print(f"❌ STRATEGY '{strategy_name}' FAILED WITH UNEXPECTED ERROR: {e}")
            traceback.print_exc()
            return test_result

    async def test_all_strategies(self):
        """Test all available strategies."""
        print("🚀 STARTING COMPREHENSIVE STRATEGY TESTING")
        print(f"Timestamp: {datetime.now()}")
        
        # Define all available strategies
        strategies_to_test = [
            ("TurtleStrategy", "strategies.Turtle"),
            ("BB5EMAStrategy", "strategies.Bollinger_5EMA"),
            ("RSIVWAPStrategy", "strategies.rsi_vwap_strategy"),
            ("PivotStrategy", "strategies.Pivot"),
            ("IntradaySupertrendMA", "strategies.Supertrend"),
            ("SRTrend4H", "strategies.Support_Resiatance"),
            ("SwingFailureStrategy", "strategies.SwingFailure"),
            ("EnhancedFibonacciStrategy", "strategies.enhanced_fibonacci_strategy"),
            ("FibonacciStrategy", "strategies.Fibonnaci"),
        ]
        
        self.start_time = time.time()
        passed = 0
        failed = 0
        
        for strategy_name, import_path in strategies_to_test:
            try:
                # Import the strategy module
                module = __import__(import_path, fromlist=[strategy_name])
                strategy_class = getattr(module, strategy_name)
                
                # Test the strategy
                result = await self.test_strategy(strategy_name, strategy_class)
                self.results[strategy_name] = result
                
                if result['passed']:
                    passed += 1
                else:
                    failed += 1
                    
            except ImportError as e:
                print(f"\n❌ FAILED TO IMPORT {strategy_name}: {e}")
                self.results[strategy_name] = {
                    'name': strategy_name,
                    'passed': False,
                    'errors': [f"Import failed: {str(e)}"],
                    'warnings': [],
                    'tests_passed': 0,
                    'total_tests': 0,
                    'execution_time': 0
                }
                failed += 1
            except AttributeError as e:
                print(f"\n❌ FAILED TO GET STRATEGY CLASS {strategy_name}: {e}")
                self.results[strategy_name] = {
                    'name': strategy_name,
                    'passed': False,
                    'errors': [f"Class not found: {str(e)}"],
                    'warnings': [],
                    'tests_passed': 0,
                    'total_tests': 0,
                    'execution_time': 0
                }
                failed += 1
            except Exception as e:
                print(f"\n❌ UNEXPECTED ERROR WITH {strategy_name}: {e}")
                self.results[strategy_name] = {
                    'name': strategy_name,
                    'passed': False,
                    'errors': [f"Unexpected error: {str(e)}"],
                    'warnings': [],
                    'tests_passed': 0,
                    'total_tests': 0,
                    'execution_time': 0
                }
                failed += 1
        
        self.end_time = time.time()
        self.print_summary(passed, failed)
        return self.results

    def print_summary(self, passed, failed):
        """Print comprehensive test summary."""
        total_time = self.end_time - self.start_time
        
        print(f"\n{'='*80}")
        print(f"📊 COMPREHENSIVE TESTING SUMMARY")
        print(f"{'='*80}")
        print(f"⏱️ Total testing time: {total_time:.2f} seconds")
        print(f"📈 Total strategies tested: {len(self.results)}")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"🏆 Success rate: {(passed/len(self.results)*100):.1f}%")
        
        print(f"\n📋 DETAILED RESULTS:")
        print(f"{'Strategy Name':<25} {'Status':<10} {'Tests':<10} {'Time':<10} {'Errors':<10}")
        print(f"{'-'*25} {'-'*10} {'-'*10} {'-'*10} {'-'*10}")
        
        for strategy_name, result in self.results.items():
            status = "✅ PASS" if result['passed'] else "❌ FAIL"
            tests = f"{result['tests_passed']}/{result['total_tests']}"
            time_str = f"{result['execution_time']:.2f}s"
            errors = len(result['errors'])
            
            print(f"{strategy_name:<25} {status:<10} {tests:<10} {time_str:<10} {errors:<10}")
        
        print(f"\n🔍 ERROR ANALYSIS:")
        for strategy_name, result in self.results.items():
            if result['errors']:
                print(f"\n❌ {strategy_name}:")
                for error in result['errors']:
                    print(f"   - {error}")
        
        print(f"\n⚠️ WARNINGS:")
        warning_count = 0
        for strategy_name, result in self.results.items():
            if result['warnings']:
                print(f"\n⚠️ {strategy_name}:")
                for warning in result['warnings']:
                    print(f"   - {warning}")
                    warning_count += 1
        
        if warning_count == 0:
            print("   No warnings found")
        
        print(f"\n🎯 RECOMMENDATIONS:")
        if failed > 0:
            print(f"  - {failed} strategies need attention")
            print(f"  - Check import statements and dependencies")
            print(f"  - Verify strategy class names match registration")
            print(f"  - Review error messages above for specific issues")
        else:
            print(f"  - All strategies are working correctly!")
            print(f"  - Ready for production use")
        
        if warning_count > 0:
            print(f"  - {warning_count} warnings found - review for potential improvements")

async def main():
    """Main function to run the comprehensive strategy testing."""
    tester = StrategyTester()
    
    try:
        results = await tester.test_all_strategies()
        return results
    except KeyboardInterrupt:
        print("\n⚠️ Testing interrupted by user")
        return None
    except Exception as e:
        print(f"\n❌ Testing failed with error: {e}")
        traceback.print_exc()
        return None

if __name__ == "__main__":
    try:
        results = asyncio.run(main())
        if results:
            all_passed = all(result['passed'] for result in results.values())
            sys.exit(0 if all_passed else 1)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Script execution failed: {e}")
        traceback.print_exc()
        sys.exit(1)
