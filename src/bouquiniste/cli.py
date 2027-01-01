import argparse
import sys

from dotenv import load_dotenv

from bouquiniste import gmail
from bouquiniste.catalogs import catalog_date, check_age, is_catalog
from bouquiniste.landing import land_inbox


def main() -> None:
    parser = argparse.ArgumentParser(prog="bouquiniste")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list-emails", help="list the catalogs in the inbox")
    commands.add_parser("land", help="store new catalogs in the raw bucket")
    command = parser.parse_args().command

    load_dotenv()
    if command == "land":
        errors = land_inbox(print, allow_browser=True)["errors"]
    else:
        lines, errors = describe(gmail.read_inbox(allow_browser=True)[1])
        print("\n".join(lines))
    if errors:
        sys.exit(f"{errors} file(s) with errors")


def describe(emails: list[gmail.Email]) -> tuple[list[str], int]:
    """Return the lines to print and the number of files with errors."""
    catalogs, errors, ignored = [], [], []
    for email in emails:
        if not email.attachments:
            ignored.append(f"ignored     {email.sent}  (no attachment)")
        for file in email.attachments:
            if not is_catalog(file.name):
                ignored.append(f"ignored     {email.sent}  {file.name}")
                continue
            try:
                day = catalog_date(file.name)
                check_age(day, email.sent)
                catalogs.append(f"{day}  {email.sent}  {file.name}")
            except ValueError as error:
                errors.append(f"ERROR       {email.sent}  {file.name}: {error}")

    summary = f"{len(catalogs)} catalogs, {len(errors)} errors, {len(ignored)} ignored"
    header = "catalog     email       file"
    return [header, *sorted(catalogs), *errors, *ignored, summary], len(errors)
