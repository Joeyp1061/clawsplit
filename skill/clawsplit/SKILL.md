# ClawSplit Skill

AI-native group expense splitting for WhatsApp trips.

Use this skill when a user wants to track shared expenses, receipts, trip ledgers, balances, or final settlement in a group chat.

## Trigger Phrases

- "log this receipt"
- "track this expense"
- "split this"
- "who owes what?"
- "balance update"
- "final settlement"
- "use ClawSplit"

## Core Promise

Turn messy group-chat inputs into a clean ledger:

- receipt image to expense entry
- text instruction to split rule
- split rule to per-person shares
- ledger to balance summary
- balances to final settlement

## Setup

Ask once for:

- trip name
- participants
- default currency
- default split rule
- special rules, such as non-drinkers or fixed exclusions
- summary cadence, usually every two days

Default behavior:

- If payer is missing, ask who paid.
- If split rule is missing, assume equal split across active participants.
- If the receipt is ambiguous, ask one clarifying question.
- If the split is complex, show the breakdown before committing.

## Supported Split Rules

- Equal split.
- Equal split with exclusions.
- Fixed amount per person.
- Itemized assignment.
- Proportional tax and tip.
- Mixed category split, such as food four-way and cocktails two-way.

## Ledger Rules

- The ledger is the source of truth.
- Never silently delete or rewrite old entries.
- Corrections are new entries with a note.
- Every entry must include date, merchant, payer, total, shares, and notes.
- Shares must sum exactly to the receipt total.
- Running balances must net to zero after every entry.

## Receipt Workflow

1. Read receipt image.
2. Extract merchant, date, line items, subtotal, tax, tip, and total.
3. Identify payer from message context or ask.
4. Apply explicit split rules first.
5. Apply known trip rules second.
6. Default to equal split only when still unspecified.
7. Verify math.
8. Append the entry.
9. Reply with a short group-friendly summary.

## Text Expense Workflow

For a message like:

```text
Uber was $38.40, Sahira paid, split Reza/Sahira/Farah only.
```

Create:

```json
{
  "merchant": "Uber",
  "payer": "Sahira",
  "total": "38.40",
  "shares": {
    "Reza": "12.80",
    "Sahira": "12.80",
    "Farah": "12.80"
  },
  "notes": "Ohid excluded."
}
```

## Group Reply Style

Keep it short:

```text
Logged: Sahira paid $38.40 for Uber. Split Reza/Sahira/Farah at $12.80 each. Ohid excluded.
```

For balance summaries:

```text
ClawSplit update — Dallas Trip
Tracked: 14 expenses, $1,842.55 total

Reza: +$312.10
Sahira: -$84.70
Ohid: -$102.25
Farah: -$125.15

Nets to $0.00.
```

For settlement:

```text
Final settlement:
- Farah pays Reza $125.15
- Ohid pays Reza $102.25
- Sahira pays Reza $84.70
```

## Guardrails

- Do not guess unclear totals.
- Do not expose private ledgers outside the group unless asked by the trip owner.
- Do not execute payments.
- Do not claim bank-grade accounting accuracy.
- Preserve receipts and notes when available.
