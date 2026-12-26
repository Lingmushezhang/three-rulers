"""Command-line interface for Three Rulers."""

from __future__ import annotations

import argparse
import json
import sys

from .core import analyze, load_year_bands


def _percent(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.2f}%"


def _number(value: float | None, suffix: str = "") -> str:
    return "n/a" if value is None else f"{value:.2f}{suffix}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="three-rulers",
        description="Transparent valuation arithmetic from inputs you supply.",
    )
    parser.add_argument("--price", type=float, required=True, help="current price")
    parser.add_argument(
        "--eps-ttm", type=float, required=True, help="trailing twelve-month EPS"
    )
    parser.add_argument(
        "--treasury-yield",
        type=float,
        help="10-year Treasury yield as a decimal, for example 0.05 for 5%%",
    )
    parser.add_argument(
        "--fcf-per-share", type=float, help="trailing free cash flow per share"
    )
    parser.add_argument(
        "--band-csv",
        help="CSV with year, high_price, low_price, eps and optional note",
    )
    parser.add_argument("--json", action="store_true", help="print JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        years = load_year_bands(args.band_csv) if args.band_csv else []
        report = analyze(
            price=args.price,
            eps_ttm=args.eps_ttm,
            treasury_yield=args.treasury_yield,
            fcf_per_share=args.fcf_per_share,
            years=years,
        )
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
        return 0

    print("Three Rulers")
    print(f"Price: {_number(report.price)}")
    print(f"EPS (TTM): {_number(report.eps_ttm)}")
    print(f"P/E: {_number(report.pe_ratio, 'x')}")
    print(f"Earnings yield: {_percent(report.earnings_yield)}")
    print(f"Treasury yield: {_percent(report.treasury_yield)}")
    print(f"Earnings-yield spread: {_percent(report.earnings_yield_spread)}")
    print(
        "Price where earnings yield equals Treasury yield: "
        f"{_number(report.price_at_treasury_yield)}"
    )
    print(f"Free-cash-flow yield: {_percent(report.fcf_yield)}")
    print(f"Cash conversion (FCF/share / EPS): {_percent(report.cash_conversion)}")
    if report.band.years:
        print(
            "Historical band: "
            f"{_number(report.band.lowest_multiple, 'x')} to "
            f"{_number(report.band.highest_multiple, 'x')} "
            f"across {report.band.usable_years} usable years"
        )
        print(
            "Current multiple percentile in band endpoints: "
            f"{_percent(report.band.current_percentile)}"
        )
    print("Arithmetic only. This is not investment advice.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
