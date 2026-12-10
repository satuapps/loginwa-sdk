"""Webhook signature verification helpers for LoginWA outbound webhooks."""

from __future__ import annotations

import hashlib
import hmac
from typing import Optional, Union

RawBody = Union[bytes, bytearray, str]
SecretInput = Union[str, bytes]


def _to_bytes(value: Union[bytes, bytearray, str]) -> bytes:
    if isinstance(value, bytes):
        return value
    if isinstance(value, bytearray):
        return bytes(value)
    if isinstance(value, str):
        return value.encode("utf-8")
    raise TypeError(f"Expected bytes, bytearray, or str; got {type(value).__name__}")


def compute_webhook_signature(
    raw_body: RawBody,
    secret: SecretInput,
    *,
    prefix: bool = False,
) -> str:
    """Compute the HMAC-SHA256 hex digest for a LoginWA webhook payload."""
    body_bytes = _to_bytes(raw_body)
    secret_bytes = _to_bytes(secret)
    digest = hmac.new(secret_bytes, body_bytes, hashlib.sha256).hexdigest()
    return f"sha256={digest}" if prefix else digest


def verify_webhook_signature(
    raw_body: RawBody,
    signature_header: Optional[str],
    secret: SecretInput,
) -> bool:
    """Verify the ``X-LoginWA-Signature`` header using constant-time HMAC-SHA256.

    Supports both raw hex digests and ``sha256=<hex>`` prefixed headers.

    Args:
        raw_body: Exact raw HTTP request body bytes (or UTF-8 string).
        signature_header: Value of the ``X-LoginWA-Signature`` request header.
        secret: Your LoginWA webhook signing secret.

    Returns:
        True if the signature matches; False otherwise.
    """
    if not signature_header or not isinstance(signature_header, str):
        return False
    if not secret:
        return False

    candidate = signature_header.strip()
    if candidate[:7].lower() == "sha256=":
        candidate = candidate[7:].strip()

    if not candidate:
        return False

    expected = compute_webhook_signature(raw_body, secret, prefix=False)
    return hmac.compare_digest(expected, candidate.lower())
