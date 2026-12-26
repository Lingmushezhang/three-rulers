# Worked example: Microsoft (MSFT)

This example uses dated public inputs so anyone can reproduce the arithmetic.
It is not a recommendation and it does not update itself.

## Inputs as of 2026-12-24

| Input | Value | Basis |
| --- | ---: | --- |
| Price | $466.63 | Close on 2026-12-24 |
| EPS, trailing twelve months | $19.16 | GAAP diluted EPS through the quarter ended 2026-09-30 |
| 10-year Treasury yield | 5.04% | Daily Treasury par yield on 2026-12-24 |
| Free cash flow, trailing twelve months | $59.957 billion | Operating cash flow $195.878 billion minus capital expenditures $135.921 billion |
| Diluted shares | 7.446 billion | Quarter ended 2026-09-30 |
| Free cash flow per share | $8.05 | $59.957 billion / 7.446 billion shares, rounded |

The historical file is [microsoft-band.csv](microsoft-band.csv). It pairs each
calendar year's high and low price with diluted EPS for the fiscal year ending
in that calendar year. That is a simplified annual band, not a daily
trailing-twelve-month band. The 2018 row stays in the file with
`include=no` because a one-time tax charge depressed EPS and would distort the
multiple range.

## Run it

```bash
three-rulers \
  --price 466.63 \
  --eps-ttm 19.16 \
  --treasury-yield 0.0504 \
  --fcf-per-share 8.05 \
  --band-csv examples/microsoft-band.csv
```

## Output

```text
Three Rulers
Price: 466.63
EPS (TTM): 19.16
P/E: 24.35x
Earnings yield: 4.11%
Treasury yield: 5.04%
Earnings-yield spread: -0.93%
Price where earnings yield equals Treasury yield: 380.16
Free-cash-flow yield: 1.73%
Cash conversion (FCF/share / EPS): 42.01%
Historical band: 19.06x to 43.44x across 9 usable years
Current multiple percentile in band endpoints: 33.33%
Arithmetic only. This is not investment advice.
```

## How to read the three rulers

1. **Earnings ruler:** A 4.11% earnings yield sits 0.93 percentage points below
   the 5.04% Treasury yield used here. The arithmetic parity price is $380.16.
2. **Cash ruler:** Free-cash-flow yield is 1.73%, and free cash flow per share
   covers 42.01% of trailing EPS. Heavy capital expenditure is the reason to
   investigate, not a conclusion by itself.
3. **Band ruler:** At 24.35x, the current multiple sits at the 33.33rd
   percentile of the included annual high/low endpoints. Because the band uses
   fiscal-year EPS, treat it as context rather than a precise daily valuation
   history.

## Sources

- Microsoft fiscal 2027 first-quarter results, quarter ended 2026-09-30:
  https://microsoft.com/en-us/investor/earnings/fy-2027-q1/press-release-webcast
- Microsoft Form 10-K filing index used for fiscal-year EPS history:
  https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/
- U.S. Treasury daily par yield curve rates:
  https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve%20&
- Microsoft historical prices:
  https://stockanalysis.com/stocks/msft/history/?period=daily&range=2025-10-01_2025-10-03
