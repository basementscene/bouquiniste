"""Rules for dating catalog files. Nothing here reads or writes anything."""

import re
from datetime import date, datetime

# Files are normally sent within days of the date in their name
MAX_AGE_DAYS = 31


def email_date(subject: str, arrived: date, is_forwarder: bool) -> date:
    """Return when the shop sent an email, even if it was forwarded later."""
    prefix = re.match(r"\[received (\d{4}-\d{2}-\d{2})\]", subject)
    # Anyone can write this prefix, so it only counts from our own address
    if prefix and is_forwarder:
        return date.fromisoformat(prefix[1])
    return arrived


def is_catalog(filename: str) -> bool:
    return filename.lower().endswith(".xlsx")


def catalog_date(filename: str) -> date:
    """Return the date in a filename, or raise ValueError if there isn't a real one."""
    match = re.search(r"(?<!\d)\d{2}-\d{2}-\d{4}(?!\d)", filename)
    if not match:
        raise ValueError("no DD-MM-YYYY date in the filename")
    try:
        return datetime.strptime(match[0], "%d-%m-%Y").date()
    except ValueError:
        raise ValueError(f"{match[0]} is not a real date") from None


def check_age(day: date, sent: date) -> None:
    """Raise ValueError if a catalog date doesn't fit the date of its email."""
    age = (sent - day).days
    if age < 0:
        raise ValueError(f"dated {day}, after its email")
    if age > MAX_AGE_DAYS:
        raise ValueError(f"dated {day}, {age} days before its email")
