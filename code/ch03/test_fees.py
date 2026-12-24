"""pytest tests for fees.py. Run:  pytest -v test_fees.py"""
import pytest

from fees import transfer_fee


@pytest.mark.parametrize(
    "amount, fee",
    [(500, 0), (10_000, 0), (20_000, 20), (100_000, 50)],
)
def test_fee_table(amount, fee):
    assert transfer_fee(amount) == fee


def test_negative_amount_is_rejected():
    with pytest.raises(ValueError):
        transfer_fee(-1)
