from __future__ import annotations

import argparse
from datetime import datetime

from .analyzer import Analysis, StockDataError, analyze, download_prices


MONTHS = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


def parse_datetime(value: str) -> datetime:
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d %H:%M")
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "usa el formato AAAA-MM-DD HH:MM, por ejemplo 2026-08-11 10:00"
        ) from exc


def format_analysis(result: Analysis) -> str:
    end = result.movements[-1].timestamp
    timezone = str(result.start.tzinfo) if result.start.tzinfo else "hora local"
    heading = (
        f"{MONTHS[result.start.month - 1].capitalize()} {result.start.day} "
        f"({result.start:%H:%M}-{end:%H:%M}, {timezone}) - {result.symbol}"
    )
    lines = [heading, f"Cierre de la vela inicial: {result.initial_price:.2f}", ""]
    lines.extend(
        f"{movement.minutes} minutos despues: {movement.percent:+.2f}%"
        for movement in result.movements
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calcula el cambio de una accion 30, 60, 90 y 120 minutos despues."
    )
    parser.add_argument("--symbol", help="Simbolo de Yahoo Finance, por ejemplo AAPL")
    parser.add_argument("--time", type=parse_datetime, help="AAAA-MM-DD HH:MM")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    symbol = args.symbol or input("Simbolo de la accion (ej. AAPL): ").strip()
    requested = args.time
    if requested is None:
        try:
            requested = parse_datetime(input("Fecha y hora (AAAA-MM-DD HH:MM): "))
        except argparse.ArgumentTypeError as exc:
            print(f"Error: {exc}")
            return 2

    try:
        prices = download_prices(symbol, requested)
        print("\n" + format_analysis(analyze(symbol, requested, prices)))
    except StockDataError as exc:
        print(f"Error: {exc}")
        return 1
    except Exception as exc:
        # yfinance puede propagar distintos errores de red; la CLI mantiene un mensaje breve.
        print(f"Error al consultar Yahoo Finance: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
