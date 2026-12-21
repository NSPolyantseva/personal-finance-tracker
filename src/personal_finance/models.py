"""Data models and input validators for personal finance tracking."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation

VALID_TX_TYPES = ("income", "expense")


def validate_amount(value: str | int | float | Decimal) -> Decimal:
    """Parse and validate a strictly positive monetary amount."""
    try:
        dec = Decimal(str(value)).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Некорректная сумма: {value}") from exc
    if dec <= Decimal("0.00"):
        raise ValueError("Сумма операции должна быть больше нуля")
    return dec


def validate_date(date_str: str) -> str:
    """Validate ISO date in YYYY-MM-DD format."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(f"Некорректный формат даты: {date_str}. Ожидается YYYY-MM-DD") from exc
    return date_str


def validate_month(month_str: str) -> str:
    """Validate month string in YYYY-MM format."""
    try:
        datetime.strptime(month_str, "%Y-%m")
    except ValueError as exc:
        raise ValueError(f"Некорректный формат месяца: {month_str}. Ожидается YYYY-MM") from exc
    return month_str


def validate_tx_type(tx_type: str) -> str:
    """Validate transaction type."""
    normalized = tx_type.strip().lower()
    if normalized not in VALID_TX_TYPES:
        raise ValueError(f"Тип операции должен быть 'income' или 'expense', получено: {tx_type}")
    return normalized


@dataclass
class Transaction:
    id: int
    tx_type: str
    amount: Decimal
    category: str
    date: str
    description: str = ""

    def __post_init__(self) -> None:
        self.tx_type = validate_tx_type(self.tx_type)
        self.amount = validate_amount(self.amount)
        self.date = validate_date(self.date)
        self.category = self.category.strip()
        if not self.category:
            raise ValueError("Категория не может быть пустой")
        self.description = self.description.strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "tx_type": self.tx_type,
            "amount": f"{self.amount:.2f}",
            "category": self.category,
            "date": self.date,
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, raw: dict) -> "Transaction":
        return cls(
            id=int(raw["id"]),
            tx_type=str(raw["tx_type"]),
            amount=validate_amount(raw["amount"]),
            category=str(raw["category"]),
            date=str(raw["date"]),
            description=str(raw.get("description", "")),
        )


@dataclass
class BudgetLimit:
    month: str
    category: str
    limit_amount: Decimal

    def __post_init__(self) -> None:
        self.month = validate_month(self.month)
        self.category = self.category.strip()
        if not self.category:
            raise ValueError("Категория бюджета не может быть пустой")
        self.limit_amount = validate_amount(self.limit_amount)

    def to_dict(self) -> dict:
        return {
            "month": self.month,
            "category": self.category,
            "limit_amount": f"{self.limit_amount:.2f}",
        }

    @classmethod
    def from_dict(cls, raw: dict) -> "BudgetLimit":
        return cls(
            month=str(raw["month"]),
            category=str(raw["category"]),
            limit_amount=validate_amount(raw["limit_amount"]),
        )
