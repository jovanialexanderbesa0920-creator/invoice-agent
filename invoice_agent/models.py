"""Shared data structures."""
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class LineItem:
    description: str
    quantity: float
    unit_price: float
    amount: float


@dataclass
class Invoice:
    source: str
    vendor: Optional[str] = None
    number: Optional[str] = None
    date: Optional[str] = None  # ISO format, YYYY-MM-DD
    currency: Optional[str] = None
    subtotal: Optional[float] = None
    tax: Optional[float] = None
    total: Optional[float] = None
    items: List[LineItem] = field(default_factory=list)
    issues: List[str] = field(default_factory=list)

    @property
    def status(self) -> str:
        return "REVIEW" if self.issues else "OK"
