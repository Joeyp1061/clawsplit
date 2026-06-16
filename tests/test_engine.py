from decimal import Decimal

import pytest

from clawsplit import Expense, Ledger, equal_split, settle


def test_equal_split_remainder_goes_to_payer() -> None:
    shares = equal_split("20.00", ["Reza", "Sahira", "Ohid"], "Reza")

    assert shares == {
        "Reza": Decimal("6.66"),
        "Sahira": Decimal("6.67"),
        "Ohid": Decimal("6.67"),
    }
    assert sum(shares.values(), Decimal("0.00")) == Decimal("20.00")


def test_ledger_balances_net_to_zero() -> None:
    ledger = Ledger(participants=["Reza", "Sahira", "Ohid"])
    ledger.add(
        Expense(
            date="2026-06-22",
            merchant="Dinner",
            payer="Reza",
            total=Decimal("90.00"),
            shares=equal_split("90.00", ["Reza", "Sahira", "Ohid"], "Reza"),
        )
    )

    assert ledger.balances() == {
        "Reza": Decimal("60.00"),
        "Sahira": Decimal("-30.00"),
        "Ohid": Decimal("-30.00"),
    }
    ledger.verify()


def test_settlement_uses_minimum_transfers() -> None:
    transfers = settle(
        {
            "Reza": Decimal("60.00"),
            "Sahira": Decimal("-30.00"),
            "Ohid": Decimal("-30.00"),
        }
    )

    assert [(t.sender, t.receiver, t.amount) for t in transfers] == [
        ("Sahira", "Reza", Decimal("30.00")),
        ("Ohid", "Reza", Decimal("30.00")),
    ]


def test_invalid_expense_rejects_bad_shares() -> None:
    with pytest.raises(ValueError):
        Expense(
            date="2026-06-22",
            merchant="Bad Receipt",
            payer="Reza",
            total=Decimal("10.00"),
            shares={"Reza": Decimal("5.00"), "Sahira": Decimal("4.00")},
        )
