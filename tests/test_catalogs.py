from datetime import date

import pytest

from bouquiniste.catalogs import catalog_date, email_date

ARRIVED = date(2026, 12, 27)


def test_forwarded_email_uses_the_original_date():
    subject = "[received 2026-08-07] August list"
    assert email_date(subject, ARRIVED, is_forwarder=True) == date(2026, 8, 7)


def test_prefix_from_anyone_else_is_not_trusted():
    subject = "[received 2026-08-07] August list"
    assert email_date(subject, ARRIVED, is_forwarder=False) == ARRIVED


def test_email_without_prefix_uses_the_arrival_date():
    assert email_date("December list", ARRIVED, is_forwarder=True) == ARRIVED


def test_filename_date_is_read_day_first():
    assert catalog_date("Books 05-08-2026.xlsx", date(2026, 8, 7)) == date(2026, 8, 5)


@pytest.mark.parametrize("sent", [date(2026, 8, 5), date(2026, 9, 5)])
def test_same_day_and_31_days_later_are_accepted(sent):
    assert catalog_date("Books 05-08-2026.xlsx", sent) == date(2026, 8, 5)


@pytest.mark.parametrize(
    ("filename", "sent", "reason"),
    [
        ("Books.xlsx", date(2026, 8, 7), "no DD-MM-YYYY date"),
        ("Books 31-02-2026.xlsx", date(2026, 3, 1), "not a real date"),
        ("Books 05-08-2026.xlsx", date(2026, 8, 4), "after its email"),
        ("Books 05-08-2026.xlsx", date(2026, 9, 6), "32 days before"),
    ],
)
def test_missing_or_implausible_dates_are_errors(filename, sent, reason):
    with pytest.raises(ValueError, match=reason):
        catalog_date(filename, sent)
