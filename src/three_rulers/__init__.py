"""Three Rulers: transparent valuation arithmetic for public-company research."""

from .core import BandStats, RulerReport, YearBand, analyze, load_year_bands

__all__ = ["BandStats", "RulerReport", "YearBand", "analyze", "load_year_bands"]
__version__ = "0.2.1"
