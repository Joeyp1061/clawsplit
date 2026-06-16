from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_DOWN
from typing import Iterable

CENTS = Decimal("0.01")


def money(value: Decimal | int | str) -> Decimal:
    return Decimal(str(value)).quantize(CENTS)


@dataclass(frozen=True)
class Expense:
    date: str
    merchant: str
    payer: str
    total: Decimal
    shares: dict[str, Decimal]
    notes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "total", money(self.total))
        object.__setattr__(
            self,
            "shares",
            {person: money(amount) for person, amount in self.shares.items()},
        )
        if sum(self.shares.values(), Decimal("0.00")) != self.total:
            raise ValueError(
                f"shares for {self.merchant} sum to "
                f"{sum(self.shares.values(), Decimal('0.00'))}, not {self.total}"
            )
        if self.payer not in self.shares:
            raise ValueError(f"payer {self.payer!r} must appear in shares")


@dataclass
class Ledger:
    participants: list[str]
    expenses: list[Expense] = field(default_factory=list)

    def add(self, expense: Expense) -> None:
        unknown = set(expense.shares) | {expense.payer}
        unknown -= set(self.participants)
        if unknown:
            raise ValueError(f"unknown participant(s): {', '.join(sorted(unknown))}")
        self.expenses.append(expense)

    def balances(self) -> dict[str, Decimal]:
        balances = {person: Decimal("0.00") for person in self.participants}
        for expense in self.expenses:
            balances[expense.payer] += expense.total
            for person, share in expense.shares.items():
                balances[person] -= share
        return {person: money(amount) for person, amount in balances.items()}

    def verify(self) -> None:
        total = sum(self.balances().values(), Decimal("0.00"))
        if total != Decimal("0.00"):
            raise ValueError(f"ledger does not net to zero: {total}")


@dataclass(frozen=True)
class SettlementTransfer:
    sender: str
    receiver: str
    amount: Decimal


def equal_split(
    total: Decimal | int | str,
    participants: Iterable[str],
    payer: str,
) -> dict[str, Decimal]:
    people = list(participants)
    if payer not in people:
        raise ValueError("payer must be included in participants")
    if not people:
        raise ValueError("participants cannot be empty")

    total_money = money(total)
    base = (total_money / len(people)).quantize(CENTS, rounding=ROUND_DOWN)
    shares = {person: base for person in people}
    remainder = total_money - sum(shares.values(), Decimal("0.00"))
    for person in people:
        if remainder <= 0:
            break
        if person == payer:
            continue
        shares[person] = money(shares[person] + CENTS)
        remainder = money(remainder - CENTS)
    if remainder > 0:
        shares[payer] = money(shares[payer] + remainder)
    return shares


def settle(balances: dict[str, Decimal]) -> list[SettlementTransfer]:
    debtors = sorted(
        [(person, -money(amount)) for person, amount in balances.items() if amount < 0],
        key=lambda row: row[1],
        reverse=True,
    )
    creditors = sorted(
        [(person, money(amount)) for person, amount in balances.items() if amount > 0],
        key=lambda row: row[1],
        reverse=True,
    )

    transfers: list[SettlementTransfer] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, debt = debtors[i]
        creditor, credit = creditors[j]
        amount = money(min(debt, credit))
        if amount > 0:
            transfers.append(SettlementTransfer(debtor, creditor, amount))
        debtors[i] = (debtor, money(debt - amount))
        creditors[j] = (creditor, money(credit - amount))
        if debtors[i][1] == 0:
            i += 1
        if creditors[j][1] == 0:
            j += 1
    return transfers
