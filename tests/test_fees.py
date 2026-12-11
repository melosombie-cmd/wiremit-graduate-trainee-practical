"""
Unit tests for the Wiremit fee calculator.

Run from the project root:
    python -m pytest -v

These tests cover the five examples in the practical and additional
boundary/error cases.
"""

from decimal import Decimal
import pytest

from app.fee_calculator import calculate_fee


@pytest.mark.parametrize(
    "amount, expected_fee",
    [
        ("10.00", "2.00"),
        ("50.00", "2.00"),
        ("66.67", "2.00"),
        ("100.00", "3.00"),
        ("1000.00", "30.00"),
    ],
)
def test_fee_matches_wiremit_examples(amount, expected_fee):
    # Verify every expected example supplied in the assessment.
    assert calculate_fee(amount) == Decimal(expected_fee)


def test_fee_uses_minimum_when_percentage_is_below_two_dollars():
    # 3% of $50 is $1.50, so the minimum fee must apply.
    assert calculate_fee("50.00") == Decimal("2.00")


def test_fee_uses_percentage_when_it_exceeds_minimum():
    # 3% of $100 is $3.00, which is above the minimum.
    assert calculate_fee("100.00") == Decimal("3.00")


def test_fee_rounds_to_two_decimal_places():
    # 3% of $100.20 is $3.006, which rounds half-up to $3.01.
    assert calculate_fee("100.20") == Decimal("3.01")


def test_fee_accepts_decimal_input():
    # Decimal is the preferred input type for monetary values.
    assert calculate_fee(Decimal("100.00")) == Decimal("3.00")


def test_fee_rejects_zero_and_negative_amounts():
    with pytest.raises(ValueError):
        calculate_fee("0.00")

    with pytest.raises(ValueError):
        calculate_fee("-10.00")


def test_fee_rejects_invalid_text():
    with pytest.raises(ValueError):
        calculate_fee("not-a-number")


def test_fee_rejects_float_input():
    # Callers should pass Decimal or a decimal string, not binary floats.
    with pytest.raises(TypeError):
        calculate_fee(100.00)
