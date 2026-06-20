from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from typing import Union

@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str = "ETB"

    def __post_init__(self):
        # Ensure amount is a Decimal and rounded to 2 decimal places
        if not isinstance(self.amount, Decimal):
            # If it's a float or int, convert to Decimal first
            object.__setattr__(self, 'amount', Decimal(str(self.amount)))
        
        rounded_amount = self.amount.quantize(Decimal("0.01"), ROUND_HALF_UP)
        object.__setattr__(self, 'amount', rounded_amount)

    @classmethod
    def from_float(cls, amount: float, currency: str = "ETB"):
        return cls(Decimal(str(amount)), currency)

    def __add__(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot subtract different currencies")
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, multiplier: Union[int, Decimal, float]) -> 'Money':
        if isinstance(multiplier, float):
            multiplier = Decimal(str(multiplier))
        return Money(self.amount * multiplier, self.currency)

    def to_float(self) -> float:
        return float(self.amount)

    def __str__(self):
        return f"{self.amount} {self.currency}"
