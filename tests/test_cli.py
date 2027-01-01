from datetime import date

from bouquiniste.cli import describe
from bouquiniste.gmail import Attachment, Email, find_attachments


def email(sent, *filenames):
    return Email("id", sent, [Attachment(name, None) for name in filenames])


def test_one_bad_file_does_not_hide_the_others():
    emails = [
        email(date(2026, 7, 1)),
        email(date(2026, 8, 6), "Books 05-08-2026.XLSX", "terms.pdf"),
        email(date(2026, 9, 2), "Books.xlsx"),
        email(date(2026, 10, 7), "Books 06-10-2026.xlsx"),
    ]

    lines, errors = describe(emails)

    assert errors == 1
    assert lines[1:] == [
        "2026-08-05  2026-08-06  Books 05-08-2026.XLSX",
        "2026-10-06  2026-10-07  Books 06-10-2026.xlsx",
        "ERROR       2026-09-02  Books.xlsx: no DD-MM-YYYY date in the filename",
        "ignored     2026-07-01  (no attachment)",
        "ignored     2026-08-06  terms.pdf",
        "2 catalogs, 1 errors, 2 ignored",
    ]


def test_attachments_nested_in_a_forwarded_email_are_found():
    excel = {"filename": "a.xlsx", "body": {"attachmentId": "1"}}
    pdf = {"filename": "b.pdf", "body": {"attachmentId": "2"}}
    payload = {"filename": "", "parts": [{"filename": "", "parts": [excel]}, pdf]}
    assert find_attachments(payload) == [Attachment("a.xlsx", "1"), Attachment("b.pdf", "2")]
