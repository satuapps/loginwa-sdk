# LoginWA Python SDK

Zero-dependency Python 3.9+ client for the [LoginWA](https://loginwa.com) WhatsApp API and OTP platform. Built entirely on Python's standard library (`urllib.request` + `hmac`), so it drops cleanly into FastAPI, Django, Flask, AWS Lambda, and scripts without third-party dependencies.

- Full API Documentation: [loginwa.com/docs](https://loginwa.com/docs)
- Integration Guides: [loginwa.com/integrations](https://loginwa.com/integrations)
- Plans & Free Tier: [loginwa.com/pricing](https://loginwa.com/pricing)

## Install

Install from PyPI:

```bash
pip install loginwa
```

Or install directly from GitHub:

```bash
pip install "git+https://github.com/satuapps/loginwa-sdk.git#subdirectory=python"
```

## Quick Start

```python
import os
from loginwa import LoginWaClient, LoginWaError

client = LoginWaClient(
    api_key=os.environ["LOGINWA_API_KEY"],
    base_url="https://api.loginwa.com",  # default
    timeout=15,                          # seconds, default
)

try:
    # 1. Send a plain-text WhatsApp message
    res = client.send_message("6281234567890", "Hello from LoginWA Python SDK!")
    print("Sent message:", res["message_id"])

    # 2. Send an image or PDF document by public HTTPS URL or base64
    client.send_media(
        phone="6281234567890",
        media_type="document",
        media_url="https://example.com/invoice.pdf",
        caption="Your invoice is attached.",
        filename="invoice.pdf",
    )

    # Or send a local file via media_base64 (no public file URL needed)
    import base64
    pdf_b64 = base64.b64encode(open("invoice.pdf", "rb").read()).decode("ascii")
    client.send_media(
        phone="6281234567890",
        media_type="document",
        media_base64=pdf_b64,
        filename="invoice.pdf",
        mimetype="application/pdf",
    )

    # 3. Send and verify a WhatsApp OTP
    otp = client.start_otp(
        phone="6281234567890",
        country_code="62",
        otp_length=6,
        message_template="Your verification code is {code}. Valid for {ttl} minutes.",
    )
    verified = client.verify_otp(session_id=otp["session_id"], otp_code="123456")
    print("OTP status:", verified["status"])

    # 4. Check WhatsApp registration before sending (up to 20 numbers, no quota used)
    checked = client.check_numbers(["6281234567890", "6289876543210"])
    print("Check results:", checked["results"])

    # 5. List connected WhatsApp devices
    devices = client.list_devices()
    print("Devices:", devices["count"])
except LoginWaError as err:
    print(f"LoginWA error ({err.status_code}, {err.code}): {err.message}")
```

## Methods

| Method | Endpoint | Description |
|--------|----------|-------------|
| `send_message(phone, message, ...)` | `POST /api/v1/messages/send` | Send a text message (supports E.164 phones and group JIDs) |
| `send_media(phone, media_type, media_url=None, *, media_base64=None, ...)` | `POST /api/v1/messages/send` | Send `image`, `video`, `document`, or `audio` via URL or base64 |
| `delete_message(message_id, phone, ...)` | `POST /api/v1/messages/delete` | Revoke an outbound message (no quota consumed) |
| `get_message(message_id)` | `GET /api/v1/messages/{messageId}` | Poll message status (`queued`, `sent`, `delivered`, `read`, `failed`, `revoked`) |
| `start_otp(phone, ...)` | `POST /api/v1/auth/start` | Generate and send a WhatsApp OTP code |
| `verify_otp(session_id, otp_code)` | `POST /api/v1/auth/verify` | Verify a user-submitted OTP code |
| `start_reverse_otp(...)` | `POST /api/v1/auth/reverse/start` | Start a reverse OTP ("Login with WhatsApp") session |
| `get_reverse_otp(session_id)` | `GET /api/v1/auth/reverse/{sessionId}` | Poll reverse OTP session status |
| `check_numbers(phones, ...)` | `POST /api/v1/numbers/check` | Check up to 20 numbers for WhatsApp registration (no quota consumed) |
| `list_devices()` | `GET /api/v1/devices` | List registered WhatsApp devices |
| `get_device(device_id)` | `GET /api/v1/devices/{deviceId}` | Fetch device status and pairing QR |
| `request_pairing_code(device_id, phone)` | `POST /api/v1/devices/{deviceId}/pairing-code` | Link a device with an 8-character pairing code (no QR scan) |
| `list_groups(device_id)` | `GET /api/v1/devices/{deviceId}/groups` | List WhatsApp groups for an online device |

## FastAPI Webhook Verification Example

Outbound LoginWA webhooks are signed with HMAC-SHA256 in the `X-LoginWA-Signature` header. Always verify the raw request body before trusting the JSON payload:

```python
import os
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, Request
from loginwa import LoginWaClient, verify_webhook_signature

app = FastAPI()
client = LoginWaClient(api_key=os.environ["LOGINWA_API_KEY"])
WEBHOOK_SECRET = os.environ["LOGINWA_WEBHOOK_SECRET"]


@app.post("/webhooks/loginwa")
async def handle_loginwa_webhook(
    request: Request,
    x_loginwa_signature: Optional[str] = Header(default=None, alias="X-LoginWA-Signature"),
    x_loginwa_event: Optional[str] = Header(default=None, alias="X-LoginWA-Event"),
):
    raw_body = await request.body()
    if not verify_webhook_signature(raw_body, x_loginwa_signature, WEBHOOK_SECRET):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")

    payload = await request.json()
    if x_loginwa_event == "message.incoming":
        sender = payload.get("data", {}).get("from")
        text = payload.get("data", {}).get("message", "")
        if sender and not sender.endswith("@g.us"):
            client.send_message(sender, f"Received: {text}")

    return {"ok": True}
```

`verify_webhook_signature` uses constant-time `hmac.compare_digest` and accepts both raw hex digests and `sha256=<hex>` prefixed headers.

## Running Tests

```bash
python3 -m unittest discover -s python/tests -v
```

## License

MIT. See [LICENSE](https://github.com/satuapps/loginwa-sdk/blob/main/LICENSE).
