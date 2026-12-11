"""Unit tests for the LoginWA Python SDK."""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import sys
import unittest
from email.message import Message
from pathlib import Path
from typing import Any
from urllib import error as urllib_error
from urllib import request as urllib_request

PACKAGE_ROOT = str(Path(__file__).resolve().parents[1])
if PACKAGE_ROOT not in sys.path:
    sys.path.insert(0, PACKAGE_ROOT)

from loginwa import (  # noqa: E402
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    LoginWaClient,
    LoginWaError,
    compute_webhook_signature,
    verify_webhook_signature,
)


class _FakeHTTPResponse:
    def __init__(self, payload: Any, status: int = 200) -> None:
        self.status = status
        if isinstance(payload, bytes):
            self._body = payload
        else:
            self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def getcode(self) -> int:
        return self.status

    def __enter__(self) -> "_FakeHTTPResponse":
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None


class _RecordingOpener:
    def __init__(self, response: Any = None, error: Exception | None = None) -> None:
        self.response = response
        self.error = error
        self.requests: list[tuple[urllib_request.Request, float]] = []

    def __call__(self, req: urllib_request.Request, timeout: float = 0) -> Any:
        self.requests.append((req, timeout))
        if self.error is not None:
            raise self.error
        return self.response


def _make_http_error(
    status: int,
    body: dict[str, Any] | str,
    headers: dict[str, str] | None = None,
) -> urllib_error.HTTPError:
    raw = body.encode("utf-8") if isinstance(body, str) else json.dumps(body).encode("utf-8")
    hdrs = Message()
    for key, value in (headers or {}).items():
        hdrs[key] = value
    return urllib_error.HTTPError(
        url="https://api.loginwa.com/api/v1/messages/send",
        code=status,
        msg="Error",
        hdrs=hdrs,
        fp=io.BytesIO(raw),
    )


class LoginWaClientTests(unittest.TestCase):
    def test_defaults_and_validation(self) -> None:
        client = LoginWaClient("sec_test_key")
        self.assertEqual(client.base_url, DEFAULT_BASE_URL)
        self.assertEqual(client.timeout, DEFAULT_TIMEOUT)

        with self.assertRaises(ValueError):
            LoginWaClient("")
        with self.assertRaises(ValueError):
            LoginWaClient("sec_test_key", timeout=0)
        with self.assertRaises(ValueError):
            LoginWaClient("sec_test_key", base_url="")

    def test_send_message(self) -> None:
        opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "success": True,
                    "message_id": "wamid.abc123",
                    "phone": "6281234567890",
                    "quota_remaining": 99,
                }
            )
        )
        client = LoginWaClient("sec_demo_key", timeout=10, opener=opener)

        result = client.send_message(
            "6281234567890",
            "Hello from Python!",
            device_id="dev_01",
            meta={"order_id": "INV-1001"},
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["message_id"], "wamid.abc123")
        req, timeout = opener.requests[0]
        self.assertEqual(timeout, 10.0)
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(req.full_url, "https://api.loginwa.com/api/v1/messages/send")
        self.assertEqual(req.get_header("Authorization"), "Bearer sec_demo_key")
        self.assertEqual(req.get_header("Content-type"), "application/json")
        body = json.loads(req.data.decode("utf-8"))
        self.assertEqual(
            body,
            {
                "phone": "6281234567890",
                "type": "text",
                "message": "Hello from Python!",
                "device_id": "dev_01",
                "meta": {"order_id": "INV-1001"},
            },
        )

    def test_send_media_and_type_validation(self) -> None:
        opener = _RecordingOpener(_FakeHTTPResponse({"success": True, "message_id": "wamid.img1"}))
        client = LoginWaClient("sec_demo_key", opener=opener)

        result = client.send_media(
            "6281234567890",
            "document",
            "https://example.com/invoice.pdf",
            caption="Invoice #1001",
            filename="invoice-1001.pdf",
            mimetype="application/pdf",
        )
        self.assertTrue(result["success"])
        req, _ = opener.requests[0]
        body = json.loads(req.data.decode("utf-8"))
        self.assertEqual(
            body,
            {
                "phone": "6281234567890",
                "type": "document",
                "media_url": "https://example.com/invoice.pdf",
                "caption": "Invoice #1001",
                "filename": "invoice-1001.pdf",
                "mimetype": "application/pdf",
            },
        )

        with self.assertRaises(ValueError):
            client.send_media("6281234567890", "sticker", "https://example.com/s.webp")

    def test_start_and_verify_otp(self) -> None:
        opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "session_id": "otp_9f3c1b2a4d",
                    "expires_in": 300,
                    "sent_via_engine": True,
                    "quota_remaining": 98,
                }
            )
        )
        client = LoginWaClient("sec_demo_key", opener=opener)

        started = client.start_otp(
            "+6281234567890",
            country_code="62",
            otp_length=6,
            message_template="Your code is {code}, valid for {ttl} min.",
        )
        self.assertEqual(started["session_id"], "otp_9f3c1b2a4d")
        req, _ = opener.requests[0]
        self.assertEqual(req.full_url, "https://api.loginwa.com/api/v1/auth/start")
        self.assertEqual(
            json.loads(req.data.decode("utf-8")),
            {
                "phone": "+6281234567890",
                "country_code": "62",
                "otp_length": 6,
                "message_template": "Your code is {code}, valid for {ttl} min.",
            },
        )

        verify_opener = _RecordingOpener(
            _FakeHTTPResponse({"status": "verified", "phone": "6281234567890"})
        )
        verify_client = LoginWaClient("sec_demo_key", opener=verify_opener)
        verified = verify_client.verify_otp("otp_9f3c1b2a4d", "123456")
        self.assertEqual(verified["status"], "verified")
        vreq, _ = verify_opener.requests[0]
        self.assertEqual(vreq.full_url, "https://api.loginwa.com/api/v1/auth/verify")
        self.assertEqual(
            json.loads(vreq.data.decode("utf-8")),
            {"session_id": "otp_9f3c1b2a4d", "otp_code": "123456"},
        )

    def test_check_numbers_and_batch_limit(self) -> None:
        opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "device_id": "dev_abc123",
                    "results": [
                        {"phone": "6281234567890", "registered": True, "jid": "6281234567890@s.whatsapp.net"},
                        {"phone": "6289876543210", "registered": False, "jid": None},
                    ],
                }
            )
        )
        client = LoginWaClient("sec_demo_key", opener=opener)

        res = client.check_numbers(["6281234567890", "6289876543210"])
        self.assertEqual(len(res["results"]), 2)
        req, _ = opener.requests[0]
        self.assertEqual(req.full_url, "https://api.loginwa.com/api/v1/numbers/check")
        self.assertEqual(
            json.loads(req.data.decode("utf-8")),
            {"phones": ["6281234567890", "6289876543210"]},
        )

        with self.assertRaises(ValueError):
            client.check_numbers([])
        with self.assertRaises(ValueError):
            client.check_numbers([f"62810000000{i:02d}" for i in range(21)])

    def test_list_devices_and_pairing_code(self) -> None:
        list_opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "devices": [{"id": "dev_ab12cd34ef56", "status": "online", "is_online": True}],
                    "count": 1,
                }
            )
        )
        client = LoginWaClient("sec_demo_key", base_url="https://api.loginwa.com/api/v1/", opener=list_opener)
        devices = client.list_devices()
        self.assertEqual(devices["count"], 1)
        req, _ = list_opener.requests[0]
        self.assertEqual(req.get_method(), "GET")
        self.assertEqual(req.full_url, "https://api.loginwa.com/api/v1/devices")
        self.assertIsNone(req.data)

        pair_opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "device_id": "dev_ab12cd34ef56",
                    "pairing_code": "ABCD-1234",
                    "expires_in": 60,
                }
            )
        )
        pair_client = LoginWaClient("sec_demo_key", opener=pair_opener)
        pair = pair_client.request_pairing_code("dev_ab12cd34ef56", "6281234567890")
        self.assertEqual(pair["pairing_code"], "ABCD-1234")
        preq, _ = pair_opener.requests[0]
        self.assertEqual(
            preq.full_url,
            "https://api.loginwa.com/api/v1/devices/dev_ab12cd34ef56/pairing-code",
        )
        self.assertEqual(json.loads(preq.data.decode("utf-8")), {"phone": "6281234567890"})

    def test_reverse_otp_message_lifecycle_and_groups(self) -> None:
        rev_opener = _RecordingOpener(
            _FakeHTTPResponse(
                {
                    "session_id": "rev_123",
                    "mode": "any_sender",
                    "code": "48213907",
                    "wa_link": "https://wa.me/6281100000001?text=LOGIN%2048213907",
                    "expires_in": 300,
                }
            )
        )
        client = LoginWaClient("sec_demo_key", opener=rev_opener)
        rev = client.start_reverse_otp(meta={"order": "A1"})
        self.assertEqual(rev["session_id"], "rev_123")
        self.assertEqual(
            rev_opener.requests[0][0].full_url,
            "https://api.loginwa.com/api/v1/auth/reverse/start",
        )

        status_opener = _RecordingOpener(
            _FakeHTTPResponse({"session_id": "rev_123", "status": "verified", "phone": "6281234567890"})
        )
        status = LoginWaClient("sec_demo_key", opener=status_opener).get_reverse_otp("rev_123")
        self.assertEqual(status["status"], "verified")
        self.assertEqual(
            status_opener.requests[0][0].full_url,
            "https://api.loginwa.com/api/v1/auth/reverse/rev_123",
        )

        del_opener = _RecordingOpener(
            _FakeHTTPResponse({"success": True, "status": "revoked", "message_id": "wamid.1"})
        )
        deleted = LoginWaClient("sec_demo_key", opener=del_opener).delete_message(
            "wamid.1", "6281234567890"
        )
        self.assertEqual(deleted["status"], "revoked")
        self.assertEqual(
            del_opener.requests[0][0].full_url,
            "https://api.loginwa.com/api/v1/messages/delete",
        )

        msg_opener = _RecordingOpener(
            _FakeHTTPResponse({"message_id": "wamid.1", "status": "delivered"})
        )
        msg = LoginWaClient("sec_demo_key", opener=msg_opener).get_message("wamid.1")
        self.assertEqual(msg["status"], "delivered")
        self.assertEqual(
            msg_opener.requests[0][0].full_url,
            "https://api.loginwa.com/api/v1/messages/wamid.1",
        )

        grp_opener = _RecordingOpener(
            _FakeHTTPResponse({"device_id": "dev_01", "groups": [{"id": "123@g.us", "subject": "Ops"}]})
        )
        groups = LoginWaClient("sec_demo_key", opener=grp_opener).list_groups("dev_01")
        self.assertEqual(len(groups["groups"]), 1)
        self.assertEqual(
            grp_opener.requests[0][0].full_url,
            "https://api.loginwa.com/api/v1/devices/dev_01/groups",
        )

    def test_http_errors_raise_typed_loginwa_error(self) -> None:
        err_429 = _make_http_error(
            429,
            {"error": "rate_limited", "message": "Too many requests"},
            headers={"Retry-After": "30"},
        )
        client = LoginWaClient("sec_demo_key", opener=_RecordingOpener(error=err_429))

        with self.assertRaises(LoginWaError) as ctx:
            client.send_message("6281234567890", "Hi")

        exc = ctx.exception
        self.assertEqual(exc.status_code, 429)
        self.assertEqual(exc.code, "rate_limited")
        self.assertEqual(exc.message, "Too many requests")
        self.assertEqual(exc.retry_after, 30)
        self.assertEqual(exc.data, {"error": "rate_limited", "message": "Too many requests"})

    def test_otp_verify_422_uses_status_as_code(self) -> None:
        err_422 = _make_http_error(422, {"status": "invalid_code"})
        client = LoginWaClient("sec_demo_key", opener=_RecordingOpener(error=err_422))

        with self.assertRaises(LoginWaError) as ctx:
            client.verify_otp("otp_9f3c1b2a4d", "000000")

        self.assertEqual(ctx.exception.status_code, 422)
        self.assertEqual(ctx.exception.code, "invalid_code")

    def test_network_error_raises_loginwa_error(self) -> None:
        net_err = urllib_error.URLError("DNS lookup failed")
        client = LoginWaClient("sec_demo_key", opener=_RecordingOpener(error=net_err))

        with self.assertRaises(LoginWaError) as ctx:
            client.list_devices()

        self.assertIsNone(ctx.exception.status_code)
        self.assertEqual(ctx.exception.code, "network_error")
        self.assertIn("DNS lookup failed", ctx.exception.message)

    def test_send_media_base64_and_missing_source_validation(self) -> None:
        opener = _RecordingOpener(_FakeHTTPResponse({"status": "queued", "message_id": "msg_b64"}))
        client = LoginWaClient("sec_demo_key", opener=opener)
        res = client.send_media(
            "6281234567890",
            "document",
            media_base64="JVBERi0xLjQ=",
            filename="invoice.pdf",
            mimetype="application/pdf",
            caption="Attached",
        )
        self.assertEqual(res["message_id"], "msg_b64")
        sent_body = json.loads(opener.requests[0][0].data.decode("utf-8"))
        self.assertEqual(sent_body["media_base64"], "JVBERi0xLjQ=")
        self.assertNotIn("media_url", sent_body)
        self.assertEqual(sent_body["filename"], "invoice.pdf")

        with self.assertRaises(ValueError):
            client.send_media("6281234567890", "image")


class WebhookSignatureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.secret = "whsec_test_signing_secret"
        self.raw_body = b'{"event":"message.incoming","data":{"from":"6281234567890","message":"Hello"}}'
        self.expected_hex = hmac.new(
            self.secret.encode("utf-8"),
            self.raw_body,
            hashlib.sha256,
        ).hexdigest()

    def test_valid_raw_hex_signature(self) -> None:
        self.assertTrue(
            verify_webhook_signature(self.raw_body, self.expected_hex, self.secret)
        )
        self.assertTrue(
            verify_webhook_signature(
                self.raw_body.decode("utf-8"),
                self.expected_hex.upper(),
                self.secret,
            )
        )

    def test_valid_sha256_prefixed_signature(self) -> None:
        prefixed = f"sha256={self.expected_hex}"
        self.assertEqual(
            compute_webhook_signature(self.raw_body, self.secret, prefix=True),
            prefixed,
        )
        self.assertTrue(verify_webhook_signature(self.raw_body, prefixed, self.secret))
        self.assertTrue(
            verify_webhook_signature(self.raw_body, f"SHA256={self.expected_hex}", self.secret)
        )

    def test_invalid_signatures_are_rejected(self) -> None:
        self.assertFalse(
            verify_webhook_signature(self.raw_body, "0" * 64, self.secret)
        )
        self.assertFalse(
            verify_webhook_signature(self.raw_body, f"sha256={'0' * 64}", self.secret)
        )
        self.assertFalse(
            verify_webhook_signature(b'{"tampered":true}', self.expected_hex, self.secret)
        )
        self.assertFalse(
            verify_webhook_signature(self.raw_body, self.expected_hex, "wrong_secret")
        )
        self.assertFalse(verify_webhook_signature(self.raw_body, "", self.secret))
        self.assertFalse(verify_webhook_signature(self.raw_body, None, self.secret))
        self.assertFalse(verify_webhook_signature(self.raw_body, "sha256=", self.secret))
        self.assertFalse(verify_webhook_signature(self.raw_body, self.expected_hex, ""))


if __name__ == "__main__":
    unittest.main()
