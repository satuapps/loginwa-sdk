"""HTTP client for the LoginWA WhatsApp API using Python standard library only."""

from __future__ import annotations

import json
import socket
from typing import Any, Callable, Mapping, Optional, Sequence
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

DEFAULT_BASE_URL = "https://api.loginwa.com"
DEFAULT_TIMEOUT = 15.0
SDK_USER_AGENT = "loginwa-python/0.4.0"
VALID_MEDIA_TYPES = ("image", "video", "document", "audio")
MAX_NUMBER_CHECK_BATCH = 20


def _compact(data: Mapping[str, Any]) -> dict[str, Any]:
    """Return a shallow dict omitting keys whose values are None."""
    return {key: value for key, value in data.items() if value is not None}


class LoginWaError(Exception):
    """Error raised when a LoginWA API request fails or returns non-2xx."""

    def __init__(
        self,
        message: str,
        *,
        status_code: Optional[int] = None,
        code: Optional[str] = None,
        data: Optional[dict[str, Any]] = None,
        retry_after: Optional[int] = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.data = data
        self.retry_after = retry_after

    def __repr__(self) -> str:
        return (
            f"LoginWaError(message={self.message!r}, "
            f"status_code={self.status_code!r}, code={self.code!r})"
        )


class LoginWaClient:
    """Zero-dependency client for the LoginWA WhatsApp API.

    Args:
        api_key: Secret API key from your LoginWA app dashboard.
        base_url: API host base URL. Defaults to ``https://api.loginwa.com``.
        timeout: Request timeout in seconds. Defaults to ``15``.
        opener: Optional callable compatible with ``urllib.request.urlopen``
            for custom transport or unit testing.
    """

    def __init__(
        self,
        api_key: str,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        *,
        opener: Optional[Callable[..., Any]] = None,
    ) -> None:
        if not isinstance(api_key, str) or not api_key.strip():
            raise ValueError("api_key is required")
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string")
        if timeout <= 0:
            raise ValueError("timeout must be positive")

        self.api_key = api_key.strip()
        self.base_url = base_url.strip().rstrip("/")
        self.timeout = float(timeout)
        self._opener = opener or urllib_request.urlopen

    def _build_url(
        self, path: str, query: Optional[Mapping[str, Any]] = None
    ) -> str:
        normalized_path = path if path.startswith("/") else f"/{path}"
        base = self.base_url
        if base.endswith("/api/v1") and normalized_path.startswith("/api/v1/"):
            normalized_path = normalized_path[len("/api/v1") :]
        url = f"{base}{normalized_path}"

        if query:
            cleaned = _compact(query)
            if cleaned:
                url = f"{url}?{urllib_parse.urlencode(cleaned)}"
        return url

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: Optional[Mapping[str, Any]] = None,
        query: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        url = self._build_url(path, query=query)
        headers: dict[str, str] = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "User-Agent": SDK_USER_AGENT,
        }

        body_bytes: Optional[bytes] = None
        if payload is not None:
            headers["Content-Type"] = "application/json"
            body_bytes = json.dumps(dict(payload)).encode("utf-8")

        req = urllib_request.Request(
            url=url,
            data=body_bytes,
            headers=headers,
            method=method.upper(),
        )

        try:
            with self._opener(req, timeout=self.timeout) as response:
                status_code = getattr(response, "status", None)
                if status_code is None:
                    status_code = response.getcode()
                raw_body = response.read()
        except urllib_error.HTTPError as exc:
            self._handle_http_error(exc)
        except (urllib_error.URLError, TimeoutError, socket.timeout) as exc:
            reason = getattr(exc, "reason", exc)
            raise LoginWaError(
                f"Network error: {reason}",
                status_code=None,
                code="network_error",
            ) from exc

        if not raw_body:
            return {}

        try:
            decoded = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LoginWaError(
                "Invalid JSON response from LoginWA API",
                status_code=status_code,
                code="invalid_json",
            ) from exc

        if isinstance(decoded, dict):
            return decoded
        return {"data": decoded}

    @staticmethod
    def _handle_http_error(exc: urllib_error.HTTPError) -> None:
        status_code = exc.code
        raw_body = b""
        try:
            raw_body = exc.read()
        except Exception:
            raw_body = b""

        parsed: Optional[dict[str, Any]] = None
        if raw_body:
            try:
                decoded = json.loads(raw_body.decode("utf-8"))
                if isinstance(decoded, dict):
                    parsed = decoded
            except (UnicodeDecodeError, json.JSONDecodeError):
                parsed = None

        code: Optional[str] = None
        message: Optional[str] = None
        if parsed is not None:
            if isinstance(parsed.get("error"), str):
                code = parsed["error"]
            elif isinstance(parsed.get("status"), str):
                code = parsed["status"]

            if isinstance(parsed.get("message"), str):
                message = parsed["message"]
            elif code is not None:
                message = code

        if not message:
            message = f"HTTP {status_code}"

        retry_after: Optional[int] = None
        if exc.headers is not None:
            retry_header = exc.headers.get("Retry-After")
            if retry_header is not None and retry_header.strip().isdigit():
                retry_after = int(retry_header.strip())

        raise LoginWaError(
            message,
            status_code=status_code,
            code=code,
            data=parsed,
            retry_after=retry_after,
        ) from exc

    # --- Messaging -----------------------------------------------------------

    def send_message(
        self,
        phone: str,
        message: str,
        *,
        device_id: Optional[str] = None,
        meta: Optional[Mapping[str, Any]] = None,
        reply_to: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        """Send a plain-text WhatsApp message (POST /api/v1/messages/send)."""
        payload = _compact(
            {
                "phone": phone,
                "type": "text",
                "message": message,
                "device_id": device_id,
                "meta": dict(meta) if meta is not None else None,
                "reply_to": dict(reply_to) if reply_to is not None else None,
            }
        )
        return self._request("POST", "/api/v1/messages/send", payload=payload)

    def send_media(
        self,
        phone: str,
        media_type: str,
        media_url: Optional[str] = None,
        *,
        media_base64: Optional[str] = None,
        caption: Optional[str] = None,
        filename: Optional[str] = None,
        mimetype: Optional[str] = None,
        ptt: Optional[bool] = None,
        device_id: Optional[str] = None,
        meta: Optional[Mapping[str, Any]] = None,
        reply_to: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        """Send a media WhatsApp message (image, video, document, or audio).

        Provide either ``media_url`` (public HTTPS URL) or ``media_base64``
        (raw base64 or data URI, up to 10 MB decoded).
        """
        if media_type not in VALID_MEDIA_TYPES:
            allowed = ", ".join(VALID_MEDIA_TYPES)
            raise ValueError(f"media_type must be one of: {allowed}")
        if not media_url and not media_base64:
            raise ValueError("media_url or media_base64 is required")

        payload = _compact(
            {
                "phone": phone,
                "type": media_type,
                "media_url": media_url,
                "media_base64": media_base64,
                "caption": caption,
                "filename": filename,
                "mimetype": mimetype,
                "ptt": ptt,
                "device_id": device_id,
                "meta": dict(meta) if meta is not None else None,
                "reply_to": dict(reply_to) if reply_to is not None else None,
            }
        )
        return self._request("POST", "/api/v1/messages/send", payload=payload)

    def delete_message(
        self,
        message_id: str,
        phone: str,
        *,
        device_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """Revoke a previously sent outbound message (POST /api/v1/messages/delete)."""
        payload = _compact(
            {
                "message_id": message_id,
                "phone": phone,
                "device_id": device_id,
            }
        )
        return self._request("POST", "/api/v1/messages/delete", payload=payload)

    def get_message(self, message_id: str) -> dict[str, Any]:
        """Poll a single message status by WhatsApp message_id or trace_id."""
        encoded = urllib_parse.quote(message_id, safe="")
        return self._request("GET", f"/api/v1/messages/{encoded}")

    # --- OTP -----------------------------------------------------------------

    def start_otp(
        self,
        phone: str,
        *,
        country_code: Optional[str] = None,
        otp_length: Optional[int] = None,
        message_template: Optional[str] = None,
        device_id: Optional[str] = None,
        meta: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        """Start a WhatsApp OTP session (POST /api/v1/auth/start).

        Template placeholders use single braces: ``{code}``, ``{ttl}``, ``{app}``.
        """
        payload = _compact(
            {
                "phone": phone,
                "country_code": country_code,
                "otp_length": otp_length,
                "message_template": message_template,
                "device_id": device_id,
                "meta": dict(meta) if meta is not None else None,
            }
        )
        return self._request("POST", "/api/v1/auth/start", payload=payload)

    def verify_otp(self, session_id: str, otp_code: str) -> dict[str, Any]:
        """Verify an OTP code against an active session (POST /api/v1/auth/verify)."""
        payload = {
            "session_id": session_id,
            "otp_code": otp_code,
        }
        return self._request("POST", "/api/v1/auth/verify", payload=payload)

    def start_reverse_otp(
        self,
        *,
        phone: Optional[str] = None,
        country_code: Optional[str] = None,
        device_id: Optional[str] = None,
        meta: Optional[Mapping[str, Any]] = None,
    ) -> dict[str, Any]:
        """Start a reverse OTP session (POST /api/v1/auth/reverse/start)."""
        payload = _compact(
            {
                "phone": phone,
                "country_code": country_code,
                "device_id": device_id,
                "meta": dict(meta) if meta is not None else None,
            }
        )
        return self._request("POST", "/api/v1/auth/reverse/start", payload=payload)

    def get_reverse_otp(self, session_id: str) -> dict[str, Any]:
        """Check status of a reverse OTP session (GET /api/v1/auth/reverse/{id})."""
        encoded = urllib_parse.quote(session_id, safe="")
        return self._request("GET", f"/api/v1/auth/reverse/{encoded}")

    # --- Numbers & Devices ---------------------------------------------------

    def check_numbers(
        self,
        phones: Sequence[str],
        *,
        device_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """Check whether up to 20 phone numbers are registered on WhatsApp.

        Does not consume message quota (POST /api/v1/numbers/check).
        """
        phone_list = list(phones)
        if not phone_list:
            raise ValueError("phones must contain at least one phone number")
        if len(phone_list) > MAX_NUMBER_CHECK_BATCH:
            raise ValueError(
                f"phones cannot exceed {MAX_NUMBER_CHECK_BATCH} numbers per request"
            )

        payload = _compact(
            {
                "phones": phone_list,
                "device_id": device_id,
            }
        )
        return self._request("POST", "/api/v1/numbers/check", payload=payload)

    def list_devices(self) -> dict[str, Any]:
        """List all WhatsApp devices connected to this app (GET /api/v1/devices)."""
        return self._request("GET", "/api/v1/devices")

    def get_device(self, device_id: str) -> dict[str, Any]:
        """Fetch status and QR details for one device (GET /api/v1/devices/{id})."""
        encoded = urllib_parse.quote(device_id, safe="")
        return self._request("GET", f"/api/v1/devices/{encoded}")

    def request_pairing_code(self, device_id: str, phone: str) -> dict[str, Any]:
        """Request an 8-character QR-free pairing code for a device."""
        encoded = urllib_parse.quote(device_id, safe="")
        return self._request(
            "POST",
            f"/api/v1/devices/{encoded}/pairing-code",
            payload={"phone": phone},
        )

    def list_groups(self, device_id: str) -> dict[str, Any]:
        """List WhatsApp groups a connected device participates in."""
        encoded = urllib_parse.quote(device_id, safe="")
        return self._request("GET", f"/api/v1/devices/{encoded}/groups")
