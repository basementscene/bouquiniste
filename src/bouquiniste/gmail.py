"""Reading catalog emails from Gmail."""

import os
from base64 import urlsafe_b64decode
from dataclasses import dataclass
from datetime import date, datetime
from email.utils import parseaddr
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import Resource, build

from bouquiniste.catalogs import email_date

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CLIENT_FILE = Path("secrets/gmail_client.json")
TOKEN_FILE = Path("secrets/gmail_token.json")
TIMEZONE = ZoneInfo("Europe/Lisbon")


@dataclass
class Attachment:
    name: str
    id: str | None


@dataclass
class Email:
    id: str
    sent: date
    attachments: list[Attachment]


def read_inbox(allow_browser: bool) -> tuple[Resource, list[Email]]:
    """Return the Gmail connection and the emails that may contain catalogs."""
    messages = build("gmail", "v1", credentials=sign_in(allow_browser)).users().messages()
    senders = [address.strip() for address in os.environ["CATALOG_SENDERS"].split(",")]
    return messages, fetch_emails(messages, senders, os.environ["FORWARDER_ADDRESS"].strip())


def sign_in(allow_browser: bool) -> Credentials:
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        try:
            credentials.refresh(Request())
            return credentials
        except RefreshError:
            print("The saved Gmail sign-in no longer works.")

    # A scheduled run would wait forever for someone to use the browser
    if not allow_browser:
        raise RuntimeError("Sign in to Gmail first: uv run bouquiniste list-emails")
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_FILE, SCOPES)
    credentials = flow.run_local_server(port=0, prompt="consent")
    TOKEN_FILE.touch(mode=0o600)
    TOKEN_FILE.write_text(credentials.to_json())
    return credentials


def fetch_emails(messages: Resource, senders: list[str], forwarder: str) -> list[Email]:
    """Return emails from the shop or the forwarder, oldest first, without downloading files."""
    allowed = {address.lower() for address in [*senders, forwarder]}

    emails = []
    request = messages.list(userId="me", q=f"from:({' OR '.join(allowed)})")
    while request:
        page = request.execute()
        for item in page.get("messages", []):
            message = messages.get(userId="me", id=item["id"]).execute()
            headers = {h["name"].lower(): h["value"] for h in message["payload"]["headers"]}
            sender = parseaddr(headers["from"])[1].lower()
            # Gmail's search is loose, so check the exact address
            if sender not in allowed:
                continue
            arrived = datetime.fromtimestamp(int(message["internalDate"]) / 1000, TIMEZONE).date()
            sent = email_date(headers.get("subject", ""), arrived, sender == forwarder.lower())
            emails.append(Email(message["id"], sent, find_attachments(message["payload"])))
        request = messages.list_next(request, page)
    return sorted(emails, key=lambda email: email.sent)


def find_attachments(part: dict) -> list[Attachment]:
    """Return the files in an email, including those nested inside other parts."""
    found = []
    if part.get("filename"):
        found.append(Attachment(part["filename"], part["body"].get("attachmentId")))
    for child in part.get("parts", []):
        found += find_attachments(child)
    return found


def download(messages: Resource, email: Email, attachment: Attachment) -> bytes:
    request = messages.attachments().get(userId="me", messageId=email.id, id=attachment.id)
    return urlsafe_b64decode(request.execute()["data"])
