"""Landing of received files in raw storage."""

import hashlib
import os
from collections import Counter
from collections.abc import Callable
from datetime import date

import google.auth
from google.auth import impersonated_credentials
from google.cloud import storage

from bouquiniste import gmail
from bouquiniste.catalogs import catalog_date, check_age, is_catalog

XLSX_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def hash_content(content: bytes) -> str:
    """Return the SHA-256 of a file's content, used to recognise files we already have."""
    return hashlib.sha256(content).hexdigest()


def pipeline_credentials(service_account: str, scope: str) -> impersonated_credentials.Credentials:
    """Act with the pipeline's limited permissions instead of the user's own."""
    user, _ = google.auth.default()
    return impersonated_credentials.Credentials(
        source_credentials=user,
        target_principal=service_account,
        target_scopes=[f"https://www.googleapis.com/auth/{scope}"],
    )


def open_bucket(name: str, service_account: str) -> storage.Bucket:
    credentials = pipeline_credentials(service_account, "devstorage.read_write")
    _, project = google.auth.default()
    return storage.Client(project=project, credentials=credentials).bucket(name)


def land_inbox(log: Callable[[str], None], allow_browser: bool) -> Counter:
    """Store every new catalog in the inbox and count what was stored, skipped or wrong."""
    messages, emails = gmail.read_inbox(allow_browser)
    bucket = open_bucket(os.environ["RAW_BUCKET"], os.environ["PIPELINE_SERVICE_ACCOUNT"])
    counts = Counter(stored=0, skipped=0, errors=0)
    for email in emails:
        for file in email.attachments:
            if not is_catalog(file.name):
                continue
            content = gmail.download(messages, email, file)
            try:
                new = land_catalog(bucket, file.name, content, email.sent, email.id)
                outcome = "stored" if new else "skipped"
                log(f"{outcome}  {email.sent}  {file.name}")
            except ValueError as error:
                outcome = "errors"
                log(f"ERROR  {email.sent}  {file.name}: {error}")
            counts[outcome] += 1
    return counts


def land_catalog(
    bucket: storage.Bucket, filename: str, content: bytes, sent: date, email_id: str
) -> bool:
    """Store a catalog unless we already have it. Return whether it was new."""
    day = catalog_date(filename)
    blob = bucket.blob(f"catalogs/{day}_{hash_content(content)[:12]}.xlsx")
    # Before the age check, so an old file that is sent again is not an error
    if blob.exists():
        return False

    check_age(day, sent)
    blob.metadata = {"filename": filename, "sent": sent.isoformat(), "email_id": email_id}
    # Generation 0 means "only if it doesn't exist yet"
    blob.upload_from_string(content, content_type=XLSX_TYPE, if_generation_match=0)
    return True
