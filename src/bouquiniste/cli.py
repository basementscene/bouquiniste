import argparse
import os
import sys

from dotenv import load_dotenv

from bouquiniste.catalogs import catalog_date
from bouquiniste.gmail import Email, fetch_emails


def main() -> None:
    parser = argparse.ArgumentParser(prog="bouquiniste")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list-emails", help="list the catalogs in the inbox")
    parser.parse_args()

    load_dotenv()
    senders = [address.strip() for address in os.environ["CATALOG_SENDERS"].split(",")]
    lines, errors = describe(fetch_emails(senders, os.environ["FORWARDER_ADDRESS"].strip()))
    print("\n".join(lines))
    if errors:
        sys.exit(f"{errors} file(s) with errors")


def describe(emails: list[Email]) -> tuple[list[str], int]:
    """Return the lines to print and the number of files with errors."""
    catalogs, errors, ignored = [], [], []
    for email in sorted(emails, key=lambda e: e.sent):
        for name in email.attachments or ["(no attachment)"]:
            if not name.lower().endswith(".xlsx"):
                ignored.append(f"ignored     {email.sent}  {name}")
                continue
            try:
                catalogs.append(f"{catalog_date(name, email.sent)}  {email.sent}  {name}")
            except ValueError as error:
                errors.append(f"ERROR       {email.sent}  {name}: {error}")

    summary = f"{len(catalogs)} catalogs, {len(errors)} errors, {len(ignored)} ignored"
    header = "catalog     email       file"
    return [header, *sorted(catalogs), *errors, *ignored, summary], len(errors)
