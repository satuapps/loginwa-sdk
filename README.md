# LoginWA SDKs, MCP Server & Starter Examples

Official client SDKs (JavaScript, PHP, Python, Android), MCP server (`@loginwa/mcp`), and production starter examples for the [LoginWA](https://loginwa.com) WhatsApp API and OTP platform.

LoginWA hosts the WhatsApp engine, so your apps and AI agents can send text and media messages, run OTP and reverse OTP flows, verify phone numbers, manage devices, and run broadcasts without operating a VPS or Docker containers.

[Website](https://loginwa.com) | [Documentation](https://loginwa.com/docs) | [API Reference](https://loginwa.com/reference) | [Integrations](https://loginwa.com/integrations) | [Free Tools](https://loginwa.com/tools) | [Pricing](https://loginwa.com/pricing)

[![loginwa-sdk MCP server](https://glama.ai/mcp/servers/satuapps/loginwa-sdk/badges/card.svg)](https://glama.ai/mcp/servers/satuapps/loginwa-sdk)
[![loginwa-sdk MCP server](https://glama.ai/mcp/servers/satuapps/loginwa-sdk/badges/score.svg)](https://glama.ai/mcp/servers/satuapps/loginwa-sdk)

## SDKs & Packages

| Asset | Language / Runtime | Highlights | Path |
|-------|--------------------|------------|------|
| **JavaScript SDK** (`@loginwa/sdk`) | Node 18+ / ESM | Dependency-free `fetch` client on npm (`npm install @loginwa/sdk`) for OTP, reverse OTP, text/media/base64 messaging, devices, webhooks, broadcast, IP whitelist | [`js/`](./js/) |
| **PHP SDK** (`loginwa/sdk`) | PHP 8.0+ | Dependency-free cURL client covering full v1 API | [`php/`](./php/) |
| **Python SDK** (`loginwa`) | Python 3.9+ | Zero-dependency `urllib.request` client + constant-time `X-LoginWA-Signature` webhook verification | [`python/`](./python/) |
| **Android SDK** | Kotlin / JVM | Coroutine-based OTP client library + runnable sample app | [`android/`](./android/) |
| **MCP Server** (`@loginwa/mcp`) | TypeScript / Node | 12 tools for Cursor, Claude Code, Codex, VS Code, Windsurf, Cline, OpenClaw, and Hermes (`npx -y @loginwa/mcp`) | [`mcp/`](./mcp/) |
| **n8n Community Node** (`n8n-nodes-loginwa`) | n8n / TypeScript | Official n8n node (`usableAsTool: true`) + webhook trigger with HMAC verification (`npm install n8n-nodes-loginwa`) | [`satuapps/n8n-nodes-loginwa`](https://github.com/satuapps/n8n-nodes-loginwa) |
| **WooCommerce Plugin** (`loginwa-woocommerce`) | WordPress / PHP 8+ | Installable HPOS-compatible plugin ZIP for automatic order notifications, courier/resi tracking box, admin alerts, and EN/ID presets | [`satuapps/loginwa-woocommerce`](https://github.com/satuapps/loginwa-woocommerce) |
| **OTP Widget Snippet** | HTML / JS | Drop-in browser OTP form example | [`snippet/otp-widget.html`](./snippet/otp-widget.html) |
| **Postman Collection** | Postman v2.1 | Ready-to-import collection for OTP, messaging, number check, pairing code, and groups | [`docs/postman/loginwa-api.postman_collection.json`](./docs/postman/loginwa-api.postman_collection.json) |
| **SDK Quick Reference** | Markdown | Compact reference for SDK methods, paths, and error codes | [`docs/sdk.md`](./docs/sdk.md) |

No server source code is included in this repository.

## Production Starter Examples

Ready-to-use templates in [`examples/`](./examples/) for frameworks, e-commerce stores, and low-code automation. Browse more guides at [loginwa.com/integrations](https://loginwa.com/integrations).

| Example | Stack | What It Builds | Path |
|---------|-------|----------------|------|
| **Laravel WhatsApp OTP** | Laravel / PHP | Controller endpoints to start and verify WhatsApp OTP sessions | [`examples/laravel-whatsapp-otp/`](./examples/laravel-whatsapp-otp/) |
| **Next.js WhatsApp OTP** | Next.js App Router / TypeScript | Serverless Route Handler for WhatsApp OTP start and verify | [`examples/nextjs-whatsapp-otp/`](./examples/nextjs-whatsapp-otp/) |
| **WooCommerce Order Notifications** | WordPress / WooCommerce / PHP | Zero-dependency mu-plugin sending WhatsApp updates on order status changes | [`examples/woocommerce-order-notification/`](./examples/woocommerce-order-notification/) |
| **n8n Incoming Webhook Auto-Reply** | n8n / JSON | Importable workflow filtering direct chats and replying via LoginWA | [`examples/n8n-whatsapp-workflow/`](./examples/n8n-whatsapp-workflow/) |
| **Google Sheets + Gemini AI Bot** | Google Apps Script / JS | Log incoming WhatsApp messages to Google Sheets with optional Gemini AI catalog replies | [`examples/google-apps-script-sheets-gemini/`](./examples/google-apps-script-sheets-gemini/) |

## MCP Server (`@loginwa/mcp`)

Give AI coding agents direct WhatsApp capabilities via the Model Context Protocol without hosting your own WhatsApp server.

Tools: `device_status`, `otp_start` / `otp_verify`, `reverse_otp_start` / `reverse_otp_status`, `send_message`, `delete_message`, `get_message`, and broadcast (`list_campaigns`, `get_campaign`, `create_campaign`, `send_campaign`).

```bash
npx -y @loginwa/mcp
```

Set `LOGINWA_API_KEY` from your dashboard and pair a WhatsApp number at [loginwa.com/welcome](https://loginwa.com/welcome). See [`mcp/README.md`](./mcp/README.md) for Cursor, Claude Code, Codex, VS Code, Windsurf, Cline, OpenClaw, and Hermes configurations.

## API Basics

- Base URL (host): `https://api.loginwa.com`
- Versioned API prefix: `https://api.loginwa.com/api/v1` (default in JS, PHP, Android, and MCP; Python defaults to `https://api.loginwa.com` and calls `/api/v1/*` paths)
- Auth: `Authorization: Bearer <YOUR_API_KEY>` (or `X-Api-Key`)
- Content-Type: `application/json`
- Webhooks: signed with HMAC-SHA256 in the `X-LoginWA-Signature` header (`X-LoginWA-Event` carries the event name)
- Full interactive OpenAPI spec: [loginwa.com/reference](https://loginwa.com/reference) and [loginwa.com/docs](https://loginwa.com/docs)

OTP product paths: SDKs call `/api/v1/auth/start` and `/api/v1/auth/verify`. The unversioned `/api/auth/start` and `/api/auth/verify` routes are equivalent for sending and verifying codes; v1 start responses also include `sent_via_engine` and `quota_remaining`, and v1 verify returns `phone` (instead of `phone_number`).

Reverse OTP ("Login with WhatsApp"): `POST /api/v1/auth/reverse/start` returns a `message` (`LOGIN <code>`) and a `wa_link` to your connected number. The user sends the message, LoginWA sends nothing, and you are billed only on success. Poll `GET /api/v1/auth/reverse/{session_id}` or listen for the `otp.verified` webhook. Omit `phone` to accept any sender and get their verified number back; pass `phone` to accept only that number.

## Quick Start

### Python SDK (`loginwa`)

```bash
pip install loginwa
```

```python
import os
from loginwa import LoginWaClient, LoginWaError, verify_webhook_signature

client = LoginWaClient(api_key=os.environ["LOGINWA_API_KEY"])

try:
    client.send_message("6281234567890", "Hello from LoginWA!")
    otp = client.start_otp("6281234567890", country_code="62")
    verified = client.verify_otp(otp["session_id"], "123456")
    print("verified", verified)
except LoginWaError as err:
    print("API error", err.status_code, err.code, err.message)

# Verify X-LoginWA-Signature on incoming webhooks
is_valid = verify_webhook_signature(raw_body, signature_header, os.environ["LOGINWA_WEBHOOK_SECRET"])
```

Full usage and FastAPI webhook example: [`python/README.md`](./python/README.md).

### JavaScript SDK (`@loginwa/sdk`)

```bash
npm install @loginwa/sdk
```

```js
import { LoginWAClient } from '@loginwa/sdk';

const client = new LoginWAClient({ apiKey: process.env.LOGINWA_API_KEY });
try {
  const start = await client.startOtp({ phone: '6281234567890', countryCode: '62' });
  const verify = await client.verifyOtp({ sessionId: start.session_id, otpCode: '123456' });
  console.log('verified', verify);
} catch (err) {
  console.error('OTP error', err?.status, err?.data || err.message);
}

// Reverse OTP: show rev.wa_link as a button (mobile) or QR (desktop)
const rev = await client.startReverseOtp();
const state = await client.getReverseOtp(rev.session_id); // pending | verified | expired | failed
```

Details: [`js/README.md`](./js/README.md).

### PHP SDK (`loginwa/sdk`)

```bash
composer require loginwa/sdk
```

```php
<?php
require __DIR__ . '/vendor/autoload.php';

$client = new LoginWA\SDK\Client(getenv('LOGINWA_API_KEY'));
try {
    $start = $client->startOtp(['phone' => '6281234567890', 'country_code' => '62']);
    $verify = $client->verifyOtp(['session_id' => $start['session_id'], 'otp_code' => '123456']);
    var_dump($verify);
} catch (\LoginWA\SDK\ApiException $e) {
    // HTTP status is in $e->getCode()
    echo 'OTP error: ' . $e->getCode() . ' ' . $e->getMessage();
}

$rev = $client->startReverseOtp(); // show $rev['wa_link'] as a button or QR
$state = $client->getReverseOtp($rev['session_id']); // status: pending|verified|expired|failed
```

Details: [`php/README.md`](./php/README.md).

### Android SDK

Open `android/` in Android Studio to explore the Kotlin library module and runnable sample app. Details: [`android/README.md`](./android/README.md).

### MCP Server (`@loginwa/mcp`)

```bash
cd mcp && npm install && npm run build
# or run directly from npm:
npx -y @loginwa/mcp
```

Set `LOGINWA_API_KEY`. Client setup snippets: [`mcp/README.md`](./mcp/README.md).

### OTP Widget Snippet

Open [`snippet/otp-widget.html`](./snippet/otp-widget.html), configure your API key and Base URL, and embed it in any page. Uses `fetch` to call `/auth/start` and `/auth/verify`.

### Postman Collection

Import [`docs/postman/loginwa-api.postman_collection.json`](./docs/postman/loginwa-api.postman_collection.json), set `base_url` (default `https://api.loginwa.com`) and `api_key`, then run the OTP, messaging, number check, and device flows.

## Common Errors

- `401 unauthorized`: missing or invalid API key.
- `402 subscription_suspended`: inactive, suspended, or past-due subscription.
- `422 invalid_code` | `expired` | `blocked`: OTP verification failed.
- `429 quota_exceeded`: monthly plan quota exceeded.
- `429 rate_limited`: too many requests per minute (`Retry-After` header).
- `404 session_not_found`: reverse OTP session id unknown for this app.
- `503 no_device_connected`: no online WhatsApp device for the app.
- Network/timeout: retry with backoff; each SDK throws with the HTTP status in its error object or exception code.

## Developer Resources

- **Platform & Free Tier**: [loginwa.com](https://loginwa.com) and [loginwa.com/pricing](https://loginwa.com/pricing)
- **Developer Guides**: [loginwa.com/docs](https://loginwa.com/docs)
- **OpenAPI Reference**: [loginwa.com/reference](https://loginwa.com/reference)
- **Framework & No-Code Integrations**: [loginwa.com/integrations](https://loginwa.com/integrations)
- **Free WhatsApp Utilities** (number cleaner, wa.me link generator, calculators): [loginwa.com/tools](https://loginwa.com/tools)

## Download

Packaged ZIP archive: `https://loginwa.com/loginwa-batch1-sdk.zip`

## Changelog

See [`CHANGELOG.md`](./CHANGELOG.md).

## Support

Questions or feedback: dev@loginwa.com
