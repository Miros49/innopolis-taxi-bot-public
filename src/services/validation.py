from __future__ import annotations

import phonenumbers
from phonenumbers import NumberParseException, PhoneNumberType


def normalize_text(value: str | None) -> str | None:
    if value is None:
        return None

    normalized = value.strip()
    return normalized or None


def check_phone_number(phone_number: str) -> bool:
    try:
        parsed = phonenumbers.parse(phone_number, None)
    except NumberParseException:
        return False

    if not phonenumbers.is_valid_number(parsed):
        return False

    number_type = phonenumbers.number_type(parsed)
    return number_type in (PhoneNumberType.MOBILE, PhoneNumberType.FIXED_LINE_OR_MOBILE)
