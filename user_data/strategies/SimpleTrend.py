"""Beginner trend-following strategy. For learning; not a proven money-maker."""

import talib.abstract as ta
from pandas import DataFrame

from freqtrade.strategy import IStrategy


class SimpleTrend(IStrategy):
    """Buy when an uptrend starts, sell when it ends. Never bets on falling prices."""

    INTERFACE_VERSION = 3

    timeframe = "4h"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 400

    # Sell if a trade falls 8% below its buy price.
    stoploss = -0.08
    # No fixed profit target: 100 (= 10,000%) is effectively "never".
    minimal_roi = {"0": 100}

    @property
    def protections(self):
        return [
            # After selling a coin, wait 2 candles (8 hours) before buying it again.
            {"method": "CooldownPeriod", "stop_duration_candles": 2},
            # After 2 stop-losses within 2 days, stop buying for 2 days.
            {
                "method": "StoplossGuard",
                "lookback_period_candles": 12,
                "trade_limit": 2,
                "stop_duration_candles": 12,
                "only_per_pair": False,
            },
        ]

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["ema_slow"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["ema_trend"] = ta.EMA(dataframe, timeperiod=200)
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (dataframe["ema_fast"] > dataframe["ema_slow"])
            & (dataframe["close"] > dataframe["ema_trend"])
            & (dataframe["volume"] > 0),
            ["enter_long", "enter_tag"],
        ] = (1, "uptrend")
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[
            (dataframe["ema_fast"] < dataframe["ema_slow"]) & (dataframe["volume"] > 0),
            ["exit_long", "exit_tag"],
        ] = (1, "trend_ended")
        return dataframe
