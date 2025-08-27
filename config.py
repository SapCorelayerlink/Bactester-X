import os
from typing import Dict, Any

# Paper Trading Configuration
PAPER_MODE = os.getenv("PAPER_MODE", "True").lower() == "true"
PAPER_STARTING_CASH = float(os.getenv("PAPER_STARTING_CASH", "100000"))

# TimescaleDB Configuration
PG_HOST = os.getenv("PG_HOST", "jqls0duk6w.q1pp1hc6b9.tsdb.cloud.timescale.com")
PG_PORT = os.getenv("PG_PORT", "34698")
PG_DB = os.getenv("PG_DB", "tsdb")
PG_USER = os.getenv("PG_USER", "tsdbadmin")
PG_PASS = os.getenv("PG_PASS", "ur1lzasbpv78ponh")
PG_SSLMODE = os.getenv("PG_SSLMODE", "require")

# Database Configuration (for backward compatibility)
DB_CONFIG = {
    "host": PG_HOST,
    "port": PG_PORT,
    "database": PG_DB,
    "user": PG_USER,
    "password": PG_PASS,
    "sslmode": PG_SSLMODE
}

# WebSocket Configuration
WEBSOCKET_HOST = os.getenv("WEBSOCKET_HOST", "localhost")
WEBSOCKET_PORT = int(os.getenv("WEBSOCKET_PORT", "8765"))

# Trading Configuration
DEFAULT_COMMISSION = float(os.getenv("DEFAULT_COMMISSION", "0.0"))
DEFAULT_SLIPPAGE = float(os.getenv("DEFAULT_SLIPPAGE", "0.0"))

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "paper_trader.log")

def get_config() -> Dict[str, Any]:
    """Get all configuration as a dictionary."""
    return {
        "paper_mode": PAPER_MODE,
        "paper_starting_cash": PAPER_STARTING_CASH,
        "db_config": DB_CONFIG,
        "websocket_host": WEBSOCKET_HOST,
        "websocket_port": WEBSOCKET_PORT,
        "default_commission": DEFAULT_COMMISSION,
        "default_slippage": DEFAULT_SLIPPAGE,
        "log_level": LOG_LEVEL,
        "log_file": LOG_FILE
    }
