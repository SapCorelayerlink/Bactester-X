# Intraday ORB + VWAP strategy backtester (Modified for TimescaleDB + 5min candles)
# See docstring and CLI help for details.
import argparse
import json
import asyncio
import sys
import os
from dataclasses import dataclass, asdict
from typing import Optional, List, Tuple, Dict
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import time, datetime, timedelta

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

@dataclass
class Params:
    session_start: str = "09:30"
    session_end: str = "16:00"
    or_end: str = "10:00"
    atr_len: int = 14
    atr_mult: float = 1.2
    rr: float = 2.0
    vwap_filter: bool = True
    max_trades_per_day: int = 1
    slip_bp: float = 1.0
    fee_per_trade: float = 0.0
    qty: float = 1.0
    risk_per_trade: float = 0.0

def parse_hhmm(s: str) -> time:
    hh, mm = map(int, s.split(":"))
    return time(hh, mm)

def within_session(ts: pd.Timestamp, start: time, end: time) -> bool:
    t = ts.tz_convert(None).time() if ts.tzinfo else ts.time()
    return (t >= start) and (t <= end)

def compute_vwap(df: pd.DataFrame) -> pd.Series:
    tp = (df["high"] + df["low"] + df["close"]) / 3.0
    pv = tp * df["volume"].clip(lower=0)
    cum_pv = pv.cumsum()
    cum_vol = df["volume"].clip(lower=0).cumsum().replace(0, np.nan)
    vwap = cum_pv / cum_vol
    return vwap.ffill().fillna(df["close"])

def compute_atr_intraday(df: pd.DataFrame, length: int) -> pd.Series:
    prev_close = df["close"].shift(1)
    tr = (df["high"] - df["low"]).abs()
    tr = pd.concat([tr, (df["high"] - prev_close).abs(), (df["low"] - prev_close).abs()], axis=1).max(axis=1)
    atr = tr.rolling(length, min_periods=1).mean()
    return atr

async def load_data_from_timescaledb(symbol: str, start_date: datetime, end_date: datetime, timeframe: str = "5min") -> pd.DataFrame:
    """Load data from TimescaleDB with specified timeframe"""
    try:
        from data.timescaledb_data import TimescaleDBDataProvider
        
        # Create data provider
        data_provider = TimescaleDBDataProvider()
        
        # Get historical data
        df = await data_provider.get_historical_bars(
            symbol=symbol,
            from_date=start_date,
            to_date=end_date,
            interval=timeframe
        )
        
        if df is None or df.empty:
            print(f"❌ No data found for {symbol} from {start_date} to {end_date}")
            return pd.DataFrame()
        
        # Reset index to get timestamp as column
        df = df.reset_index()
        df = df.rename(columns={'time': 'timestamp'})
        
        # Add symbol column
        df['symbol'] = symbol
        
        # Ensure proper column names
        column_mapping = {
            'Open': 'open', 'High': 'high', 'Low': 'low', 
            'Close': 'close', 'Volume': 'volume'
        }
        df.rename(columns=column_mapping, inplace=True)
        
        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        print(f"✅ Loaded {len(df)} {timeframe} bars for {symbol}")
        return df
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return pd.DataFrame()

def day_key(ts: pd.Timestamp) -> datetime.date:
    if ts.tzinfo:
        return ts.tz_convert(None).date()
    return ts.date()

def backtest(df: pd.DataFrame, params: Params) -> Tuple[pd.DataFrame, Dict]:
    session_start_t = parse_hhmm(params.session_start)
    session_end_t = parse_hhmm(params.session_end)
    or_end_t = parse_hhmm(params.or_end)
    trades = []
    equity = []
    eq = 0.0
    
    for sym, sdf in df.groupby("symbol", sort=False):
        sdf = sdf.copy()
        sdf["in_session"] = sdf["timestamp"].apply(lambda x: within_session(x, session_start_t, session_end_t))
        sdf = sdf[sdf["in_session"]].copy()
        if sdf.empty:
            continue
        sdf["day"] = sdf["timestamp"].apply(day_key)
        
        for d, ddf in sdf.groupby("day", sort=False):
            if ddf.empty:
                continue
            ddf = ddf.copy()
            ddf["vwap"] = compute_vwap(ddf)
            times = ddf["timestamp"].dt.time
            or_mask = (times >= session_start_t) & (times <= or_end_t)
            after_or_mask = times > or_end_t
            
            if or_mask.sum() == 0:
                continue
                
            or_high = ddf.loc[or_mask, "high"].max()
            or_low = ddf.loc[or_mask, "low"].min()
            ddf["atr"] = compute_atr_intraday(ddf, params.atr_len)
            post_or = ddf[after_or_mask]
            
            if post_or.empty:
                equity.append((ddf.iloc[-1]["timestamp"], eq))
                continue
                
            long_break = (post_or["high"] > or_high) & (not params.vwap_filter or (post_or["close"] > post_or["vwap"]))
            short_break = (post_or["low"] < or_low) & (not params.vwap_filter or (post_or["close"] < post_or["vwap"]))
            entries = []
            
            if long_break.any():
                t_long = post_or.index[long_break.argmax()]
                if long_break.loc[t_long]:
                    entries.append(("long", t_long))
            if short_break.any():
                t_short = post_or.index[short_break.argmax()]
                if short_break.loc[t_short]:
                    entries.append(("short", t_short))
                    
            if not entries:
                equity.append((ddf.iloc[-1]["timestamp"], eq))
                continue
                
            entries.sort(key=lambda x: x[1])
            side, idx = entries[0]
            row = ddf.loc[idx]
            next_pos = ddf.index.get_loc(idx) + 1
            
            if next_pos < len(ddf):
                entry_row = ddf.iloc[next_pos]
                entry_ts = entry_row["timestamp"]
                entry_price = float(entry_row["open"])
            else:
                entry_row = row
                entry_ts = row["timestamp"]
                entry_price = float(row["close"])
                
            atr = float(entry_row["atr"] if not np.isnan(entry_row["atr"]) else ddf["atr"].iloc[:next_pos].mean())
            if np.isnan(atr) or atr <= 0:
                atr = float((ddf["high"] - ddf["low"]).iloc[:next_pos].mean())
                
            stop_dist = params.atr_mult * atr
            
            if side == "long":
                stop_price = entry_price - stop_dist
                tp_price = entry_price + params.rr * stop_dist
            else:
                stop_price = entry_price + stop_dist
                tp_price = entry_price - params.rr * stop_dist
                
            qty = params.qty
            if qty == 0 and params.risk_per_trade > 0 and stop_dist > 0:
                qty = max(params.risk_per_trade / stop_dist, 0.0)
            qty = float(qty)
            
            exit_reason = "EOD"
            exit_price = float(ddf.iloc[-1]["close"])
            exit_ts = ddf.iloc[-1]["timestamp"]
            post_entry = ddf.iloc[next_pos:].copy()
            
            if not post_entry.empty:
                for _, r in post_entry.iterrows():
                    if side == "long":
                        if r["low"] <= stop_price:
                            exit_price = float(stop_price); exit_ts = r["timestamp"]; exit_reason = "STOP"; break
                        if r["high"] >= tp_price:
                            exit_price = float(tp_price); exit_ts = r["timestamp"]; exit_reason = "TP"; break
                    else:
                        if r["high"] >= stop_price:
                            exit_price = float(stop_price); exit_ts = r["timestamp"]; exit_reason = "STOP"; break
                        if r["low"] <= tp_price:
                            exit_price = float(tp_price); exit_ts = r["timestamp"]; exit_reason = "TP"; break
                            
            slip_mult = 1.0 + (params.slip_bp / 10000.0)
            if side == "long":
                entry_exec = entry_price * slip_mult
                exit_exec = exit_price / slip_mult
                pnl = (exit_exec - entry_exec) * qty
            else:
                entry_exec = entry_price / slip_mult
                exit_exec = exit_price * slip_mult
                pnl = (entry_exec - exit_exec) * qty
                
            pnl -= params.fee_per_trade
            eq += pnl
            equity.append((exit_ts, eq))
            
            trades.append({
                "symbol": sym,
                "day": d.isoformat(),
                "side": side,
                "entry_ts": entry_ts.isoformat(),
                "entry": round(entry_price, 6),
                "stop": round(stop_price, 6),
                "tp": round(tp_price, 6),
                "exit_ts": exit_ts.isoformat(),
                "exit": round(exit_price, 6),
                "exit_reason": exit_reason,
                "qty": qty,
                "pnl": round(pnl, 6),
            })
            
    trades_df = pd.DataFrame(trades)
    equity_df = pd.DataFrame(equity, columns=["timestamp", "equity"]).sort_values("timestamp")
    metrics = compute_metrics(trades_df, equity_df)
    return trades_df, metrics

def compute_drawdown(equity: pd.Series) -> Tuple[float, float]:
    roll_max = equity.cummax()
    dd = equity - roll_max
    if dd.empty:
        return 0.0, 0.0
    max_dd = dd.min()
    peak = roll_max.loc[dd.idxmin()]
    max_dd_pct = (max_dd / peak) if peak != 0 else 0.0
    return float(max_dd), float(max_dd_pct)

def compute_metrics(trades_df: pd.DataFrame, equity_df: pd.DataFrame) -> Dict:
    total_pnl = float(trades_df["pnl"].sum()) if not trades_df.empty else 0.0
    wins = int((trades_df["pnl"] > 0).sum()) if not trades_df.empty else 0
    losses = int((trades_df["pnl"] <= 0).sum()) if not trades_df.empty else 0
    win_rate = (wins / (wins + losses)) if (wins + losses) > 0 else 0.0
    avg_win = float(trades_df.loc[trades_df["pnl"] > 0, "pnl"].mean()) if wins > 0 else 0.0
    avg_loss = float(trades_df.loc[trades_df["pnl"] <= 0, "pnl"].mean()) if losses > 0 else 0.0
    
    if equity_df.empty:
        sharpe = 0.0
    else:
        eq = equity_df.set_index("timestamp")["equity"].sort_index()
        rets = eq.diff().dropna()
        if rets.std(ddof=1) > 0:
            sharpe = float((rets.mean() / rets.std(ddof=1)) * np.sqrt(252))
        else:
            sharpe = 0.0
            
    max_dd, max_dd_pct = compute_drawdown(equity_df["equity"]) if not equity_df.empty else (0.0, 0.0)
    
    return {
        "trades": int(len(trades_df)),
        "wins": wins,
        "losses": losses,
        "win_rate": round(win_rate, 4),
        "total_pnl": round(total_pnl, 2),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "sharpe_approx": round(sharpe, 3),
        "max_drawdown": round(max_dd, 2),
        "max_drawdown_pct": round(max_dd_pct * 100.0, 2),
    }

def summarize_metrics(metrics: Dict) -> str:
    lines = [
        f"Trades: {metrics['trades']} | Wins: {metrics['wins']} | Losses: {metrics['losses']} | Win Rate: {metrics['win_rate']*100:.1f}%",
        f"Total PnL: {metrics['total_pnl']:.2f} | Avg Win: {metrics['avg_win']:.2f} | Avg Loss: {metrics['avg_loss']:.2f}",
        f"Sharpe (approx): {metrics['sharpe_approx']:.3f} | Max DD: {metrics['max_drawdown']:.2f} ({metrics['max_drawdown_pct']:.2f}%)",
    ]
    return "\n".join(lines)

async def main():
    ap = argparse.ArgumentParser(description="Intraday ORB + VWAP Strategy Backtester (TimescaleDB + 5min)")
    ap.add_argument("--symbol", default="SPY", help="Symbol to backtest (default: SPY)")
    ap.add_argument("--timeframe", default="5min", help="Timeframe to use (default: 5min)")
    ap.add_argument("--days", type=int, default=30, help="Number of days to backtest (default: 30)")
    ap.add_argument("--output", default="", help="Optional path to save trades CSV")
    ap.add_argument("--metrics", default="", help="Optional path to save metrics JSON")
    ap.add_argument("--session", default="09:30-16:00", help="Session HH:MM-HH:MM (default 09:30-16:00)")
    ap.add_argument("--or-end", default="10:00", help="Opening range end HH:MM (default 10:00)")
    ap.add_argument("--atr-len", type=int, default=14)
    ap.add_argument("--atr-mult", type=float, default=1.2)
    ap.add_argument("--rr", type=float, default=2.0)
    ap.add_argument("--no-vwap-filter", action="store_true", help="Disable VWAP filter")
    ap.add_argument("--qty", type=float, default=1.0)
    ap.add_argument("--risk-per-trade", type=float, default=0.0)
    ap.add_argument("--slip-bp", type=float, default=1.0)
    ap.add_argument("--fee", type=float, default=0.0)
    args = ap.parse_args()

    sess = args.session.split("-")
    assert len(sess) == 2, "Invalid --session format; expected HH:MM-HH:MM"

    p = Params(
        session_start=sess[0],
        session_end=sess[1],
        or_end=args.or_end,
        atr_len=args.atr_len,
        atr_mult=args.atr_mult,
        rr=args.rr,
        vwap_filter=not args.no_vwap_filter,
        qty=args.qty,
        risk_per_trade=args.risk_per_trade,
        slip_bp=args.slip_bp,
        fee_per_trade=args.fee,
    )

    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=args.days)
    
    print(f"🔄 Loading {args.timeframe} data for {args.symbol} from {start_date.date()} to {end_date.date()}...")
    
    # Load data from TimescaleDB
    df = await load_data_from_timescaledb(
        symbol=args.symbol,
        start_date=start_date,
        end_date=end_date,
        timeframe=args.timeframe
    )
    
    if df.empty:
        print("❌ No data available for backtesting")
        return

    print(f"📊 Running backtest on {len(df)} bars...")
    trades_df, metrics = backtest(df, p)

    print("\n" + "="*50)
    print("=== Intraday ORB + VWAP Strategy (5min) ===")
    print("="*50)
    print(f"Symbol: {args.symbol}")
    print(f"Timeframe: {args.timeframe}")
    print(f"Date Range: {start_date.date()} to {end_date.date()}")
    print(f"Params: {asdict(p)}")
    print("-"*50)
    print(summarize_metrics(metrics))
    print("="*50)

    if args.output:
        out_path = Path(args.output)
        trades_df.to_csv(out_path, index=False)
        print(f"💾 Saved trades to: {out_path.resolve()}")

    if args.metrics:
        met_path = Path(args.metrics)
        with open(met_path, "w") as f:
            json.dump(metrics, f, indent=2)
        print(f"💾 Saved metrics to: {met_path.resolve()}")

if __name__ == "__main__":
    asyncio.run(main())
