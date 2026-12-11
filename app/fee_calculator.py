"""
Wiremit fee calculation.

Business rule:
- Charge 3% of the transfer amount.
- The minimum fee is USD 2.00.
- Return a Decimal rounded to two decimal places.

Use Decimal rather than float for reliable money calculations.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

MINIMUM_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")
CENT = Decimal("0.01")


def calculate_fee(amount):
    """
    Calculate the Wiremit transfer fee.

    Args:
        amount: A Decimal, integer, or decimal string representing USD.

    Returns:
        Decimal: The fee rounded to two decimal places.

    Raises:
        ValueError: If the amount is invalid or not positive.
        TypeError: If a float or boolean is supplied. Use Decimal or str.
    """

    # Reject floats: converting a binary float can preserve precision noise.
    if isinstance(amount, (float, bool)):
        raise TypeError("amount must be Decimal, int, or decimal string; do not use float")

    # Convert accepted inputs to Decimal safely.
    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("amount must be a valid number") from None

    # Reject NaN, infinity, zero and negative amounts.
    if not amount.is_finite() or amount <= 0:
        raise ValueError("amount must be a positive finite number")

    # Calculate 3% and round the fee to the nearest cent.
    percentage_fee = (amount * FEE_RATE).quantize(
        CENT,
        rounding=ROUND_HALF_UP
    )

    # Apply the minimum fee after rounding the percentage fee.
    return max(percentage_fee, MINIMUM_FEE)
