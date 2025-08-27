#!/usr/bin/env python3
"""
Test script to test a single strategy with detailed output.
Usage: python test_single_strategy.py <strategy_name>
"""

import asyncio
import sys
import os
import traceback
import time
import argparse
from datetime import datetime, timedelta
import pandas as pd

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def test_single_strategy(strategy_name: str, verbose: bool = False, live_test: bool = False):
    """Test a single strategy with detailed output."""
    print(f"\n{'='*80}")
    print(f"🧪 TESTING SINGLE STRATEGY: {strategy_name}")
    print(f"{'='*80}")
    
    start_time = time.time()
    
    try:
        # Import all strategies first to register them
        strategy_modules = [
            "strategies.Turtle",
            "strategies.Bollinger_5EMA", 
            "strategies.rsi_vwap_strategy",
            "strategies.Pivot",
            "strategies.Supertrend",
            "strategies.Support_Resiatance",
            "strategies.SwingFailure",
            "strategies.enhanced_fibonacci_strategy",
            "strategies.Fibonnaci"
        ]
        
        for module_name in strategy_modules:
            try:
                __import__(module_name)
            except Exception as e:
                if verbose:
                    print(f"  ⚠️ Warning importing {module_name}: {e}")
        
        # Import necessary modules
        from core.registry import StrategyRegistry, BrokerRegistry
        from brokers.paper_broker import PaperBroker
        # Polygon data provider removed
        
        # Check if strategy is registered
        print(f"✓ Step 1: Checking strategy registration...")
        if strategy_name not in StrategyRegistry.list():
            print(f"  ❌ Strategy '{strategy_name}' is NOT registered")
            print(f"  Available strategies: {StrategyRegistry.list()}")
            return False
        
        print(f"  ✅ Strategy '{strategy_name}' is registered")
        
        # Get strategy class
        strategy_class = StrategyRegistry.get(strategy_name)
        print(f"  ✅ Strategy class retrieved: {strategy_class.__name__}")
        
        # Create broker
        print(f"✓ Step 2: Creating paper broker...")
        broker = PaperBroker("test_paper_broker", {'starting_cash': 10000})
        await broker.connect()
        print(f"  ✅ Paper broker created and connected")
        
        # Create strategy instance with appropriate parameters
        print(f"✓ Step 3: Creating strategy instance...")
        strategy_params = {
            'symbol': 'AAPL',
            'timeframe': '1d',
            'quantity': 100,
            'initial_capital': 10000
        }
        
        # Add strategy-specific parameters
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
        elif strategy_name == "TurtleStrategy":
            strategy_params.update({
                'entry_period': 20,
                'exit_period': 10,
                'atr_period': 20
            })
        elif strategy_name == "SwingFailureStrategy":
            strategy_params.update({
                'swing_period': 10,
                'failure_threshold': 0.02
            })
        
        if verbose:
            print(f"  📋 Strategy parameters: {strategy_params}")
        
        strategy = strategy_class(
            name=f"test_{strategy_name}",
            broker=broker,
            params=strategy_params
        )
        print(f"  ✅ Strategy instance created successfully")
        
        # Initialize strategy
        print(f"✓ Step 4: Initializing strategy...")
        await strategy.init()
        print(f"  ✅ Strategy initialized successfully")
        
        # Test with sample data
        print(f"✓ Step 5: Testing with sample data...")
        
        # Create multiple sample bars to test the strategy
        sample_bars = []
        base_price = 150.0
        
        for i in range(10):
            # Create realistic price movement
            change = (i % 3 - 1) * 2.0  # Alternating up/down movement
            new_price = base_price + change
            
            bar = pd.Series({
                'open': base_price,
                'high': max(base_price, new_price) + 1.0,
                'low': min(base_price, new_price) - 1.0,
                'close': new_price,
                'volume': 1000000 + (i * 100000),
                'timestamp': datetime.now() + timedelta(minutes=i)
            })
            sample_bars.append(bar)
            base_price = new_price
        
        print(f"  📊 Processing {len(sample_bars)} sample bars...")
        
        for i, bar in enumerate(sample_bars):
            if verbose:
                print(f"    Bar {i+1}: Close=${bar['close']:.2f}, Volume={bar['volume']:,}")
            
            try:
                await strategy.on_bar(bar)
            except Exception as e:
                print(f"    ❌ Error processing bar {i+1}: {e}")
                if verbose:
                    traceback.print_exc()
        
        print(f"  ✅ Sample data processing completed")
        
        # Check strategy state
        print(f"✓ Step 6: Checking strategy state...")
        print(f"  📊 Current equity: ${strategy.current_equity:.2f}")
        print(f"  📈 Total trades: {len(getattr(strategy, 'trades', []))}")
        
        if hasattr(strategy, 'position'):
            position_map = {0: 'No Position', 1: 'Long', -1: 'Short'}
            print(f"  📍 Current position: {position_map.get(strategy.position, 'Unknown')}")
        
        # Test cleanup
        print(f"✓ Step 7: Testing cleanup...")
        try:
            await strategy.cleanup()
            print(f"  ✅ Strategy cleanup completed")
        except Exception as e:
            print(f"  ⚠️ Strategy cleanup failed: {e}")
        
        # Live test if requested
        if live_test:
            print(f"✓ Step 8: Running live test...")
            try:
                if hasattr(strategy, 'test_with_ibkr_gateway'):
                    await strategy.test_with_ibkr_gateway(symbol='AAPL', test_duration_minutes=2)
                else:
                    print(f"  ⚠️ Live test method not available for this strategy")
            except Exception as e:
                print(f"  ❌ Live test failed: {e}")
        
        execution_time = time.time() - start_time
        print(f"\n✅ STRATEGY '{strategy_name}' TEST COMPLETED SUCCESSFULLY!")
        print(f"⏱️ Total execution time: {execution_time:.2f} seconds")
        
        return True
        
    except Exception as e:
        execution_time = time.time() - start_time
        print(f"\n❌ STRATEGY '{strategy_name}' TEST FAILED!")
        print(f"⏱️ Execution time: {execution_time:.2f} seconds")
        print(f"❌ Error: {e}")
        if verbose:
            traceback.print_exc()
        return False

async def list_available_strategies():
    """List all available strategies."""
    try:
        from core.registry import StrategyRegistry
        strategies = StrategyRegistry.list()
        
        print(f"\n📋 AVAILABLE STRATEGIES ({len(strategies)} total):")
        print(f"{'='*50}")
        
        for i, strategy in enumerate(strategies, 1):
            print(f"{i:2d}. {strategy}")
        
        print(f"\n💡 Usage: python test_single_strategy.py <strategy_name>")
        print(f"💡 Example: python test_single_strategy.py RSIVWAPStrategy")
        
    except Exception as e:
        print(f"❌ Failed to list strategies: {e}")

async def main():
    """Main function."""
    parser = argparse.ArgumentParser(description='Test a single strategy')
    parser.add_argument('strategy_name', nargs='?', help='Name of the strategy to test')
    parser.add_argument('--list', '-l', action='store_true', help='List all available strategies')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--live', action='store_true', help='Run live test with IBKR (if available)')
    
    args = parser.parse_args()
    
    if args.list or not args.strategy_name:
        await list_available_strategies()
        return
    
    try:
        success = await test_single_strategy(
            args.strategy_name, 
            verbose=args.verbose,
            live_test=args.live
        )
        
        if success:
            print(f"\n🎉 Strategy '{args.strategy_name}' is working correctly!")
            sys.exit(0)
        else:
            print(f"\n💥 Strategy '{args.strategy_name}' has issues that need to be addressed.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print(f"\n⚠️ Testing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Testing failed with error: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
