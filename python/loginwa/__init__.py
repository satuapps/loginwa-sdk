"""Official zero-dependency Python SDK for the LoginWA WhatsApp API."""

from .client import DEFAULT_BASE_URL, DEFAULT_TIMEOUT, LoginWaClient, LoginWaError
from .webhook import compute_webhook_signature, verify_webhook_signature

__version__ = "0.4.0"

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_TIMEOUT",
    "LoginWaClient",
    "LoginWaError",
    "__version__",
    "compute_webhook_signature",
    "verify_webhook_signature",
]
