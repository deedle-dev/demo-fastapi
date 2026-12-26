"""Drafts kept sealed, so a copy of the table can't be read."""
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def seal(draft: str) -> bytes:
    # Seal a draft.
    nonce = os.urandom(12)
    return nonce + AESGCM(b"drafts-key-that-is-32-bytes-long").encrypt(nonce, draft.encode(), None)
