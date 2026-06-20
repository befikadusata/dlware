import re
from dataclasses import dataclass

@dataclass(frozen=True)
class Tin:
    value: str

    def __post_init__(self):
        if not re.match(r'^\d{10}$', self.value):
            raise ValueError("TIN must be exactly 10 digits")

    def __str__(self):
        return self.value
