"""pytest tests for account.py. Run:  pytest -v"""
import pytest

from account import Account, AccountFrozen, InsufficientFunds, InvalidAmount, transfer


@pytest.fixture
def ann():
    return Account("Ann", 1000)


@pytest.fixture
def ben():
    return Account("Ben", 200)


def test_deposit_adds_to_balance(ann):
    # Arrange: the fixture gives a fresh account with 1000
    # Act
    ann.deposit(500)
    # Assert
    assert ann.balance == 1500


def test_withdraw_whole_balance_is_allowed(ann):
    ann.withdraw(1000)
    assert ann.balance == 0


def test_withdraw_too_much_raises_and_keeps_balance(ann):
    with pytest.raises(InsufficientFunds) as excinfo:
        ann.withdraw(1001)
    assert excinfo.value.amount == 1001
    assert ann.balance == 1000


@pytest.mark.parametrize("amount", [0, -50, "100", None])
def test_invalid_amounts_are_rejected(ann, amount):
    with pytest.raises(InvalidAmount):
        ann.deposit(amount)


def test_transfer_moves_money(ann, ben):
    transfer(ann, ben, 300)
    assert (ann.balance, ben.balance) == (700, 500)


def test_transfer_to_frozen_account_changes_nothing(ann, ben):
    ben.frozen = True
    with pytest.raises(AccountFrozen):
        transfer(ann, ben, 300)
    assert (ann.balance, ben.balance) == (1000, 200)
