from decimal import Decimal

import pytest

from clawsplit import Expense, Ledger, equal_split, settle


def test_equal_split_remainder_goes_to_payer() -> None:
    shares = equal_split("20.00", ["Alex", "Priya", "Marco"], "Alex")

    assert shares == {
        "Alex": Decimal("6.66"),
        "Priya": Decimal("6.67"),
        "Marco": Decimal("6.67"),
    }
    assert sum(shares.values(), Decimal("0.00")) == Decimal("20.00")


def test_ledger_balances_net_to_zero() -> None:
    ledger = Ledger(participants=["Alex", "Priya", "Marco"])
    ledger.add(
        Expense(
            date="2026-06-22",
            merchant="Dinner",
            payer="Alex",
            total=Decimal("90.00"),
            shares=equal_split("90.00", ["Alex", "Priya", "Marco"], "Alex"),
        )
    )

    assert ledger.balances() == {
        "Alex": Decimal("60.00"),
        "Priya": Decimal("-30.00"),
        "Marco": Decimal("-30.00"),
    }
    ledger.verify()


def test_settlement_uses_minimum_transfers() -> None:
    transfers = settle(
        {
            "Alex": Decimal("60.00"),
            "Priya": Decimal("-30.00"),
            "Marco": Decimal("-30.00"),
        }
    )

    assert [(t.sender, t.receiver, t.amount) for t in transfers] == [
        ("Priya", "Alex", Decimal("30.00")),
        ("Marco", "Alex", Decimal("30.00")),
    ]


def test_invalid_expense_rejects_bad_shares() -> None:
    with pytest.raises(ValueError):
        Expense(
            date="2026-06-22",
            merchant="Bad Receipt",
            payer="Alex",
            total=Decimal("10.00"),
            shares={"Alex": Decimal("5.00"), "Priya": Decimal("4.00")},
        )
