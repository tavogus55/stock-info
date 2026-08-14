from datetime import datetime

import pandas as pd
import pytest

from stock_moves.analyzer import StockDataError, analyze
from stock_moves.cli import format_analysis


def sample_prices() -> pd.Series:
    index = pd.date_range(
        "2026-08-11 10:00", periods=5, freq="30min", tz="America/New_York"
    )
    values = [100.0, 99.86, 99.95986, 99.65998042, 99.41083046895]
    return pd.Series(values, index=index)


def test_calculates_each_change_from_previous_candle_close() -> None:
    result = analyze("aapl", datetime(2026, 8, 11, 10, 0), sample_prices())

    assert result.symbol == "AAPL"
    assert [round(item.percent, 2) for item in result.movements] == [
        -0.14, 0.10, -0.30, -0.25
    ]
    assert "120 minutos despues: -0.25%" in format_analysis(result)


def test_rejects_a_time_without_a_nearby_market_bar() -> None:
    with pytest.raises(StockDataError, match="mercado estaba cerrado"):
        analyze("AAPL", datetime(2026, 8, 11, 9, 0), sample_prices())
