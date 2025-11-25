#!/usr/bin/env python3
"""
RICK Charter Enforcement Module - INSTITUTIONAL GRADE
Immutable trading constants aligned with docs/CHARTER.md
PIN: 841921 | Generated: 2025-09-26 | Institutional Upgrade: 2025-10-29
"""

from __future__ import annotations

import logging  # kept for compatibility hooks
from datetime import timedelta
from enum import Enum
from typing import Dict, Optional, Tuple


class TimeFrame(Enum):
    """Allowed trading timeframes."""

    M15 = "M15"
    M30 = "M30"
    H1 = "H1"


class RejectedTimeFrame(Enum):
    """Explicitly rejected / disallowed timeframes."""

    M1 = "M1"
    M5 = "M5"


class RickCharter:
    """INSTITUTIONAL RICK Charter - canonical root version.

    This is intentionally kept in sync with the institutional charter used by
    OANDA and rick_clean_live. It defines CHARTER_PIN and all institutional
    constraints.
    """

    PIN: int = 841921
    CHARTER_PIN: str = str(PIN)

    CHARTER_VERSION: str = "3.0_INSTITUTIONAL_2025_10_29"

    MIN_PROFIT_USD: float = 100.0
    MIN_NOTIONAL_USD: float = 15_000.0
    MIN_RISK_REWARD_RATIO: float = 3.2
    MAX_HOLD_DURATION_HOURS: float = 6.0
    MAX_MARGIN_UTILIZATION_PCT: float = 0.35
    MAX_CONCURRENT_POSITIONS: int = 3
    DAILY_LOSS_BREAKER_PCT: float = -5.0

    MAX_PLACEMENT_LATENCY_MS: int = 300
    MAX_HOLD_DURATION = timedelta(hours=MAX_HOLD_DURATION_HOURS)

    MAJOR_PAIRS_MIN_UNITS: int = 15_000
    OTHER_FX_MIN_UNITS: int = 15_000
    MIN_MARGIN_USD: float = 500.0

    MAJOR_PAIRS = {
        "EUR_USD",
        "GBP_USD",
        "USD_JPY",
        "USD_CHF",
        "USD_CAD",
        "AUD_USD",
        "NZD_USD",
    }

    MAX_PORTFOLIO_EXPOSURE_PCT: float = 0.80
    CORRELATION_CAP_PCT: float = 0.70

    CRYPTO_HIVE_CONSENSUS_MIN: float = 0.90
    CRYPTO_CONFLUENCE_MIN: int = 4
    CRYPTO_TRADING_START_HOUR: int = 8
    CRYPTO_TRADING_END_HOUR: int = 16
    CRYPTO_TRADING_WEEKDAYS_ONLY: bool = True

    CRYPTO_VOLATILITY_SCALE_LOW: float = 0.5
    CRYPTO_VOLATILITY_SCALE_MID: float = 1.0
    CRYPTO_VOLATILITY_SCALE_HIGH: float = 1.5

    HIVE_CONSENSUS_MIN_FX: float = 0.65
    ML_WEIGHTED_TALLY_MIN: float = 0.75
    SMART_LOGIC_FILTERS_REQUIRED: int = 5

    OCO_MANDATORY: bool = True
    ALLOW_NAKED_POSITIONS: bool = False

    DEFAULT_MIN_STOP_PIPS: float = 5.0
    STOP_BUFFER_MULTIPLIER: float = 2.0
    MIN_STOP_BUFFER_PIPS: float = 3.0

    JPY_PIP_VALUE: float = 0.01
    STANDARD_PIP_VALUE: float = 0.0001

    DAILY_INCOME_TARGET_USD: float = 600.0
    MONTHLY_INCOME_TARGET_USD: float = 12_600.0
    ANNUAL_INCOME_TARGET_USD: float = 151_200.0
    DAILY_RISK_PER_TRADE: float = 0.02

    MAX_DAILY_TRADES: int = 20
    ALLOWED_TIMEFRAMES = [TimeFrame.M15, TimeFrame.M30, TimeFrame.H1]

    @classmethod
    def validate_position_size(
        cls,
        symbol: str,
        units: int,
        notional_usd: float = 0.0,
        margin_usd: float = 0.0,
    ) -> Tuple[bool, str]:
        min_units = cls.MAJOR_PAIRS_MIN_UNITS if symbol in cls.MAJOR_PAIRS else cls.OTHER_FX_MIN_UNITS
        if units >= min_units:
            return True, f"OK — {units:,} ≥ {min_units:,} units"
        return False, f"Below Charter unit floor — {units:,} < {min_units:,} units"

    @classmethod
    def validate_pin(cls, pin: int) -> bool:
        return str(pin) == cls.CHARTER_PIN

    @classmethod
    def validate_institutional_compliance(cls, trade_request: Dict) -> Tuple[bool, str]:
        symbol = trade_request.get("symbol", "")
        units = abs(trade_request.get("units", 0))
        notional_usd = float(trade_request.get("notional_usd", 0.0))
        margin_usd = float(trade_request.get("margin_usd", 0.0))
        risk_reward = float(trade_request.get("risk_reward_ratio", 0.0))

        if notional_usd < cls.MIN_NOTIONAL_USD:
            return (
                False,
                f"🚫 Blocked {symbol} — Notional ${notional_usd:,.0f} "
                f"below Charter minimum ${cls.MIN_NOTIONAL_USD:,.0f} → CANCELLED",
            )

        if margin_usd < cls.MIN_MARGIN_USD:
            return (
                False,
                f"🚫 Blocked {symbol} — Margin ${margin_usd:.0f} "
                f"below Charter minimum ${cls.MIN_MARGIN_USD:.0f} → CANCELLED",
            )

        min_units = cls.MAJOR_PAIRS_MIN_UNITS if symbol in cls.MAJOR_PAIRS else cls.OTHER_FX_MIN_UNITS
        if units < min_units:
            return (
                False,
                f"🚫 Blocked {symbol} — Units {units:,} below Charter minimum "
                f"{min_units:,} → CANCELLED",
            )

        if risk_reward < cls.MIN_RISK_REWARD_RATIO:
            return (
                False,
                f"🚫 Blocked {symbol} — Risk-reward {risk_reward:.1f} below "
                f"Charter minimum {cls.MIN_RISK_REWARD_RATIO:.1f} → CANCELLED",
            )

        return True, "✅ Institutional Charter compliance verified"

    @classmethod
    def calculate_institutional_stop_distance(
        cls,
        symbol: str,
        entry_price: float,
        broker_min_distance: Optional[float] = None,
    ) -> Dict[str, float]:
        is_jpy = "JPY" in symbol
        pip_value = cls.JPY_PIP_VALUE if is_jpy else cls.STANDARD_PIP_VALUE

        broker_min_pips = float(broker_min_distance) if broker_min_distance is not None else cls.DEFAULT_MIN_STOP_PIPS
        buffer_pips = max(cls.STOP_BUFFER_MULTIPLIER * broker_min_pips, cls.MIN_STOP_BUFFER_PIPS)

        required_distance_pips = broker_min_pips + buffer_pips
        required_distance_price = required_distance_pips * pip_value

        return {
            "broker_min_pips": broker_min_pips,
            "buffer_pips": buffer_pips,
            "required_distance_pips": required_distance_pips,
            "required_distance_price": required_distance_price,
            "pip_value": pip_value,
            "is_jpy": is_jpy,
            "institutional_grade": True,
        }

    @classmethod
    def calculate_institutional_oco_levels(
        cls,
        symbol: str,
        direction: str,
        entry_price: float,
        broker_min_distance: Optional[float] = None,
    ) -> Dict[str, float]:
        stop_info = cls.calculate_institutional_stop_distance(symbol, entry_price, broker_min_distance)
        required_distance = stop_info["required_distance_price"]

        side = direction.upper()
        if side in ("BUY", "LONG"):
            stop_loss = entry_price - required_distance
            take_profit = entry_price + (cls.MIN_RISK_REWARD_RATIO * required_distance)
        else:
            stop_loss = entry_price + required_distance
            take_profit = entry_price - (cls.MIN_RISK_REWARD_RATIO * required_distance)

        return {
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "risk_reward_ratio": cls.MIN_RISK_REWARD_RATIO,
            "stop_distance_info": stop_info,
            "institutional_compliance": True,
        }
    MONTHLY_INCOME_TARGET_USD = 12600.00

    ANNUAL_INCOME_TARGET_USD = 151200.00
