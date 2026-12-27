"""Reading catalog emails from Gmail."""

from dataclasses import dataclass
from datetime import date, datetime
from email.utils import parseaddr
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from bouquiniste.catalogs import email_date

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
CLIENT_FILE = Path("secrets/gmail_client.json")
TOKEN_FILE = Path("secrets/gmail_token.json")
TIMEZONE = ZoneInfo("Europe/Lisbon")


@dataclass
class Email:
    sent: date
    attachments: list[str]


def sign_in() -> Credentials:
    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        try:
            credentials.refresh(Request())
            return credentials
        except RefreshError:
            print("The saved Gmail sign-in no longer works. Opening the browser.")

    flow = InstalledAppFlow.from_client_secrets_file(CLIENT_FILE, SCOPES)
    credentials = flow.run_local_server(port=0, prompt="consent")
    TOKEN_FILE.touch(mode=0o600)
    TOKEN_FILE.write_text(credentials.to_json())
    return credentials


def fetch_emails(senders: list[str], forwarder: str) -> list[Email]:
    """Return every email from the shop or the forwarder, without downloading attachments."""
    allowed = {address.lower() for address in [*senders, forwarder]}
    messages = build("gmail", "v1", credentials=sign_in()).users().messages()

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
            emails.append(Email(sent, attachment_names(message["payload"])))
        request = messages.list_next(request, page)
    return emails


def attachment_names(part: dict) -> list[str]:
    """Return the filenames in an email, including those nested inside other parts."""
    names = [part["filename"]] if part.get("filename") else []
    for child in part.get("parts", []):
        names += attachment_names(child)
    return names
