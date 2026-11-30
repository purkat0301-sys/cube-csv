"""Planning capacities for common dry containers, in cubic metres."""
from __future__ import annotations

from decimal import Decimal

# Industry-typical nominal internal volumes used for planning, not a
# measurement of any one box. Figures widely published by forwarders
# (20GP 33.2, 40GP 67.7, 40HC 76.4, 45HC 86.0). Confirm the actual box
# with the carrier before booking.
CAPACITIES: dict[str, Decimal] = {
    "20GP": Decimal("33.2"),
    "40GP": Decimal("67.7"),
    "40HC": Decimal("76.4"),
    "45HC": Decimal("86.0"),
}

ALIASES: dict[str, str] = {
    "20GP": "20GP",
    "20ST": "20GP",
    "20STD": "20GP",
    "20DRY": "20GP",
    "20DV": "20GP",
    "20FT": "20GP",
    "20'": "20GP",
    "20": "20GP",
    "40GP": "40GP",
    "40ST": "40GP",
    "40STD": "40GP",
    "40DRY": "40GP",
    "40DV": "40GP",
    "40FT": "40GP",
    "40'": "40GP",
    "40": "40GP",
    "40HC": "40HC",
    "40HQ": "40HC",
    "40HCUBE": "40HC",
    "40HIGHCUBE": "40HC",
    "45HC": "45HC",
    "45HQ": "45HC",
    "45HIGHCUBE": "45HC",
    "45FT": "45HC",
}


def normalize_type(raw: str) -> str | None:
    token = raw.strip().upper().replace(" ", "").replace("-", "").replace(".", "")
    if token in ALIASES:
        return ALIASES[token]
    return None
