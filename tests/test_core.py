import pytest

from three_rulers import YearBand, analyze, load_year_bands


def test_three_rulers() -> None:
    report = analyze(
        price=100,
        eps_ttm=5,
        treasury_yield=0.04,
        fcf_per_share=4,
        years=[
            YearBand(2024, high_price=120, low_price=80, eps=4),
            YearBand(2025, high_price=150, low_price=100, eps=5),
        ],
    )

    assert report.pe_ratio == 20
    assert report.earnings_yield == pytest.approx(0.05)
    assert report.earnings_yield_spread == pytest.approx(0.01)
    assert report.price_at_treasury_yield == pytest.approx(125)
    assert report.fcf_yield == pytest.approx(0.04)
    assert report.cash_conversion == pytest.approx(0.8)
    assert report.band.lowest_multiple == 20
    assert report.band.highest_multiple == 30
    assert report.band.current_percentile == pytest.approx(0.5)


def test_negative_eps_does_not_invent_a_multiple() -> None:
    report = analyze(price=100, eps_ttm=-2, treasury_yield=0.04)
    assert report.pe_ratio is None
    assert report.earnings_yield is None
    assert report.price_at_treasury_yield is None


def test_invalid_price_is_rejected() -> None:
    with pytest.raises(ValueError, match="price"):
        analyze(price=0, eps_ttm=5)


def test_distorted_year_can_stay_out_of_band() -> None:
    report = analyze(
        price=100,
        eps_ttm=5,
        years=[
            YearBand(2024, high_price=120, low_price=80, eps=4),
            YearBand(
                2025,
                high_price=500,
                low_price=400,
                eps=1,
                include_in_band=False,
            ),
        ],
    )
    assert report.band.years == 2
    assert report.band.usable_years == 1
    assert report.band.highest_multiple == 30


def test_load_year_bands(tmp_path) -> None:
    path = tmp_path / "band.csv"
    path.write_text(
        "year,high_price,low_price,eps,note\n2025,150,100,5,clean\n",
        encoding="utf-8",
    )
    rows = load_year_bands(path)
    assert rows[0].year == 2025
    assert rows[0].high_multiple == 30
    assert rows[0].note == "clean"


def test_non_finite_inputs_are_rejected() -> None:
    with pytest.raises(ValueError, match="price"):
        analyze(price=float("nan"), eps_ttm=5)
    with pytest.raises(ValueError, match="eps_ttm"):
        analyze(price=100, eps_ttm=float("inf"))
    with pytest.raises(ValueError, match="treasury_yield"):
        analyze(price=100, eps_ttm=5, treasury_yield=float("nan"))
    with pytest.raises(ValueError, match="fcf_per_share"):
        analyze(price=100, eps_ttm=5, fcf_per_share=float("-inf"))
    with pytest.raises(ValueError, match="eps for 2025"):
        analyze(
            price=100,
            eps_ttm=5,
            years=[YearBand(2025, high_price=150, low_price=100, eps=float("nan"))],
        )


def test_duplicate_band_year_is_rejected() -> None:
    with pytest.raises(ValueError, match="duplicate year"):
        analyze(
            price=100,
            eps_ttm=5,
            years=[
                YearBand(2025, high_price=150, low_price=100, eps=5),
                YearBand(2025, high_price=160, low_price=110, eps=5),
            ],
        )


def test_load_year_bands_rejects_duplicate_year(tmp_path) -> None:
    path = tmp_path / "band.csv"
    path.write_text(
        "year,high_price,low_price,eps\n"
        "2025,150,100,5\n"
        "2025,160,110,5\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate year 2025 at line 3"):
        load_year_bands(path)


def test_load_year_bands_rejects_unknown_include_value(tmp_path) -> None:
    path = tmp_path / "band.csv"
    path.write_text(
        "year,high_price,low_price,eps,include\n2025,150,100,5,maybe\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="invalid include value at line 2"):
        load_year_bands(path)
