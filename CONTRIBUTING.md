# Contributing

Thanks for helping improve Three Rulers.

## Before opening an issue

- For a calculation question, include the exact inputs, expected result, actual
  result, and the formula you used.
- Do not include brokerage credentials, private portfolio data, or paid data
  that cannot be redistributed.
- Label sample company data with its source and date.

## Development

```bash
python -m pip install -e .
python -m pip install pytest
python -m pytest
```

Keep the core dependency-free. New calculations need tests and a short method
note in the README. The project intentionally avoids buy/sell labels and
return forecasts.
