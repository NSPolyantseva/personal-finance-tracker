"""Financial analytics: balance, category shares, top expenses and monthly trends."""

from decimal import Decimal
from typing import Optional

from .models import Transaction


def calc_balance(transactions: list[Transaction], month: Optional[str] = None) -> dict:
    filtered = [t for t in transactions if not month or t.date.startswith(month)]
    income = sum((t.amount for t in filtered if t.tx_type == "income"), Decimal("0.00"))
    expense = sum((t.amount for t in filtered if t.tx_type == "expense"), Decimal("0.00"))
    return {
        "income": income,
        "expense": expense,
        "balance": income - expense,
        "count": len(filtered),
    }


def group_by_category(
    transactions: list[Transaction],
    month: Optional[str] = None,
    tx_type: str = "expense",
) -> list[dict]:
    filtered = [
        t for t in transactions
        if t.tx_type == tx_type and (not month or t.date.startswith(month))
    ]
    totals: dict[str, Decimal] = {}
    for tx in filtered:
        totals[tx.category] = totals.get(tx.category, Decimal("0.00")) + tx.amount
    grand_total = sum(totals.values(), Decimal("0.00"))
    rows = []
    for cat, amount in sorted(totals.items(), key=lambda kv: kv[1], reverse=True):
        share = ((amount / grand_total) * Decimal("100")).quantize(Decimal("0.1")) if grand_total > 0 else Decimal("0.0")
        rows.append({"category": cat, "amount": amount, "share_pct": share})
    return rows


def get_top_expenses(
    transactions: list[Transaction],
    month: Optional[str] = None,
    limit: int = 5,
) -> list[dict]:
    return group_by_category(transactions, month=month, tx_type="expense")[:limit]


def monthly_trend(transactions: list[Transaction]) -> list[dict]:
    months = sorted({t.date[:7] for t in transactions})
    return [{"month": m, **calc_balance(transactions, month=m)} for m in months]


def format_report(transactions: list[Transaction], month: Optional[str] = None) -> str:
    summary = calc_balance(transactions, month=month)
    categories = group_by_category(transactions, month=month, tx_type="expense")
    period_label = month if month else "весь период"
    lines = [
        f"Финансовый отчет за период: {period_label}",
        f"Доходы:  {summary['income']:.2f} руб.",
        f"Расходы: {summary['expense']:.2f} руб.",
        f"Баланс:  {summary['balance']:.2f} руб.",
        "Структура расходов по категориям:",
    ]
    for row in categories:
        lines.append(f"  - {row['category']}: {row['amount']:.2f} руб. ({row['share_pct']}%)")
    return "\n".join(lines)
