# Changelog

## 0.2.1 - 2027-01-02

- Reject non-finite inputs (NaN and infinity) instead of returning
  meaningless yields and multiples.
- Reject duplicate years in a historical band, in both the Python API and
  the CSV loader, so one year cannot be counted twice.
- Reject unrecognised `include` values in the band CSV instead of silently
  treating a typo as `yes`.

## 0.2.0 - 2026-12-26

- Add a worked Microsoft example with dated inputs and sources.
- Add an optional `include` CSV column so distorted years can stay visible
  without entering band statistics.

## 0.1.0 - 2026-12-26

- Initial public alpha.
- Earnings yield and Treasury-yield spread.
- Free-cash-flow yield and cash conversion.
- Historical yearly multiple band from CSV.
- Command-line interface with text and JSON output.
