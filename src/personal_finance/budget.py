"""Monthly budget limits and overspending status calculation."""

from decimal import Decimal

from .models import BudgetLimit, Transaction, validate_amount, validate_month


def set_monthly_budget(
    budgets: list[BudgetLimit],
    month: str,
    category: str,
    limit_amount: str | int | float | Decimal,
) -> BudgetLimit:
    month_v = validate_month(month)
    cat_v = category.strip()
    lim_v = validate_amount(limit_amount)
    for item in budgets:
        if item.month == month_v and item.category.lower() == cat_v.lower():
            item.limit_amount = lim_v
            return item
    created = BudgetLimit(month=month_v, category=cat_v, limit_amount=lim_v)
    budgets.append(created)
    return created


def check_budget_status(
    month: str,
    transactions: list[Transaction],
    budgets: list[BudgetLimit],
) -> list[dict]:
    month_v = validate_month(month)
    spent_by_cat: dict[str, Decimal] = {}
    for tx in transactions:
        if tx.tx_type == "expense" and tx.date.startswith(month_v):
            key = tx.category.lower()
            spent_by_cat[key] = spent_by_cat.get(key, Decimal("0.00")) + tx.amount

    statuses = []
    for lim in budgets:
        if lim.month != month_v:
            continue
        spent = spent_by_cat.get(lim.category.lower(), Decimal("0.00"))
        remaining = lim.limit_amount - spent
        ratio = (spent / lim.limit_amount) * Decimal("100")
        if ratio > Decimal("100"):
            status = "exceeded"
        elif ratio >= Decimal("80"):
            status = "warning"
        else:
            status = "ok"
        statuses.append({
            "month": month_v,
            "category": lim.category,
            "limit": lim.limit_amount,
            "spent": spent,
            "remaining": remaining,
            "usage_pct": ratio.quantize(Decimal("0.1")),
            "status": status,
        })
    return statuses


def get_budget_alerts(
    month: str,
    transactions: list[Transaction],
    budgets: list[BudgetLimit],
) -> list[dict]:
    return [row for row in check_budget_status(month, transactions, budgets) if row["status"] != "ok"]
