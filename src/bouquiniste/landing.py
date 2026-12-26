"""Landing of received files in raw storage."""

import hashlib


def hash_content(content: bytes) -> str:
    """Return the SHA-256 of a file's content, used to recognise files we already have."""
    return hashlib.sha256(content).hexdigest()
