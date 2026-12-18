import re
from decimal import Decimal


def parse_money(text):
    digits = re.sub(r"[^0-9.]", "", text)
    if not digits:
        raise ValueError(f"no amount in {text!r}")
    sign = -1 if "-" in text else 1
    return sign * Decimal(digits)
