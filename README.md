# Three Rulers

Three Rulers is a small, dependency-free Python tool for transparent
public-company valuation arithmetic. It answers three narrow questions from
inputs you supply:

1. **Earnings ruler:** What is the earnings yield, and how does it compare
   with the 10-year Treasury yield?
2. **Cash ruler:** What is the free-cash-flow yield, and how much reported EPS
   is backed by free cash flow per share?
3. **Band ruler:** Where does the current earnings multiple sit inside a
   historical yearly high/low multiple band?

It does not fetch prices, scrape filings, rank stocks, forecast earnings, or
recommend trades. Keeping inputs explicit makes the source, date, and
accounting basis auditable.

## Install

Install from source:

```bash
git clone https://github.com/Lingmushezhang/three-rulers.git
cd three-rulers
python -m pip install -e .
```

## Command line

Yields are decimals: `0.05` means 5%.

```bash
three-rulers \
  --price 120 \
  --eps-ttm 6 \
  --treasury-yield 0.045 \
  --fcf-per-share 5.10 \
  --band-csv examples/sample-band.csv
```

Add `--json` for machine-readable output.

## Historical band CSV

```csv
year,high_price,low_price,eps,note
2024,124,90,5.00,reported TTM EPS at year end
2025,138,102,5.40,reported TTM EPS at year end
```

For each usable year:

- high multiple = high price / EPS
- low multiple = low price / EPS

Years with zero or negative EPS are counted but excluded from multiple
statistics. Add an optional `include` column and set it to `no` for a distorted
year that should remain visible in the file but stay out of the band. Each year
may appear only once, `include` accepts only `yes` or `no` (plus `true`/`false`
and `1`/`0`), and non-finite numbers such as NaN or infinity are rejected
rather than turned into meaningless yields. The note
column is the right place to explain distorted years, stock splits, one-off
gains, or a different EPS basis.

See [examples/microsoft.md](examples/microsoft.md) for a worked real-company
example with dated inputs and sources.

## Python API

```python
from three_rulers import YearBand, analyze

report = analyze(
    price=120,
    eps_ttm=6,
    treasury_yield=0.045,
    fcf_per_share=5.10,
    years=[YearBand(2025, high_price=138, low_price=102, eps=5.40)],
)

print(report.earnings_yield)
print(report.fcf_yield)
print(report.band.current_percentile)
```

## Method notes

- Use trailing twelve-month EPS for the current multiple. Guidance and analyst
  consensus can be run as separate, clearly labelled scenarios.
- Use split-adjusted prices and a consistent EPS basis across years.
- Free cash flow definitions differ. Record whether stock-based compensation,
  leases, maintenance capital expenditure, or other items were included.
- A low multiple can reflect a cyclical earnings peak. A high multiple can
  reflect temporarily depressed earnings. The band is context, not a verdict.

## Status

Version 0.2.1 is an alpha release. Issues and pull requests are welcome,
especially reproducible calculation cases and documentation improvements.

## License

MIT. See [LICENSE](LICENSE).

This project is for research and education. It is not investment advice.
