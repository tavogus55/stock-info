from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable

import pandas as pd


OFFSETS = (30, 60, 90, 120)


class StockDataError(RuntimeError):
    """Error entendible para el usuario al obtener o interpretar los datos."""


@dataclass(frozen=True)
class Movement:
    minutes: int
    timestamp: pd.Timestamp
    price: float
    percent: float


@dataclass(frozen=True)
class Analysis:
    symbol: str
    start: pd.Timestamp
    initial_price: float
    movements: tuple[Movement, ...]


def download_prices(symbol: str, requested: datetime) -> pd.Series:
    """Descarga los cierres de velas de 30 minutos para la fecha solicitada."""
    import yfinance as yf

    start = requested.date()
    end = start + timedelta(days=2)
    frame = yf.Ticker(symbol).history(
        start=start.isoformat(),
        end=end.isoformat(),
        interval="30m",
        auto_adjust=True,
        prepost=False,
        actions=False,
    )
    if frame is None or frame.empty or "Close" not in frame:
        raise StockDataError(
            "Yahoo Finance no devolvio datos. Revisa el simbolo, que la fecha sea "
            "un dia bursatil y que este dentro de los ultimos 60 dias."
        )
    return frame["Close"].dropna().astype(float)


def _requested_in_market_timezone(requested: datetime, prices: pd.Series) -> pd.Timestamp:
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise StockDataError("Los datos recibidos no tienen un indice temporal valido.")
    stamp = pd.Timestamp(requested)
    market_tz = prices.index.tz
    if market_tz is None:
        return stamp
    if stamp.tzinfo is None:
        return stamp.tz_localize(market_tz)
    return stamp.tz_convert(market_tz)


def _price_at_or_just_after(
    prices: pd.Series, target: pd.Timestamp, tolerance_minutes: int = 5
) -> tuple[pd.Timestamp, float]:
    candidates = prices.loc[prices.index >= target]
    if candidates.empty:
        raise StockDataError(f"No hay una cotizacion para {target:%H:%M}.")
    timestamp = candidates.index[0]
    if timestamp - target > pd.Timedelta(minutes=tolerance_minutes):
        raise StockDataError(
            f"No hay una cotizacion cerca de {target:%H:%M}; probablemente el mercado "
            "estaba cerrado o en pausa."
        )
    return timestamp, float(candidates.iloc[0])


def analyze(
    symbol: str,
    requested: datetime,
    prices: pd.Series,
    offsets: Iterable[int] = OFFSETS,
) -> Analysis:
    clean_symbol = symbol.strip().upper()
    if not clean_symbol:
        raise StockDataError("El simbolo no puede estar vacio.")
    if prices.empty:
        raise StockDataError("No hay cotizaciones para analizar.")

    start_target = _requested_in_market_timezone(requested, prices)
    ordered_prices = prices.sort_index()
    start, initial = _price_at_or_just_after(ordered_prices, start_target)
    movements = []
    previous_price = initial
    for minutes in offsets:
        timestamp, price = _price_at_or_just_after(
            ordered_prices, start_target + pd.Timedelta(minutes=minutes)
        )
        movements.append(
            Movement(minutes, timestamp, price, ((price / previous_price) - 1) * 100)
        )
        previous_price = price
    return Analysis(clean_symbol, start, initial, tuple(movements))
