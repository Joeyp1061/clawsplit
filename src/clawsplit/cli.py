from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path

from .engine import Expense, Ledger, equal_split, settle


def load_ledger(path: Path) -> Ledger:
    data = json.loads(path.read_text(encoding="utf-8"))
    ledger = Ledger(participants=data["participants"])
    for item in data.get("expenses", []):
        ledger.add(
            Expense(
                date=item["date"],
                merchant=item["merchant"],
                payer=item["payer"],
                total=Decimal(str(item["total"])),
                shares={
                    person: Decimal(str(amount))
                    for person, amount in item["shares"].items()
                },
                notes=item.get("notes", ""),
            )
        )
    ledger.verify()
    return ledger


def run_demo() -> None:
    participants = ["Reza", "Sahira", "Ohid", "Farah"]
    ledger = Ledger(participants=participants)
    ledger.add(
        Expense(
            date="2026-06-22",
            merchant="Stadium Tacos",
            payer="Reza",
            total=Decimal("86.40"),
            shares={
                "Reza": Decimal("31.20"),
                "Sahira": Decimal("18.40"),
                "Ohid": Decimal("18.40"),
                "Farah": Decimal("18.40"),
            },
            notes="Food split four ways; Reza covered extra drink.",
        )
    )
    ledger.add(
        Expense(
            date="2026-06-22",
            merchant="Uber",
            payer="Sahira",
            total=Decimal("38.40"),
            shares=equal_split("38.40", ["Reza", "Sahira", "Farah"], "Sahira"),
            notes="Ohid excluded.",
        )
    )
    print_balances(ledger)
    print_settlement(ledger)


def print_balances(ledger: Ledger) -> None:
    print("Running balances:")
    for person, amount in ledger.balances().items():
        if amount < 0:
            formatted = f"-${abs(amount)}"
        elif amount > 0:
            formatted = f"+${amount}"
        else:
            formatted = "$0.00"
        print(f"- {person}: {formatted}")


def print_settlement(ledger: Ledger) -> None:
    transfers = settle(ledger.balances())
    print("\nSettlement:")
    if not transfers:
        print("- Everyone is already square.")
        return
    for transfer in transfers:
        print(f"- {transfer.sender} pays {transfer.receiver} ${transfer.amount}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="clawsplit")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("demo")
    settle_parser = subparsers.add_parser("settle")
    settle_parser.add_argument("ledger", type=Path)
    args = parser.parse_args()

    if args.command == "demo":
        run_demo()
    elif args.command == "settle":
        ledger = load_ledger(args.ledger)
        print_balances(ledger)
        print_settlement(ledger)


if __name__ == "__main__":
    main()
