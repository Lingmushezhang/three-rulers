"""Core calculations.

The library deliberately stops at arithmetic. It does not fetch market data,
rank securities, or tell anyone what to buy or sell. Every input is supplied by
the caller so the source, date, and accounting basis stay visible.
"""

from __future__ import annotations

import csv
import math
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class YearBand:
    """One year of price and trailing earnings-per-share inputs."""

    year: int
    high_price: float
    low_price: float
    eps: float
    note: str = ""
    include_in_band: bool = True

    @property
    def high_multiple(self) -> float | None:
        return self.high_price / self.eps if self.eps > 0 else None

    @property
    def low_multiple(self) -> float | None:
        return self.low_price / self.eps if self.eps > 0 else None


@dataclass(frozen=True)
class BandStats:
    years: int
    usable_years: int
    lowest_multiple: float | None
    highest_multiple: float | None
    median_low_multiple: float | None
    median_high_multiple: float | None
    current_percentile: float | None


@dataclass(frozen=True)
class RulerReport:
    price: float
    eps_ttm: float
    pe_ratio: float | None
    earnings_yield: float | None
    treasury_yield: float | None
    earnings_yield_spread: float | None
    price_at_treasury_yield: float | None
    fcf_per_share: float | None
    fcf_yield: float | None
    cash_conversion: float | None
    band: BandStats

    def to_dict(self) -> dict:
        return asdict(self)


def _validate_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")


def _validate_positive(name: str, value: float) -> None:
    _validate_finite(name, value)
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")


def _percentile(values: list[float], current: float) -> float | None:
    if not values:
        return None
    below_or_equal = sum(value <= current for value in values)
    return below_or_equal / len(values)


def analyze(
    *,
    price: float,
    eps_ttm: float,
    treasury_yield: float | None = None,
    fcf_per_share: float | None = None,
    years: Iterable[YearBand] = (),
) -> RulerReport:
    """Calculate the three rulers from caller-supplied inputs.

    Yields are decimals: pass 0.05 for 5%, not 5.
    """

    _validate_positive("price", price)
    _validate_finite("eps_ttm", eps_ttm)
    if treasury_yield is not None:
        _validate_finite("treasury_yield", treasury_yield)
        if treasury_yield < 0:
            raise ValueError("treasury_yield cannot be negative")
    if fcf_per_share is not None:
        _validate_finite("fcf_per_share", fcf_per_share)

    year_list = list(years)
    seen_years: set[int] = set()
    for item in year_list:
        if item.year in seen_years:
            raise ValueError(f"duplicate year in band: {item.year}")
        seen_years.add(item.year)
        _validate_positive(f"high_price for {item.year}", item.high_price)
        _validate_positive(f"low_price for {item.year}", item.low_price)
        _validate_finite(f"eps for {item.year}", item.eps)
        if item.low_price > item.high_price:
            raise ValueError(f"low_price cannot exceed high_price for {item.year}")

    pe_ratio = price / eps_ttm if eps_ttm > 0 else None
    earnings_yield = eps_ttm / price if eps_ttm > 0 else None
    spread = (
        earnings_yield - treasury_yield
        if earnings_yield is not None and treasury_yield is not None
        else None
    )
    price_at_treasury = (
        eps_ttm / treasury_yield
        if eps_ttm > 0 and treasury_yield is not None and treasury_yield > 0
        else None
    )
    fcf_yield = fcf_per_share / price if fcf_per_share is not None else None
    cash_conversion = (
        fcf_per_share / eps_ttm
        if fcf_per_share is not None and eps_ttm > 0
        else None
    )

    low_multiples = [
        value
        for item in year_list
        if item.include_in_band and (value := item.low_multiple) is not None
    ]
    high_multiples = [
        value
        for item in year_list
        if item.include_in_band and (value := item.high_multiple) is not None
    ]
    all_multiples = low_multiples + high_multiples
    band = BandStats(
        years=len(year_list),
        usable_years=len(low_multiples),
        lowest_multiple=min(low_multiples) if low_multiples else None,
        highest_multiple=max(high_multiples) if high_multiples else None,
        median_low_multiple=statistics.median(low_multiples) if low_multiples else None,
        median_high_multiple=(
            statistics.median(high_multiples) if high_multiples else None
        ),
        current_percentile=(
            _percentile(all_multiples, pe_ratio) if pe_ratio is not None else None
        ),
    )

    return RulerReport(
        price=price,
        eps_ttm=eps_ttm,
        pe_ratio=pe_ratio,
        earnings_yield=earnings_yield,
        treasury_yield=treasury_yield,
        earnings_yield_spread=spread,
        price_at_treasury_yield=price_at_treasury,
        fcf_per_share=fcf_per_share,
        fcf_yield=fcf_yield,
        cash_conversion=cash_conversion,
        band=band,
    )


def load_year_bands(path: str | Path) -> list[YearBand]:
    """Load yearly bands from CSV.

    Required columns: year, high_price, low_price, eps.
    Optional columns: include (yes/no) and note. Set include to no for a
    distorted year that should stay visible in the file but stay out of the
    band statistics.
    """

    rows: list[YearBand] = []
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"year", "high_price", "low_price", "eps"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(
                "CSV must contain year, high_price, low_price, and eps columns"
            )
        seen_years: set[int] = set()
        for line_number, row in enumerate(reader, start=2):
            include_raw = (row.get("include") or "").strip().lower()
            if include_raw in {"", "yes", "true", "1"}:
                include_in_band = True
            elif include_raw in {"no", "false", "0"}:
                include_in_band = False
            else:
                raise ValueError(
                    f"invalid include value at line {line_number}: "
                    f"{include_raw!r} (expected yes or no)"
                )
            try:
                band = YearBand(
                    year=int(row["year"]),
                    high_price=float(row["high_price"]),
                    low_price=float(row["low_price"]),
                    eps=float(row["eps"]),
                    note=(row.get("note") or "").strip(),
                    include_in_band=include_in_band,
                )
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid CSV row at line {line_number}") from exc
            if band.year in seen_years:
                raise ValueError(
                    f"duplicate year {band.year} at line {line_number}"
                )
            seen_years.add(band.year)
            rows.append(band)
    return sorted(rows, key=lambda item: item.year)
