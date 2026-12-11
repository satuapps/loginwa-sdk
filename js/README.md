# @loginwa/sdk

Dependency-free JavaScript and TypeScript SDK for the [LoginWA](https://loginwa.com) WhatsApp API (v1). Works in Node 18+, Cloudflare Workers, Deno, Bun, and modern runtimes using global `fetch` and Web Crypto (`crypto.subtle`).

Covers OTP, Reverse OTP ("Login with WhatsApp"), messaging (text, URL media, and base64 media up to 10 MB), HMAC-SHA256 webhook verification, number check, devices (QR and pairing-code linking, groups), webhooks, broadcast campaigns, and IP whitelist.

- [Website & Free Tier (100 msgs/mo)](https://loginwa.com/pricing)
- [API Documentation](https://loginwa.com/docs)
- [OpenAPI Reference](https://loginwa.com/reference)
- [Integrations & Templates](https://loginwa.com/integrations)

## Install

```bash
npm install @loginwa/sdk
```

## Quick start

```js
import LoginWAClient from '@loginwa/sdk';

const wa = new LoginWAClient({
  apiKey: process.env.LOGINWA_API_KEY,
  // baseUrl: 'https://api.loginwa.com/api/v1' // optional
});

// Plain text
await wa.sendText({ phone: '6281234567890', message: 'Hello from LoginWA!' });

// Image by public URL
await wa.sendImage({
  phone: '6281234567890',
  mediaUrl: 'https://cdn.example.com/promo.jpg',
  caption: 'Promo today!',
});

// PDF invoice directly from base64 (no public file hosting required, up to 10 MB)
await wa.sendDocument({
  phone: '6281234567890',
  mediaBase64: 'data:application/pdf;base64,JVBERi0xLjQK...',
  filename: 'invoice.pdf',
  caption: 'Your invoice is attached.',
});
```

> Keep your API key on the server side. Never ship it to a browser bundle.

## OTP & Reverse OTP

```js
// Standard WhatsApp OTP
const start = await wa.startOtp({ phone: '6281234567890' });
const result = await wa.verifyOtp({ sessionId: start.session_id, otpCode: '123456' });

// Reverse OTP ("Login with WhatsApp" - zero outbound messages)
const rev = await wa.startReverseOtp();
// Show rev.wa_link as a button (mobile) or QR (desktop)
const status = await wa.getReverseOtp(rev.session_id); // pending | verified | expired | failed
```

## Verify Incoming Webhooks (HMAC-SHA256)

```js
import { verifyWebhookSignature } from '@loginwa/sdk';

const isValid = await verifyWebhookSignature(
  rawBody,
  req.headers['x-loginwa-signature'],
  process.env.LOGINWA_WEBHOOK_SECRET
);
```

## Methods

**OTP**
- `startOtp({ phone, countryCode?, otpLength?, messageTemplate?, deviceId?, meta? })`
- `verifyOtp({ sessionId, otpCode })`
- `startReverseOtp({ phone?, countryCode?, deviceId?, meta? })`
- `getReverseOtp(sessionId)`

**Messaging**
- `sendMessage({ phone, message?, type?, mediaUrl?, mediaBase64?, caption?, filename?, mimetype?, ptt?, deviceId?, meta?, replyTo? })`
- `sendText({ phone, message, deviceId?, meta?, replyTo? })`
- `sendImage({ phone, mediaUrl?, mediaBase64?, caption?, filename?, mimetype?, deviceId?, meta? })`
- `sendVideo({ phone, mediaUrl?, mediaBase64?, caption?, filename?, mimetype?, deviceId?, meta? })`
- `sendDocument({ phone, mediaUrl?, mediaBase64?, filename?, caption?, mimetype?, deviceId?, meta? })`
- `sendAudio({ phone, mediaUrl?, mediaBase64?, ptt?, filename?, mimetype?, deviceId?, meta? })`
- `deleteMessage({ messageId, phone, deviceId? })` - revoke an outbound message (no quota)
- `getMessage(messageId)` - status: `queued|sent|delivered|read|failed|revoked`
- `checkNumbers({ phones, deviceId? })` - up to 20 numbers

**Devices**
- `listDevices()`
- `createDevice({ label? })` - returns 202, then poll `getDevice` for the QR
- `getDevice(deviceId)`
- `deleteDevice(deviceId)`
- `refreshQr(deviceId)`
- `requestPairingCode(deviceId, phone)` - link without scanning a QR
- `listGroups(deviceId)` - list WhatsApp groups (`@g.us`)

**Webhooks**
- `listWebhooks()`
- `createWebhook({ url, events?, secret?, retryCount? })`
- `getWebhook(id)`
- `updateWebhook(id, { url?, events?, active?, secret?, retryCount? })`
- `deleteWebhook(id)`
- `regenerateWebhookSecret(id)`
- `testWebhook(id)`

**Broadcast campaigns**
- `listCampaigns({ page? })`
- `createCampaign({ name, message, contacts, mediaUrl?, mediaType?, delaySeconds?, scheduleAt? })`
- `getCampaign(campaignId)`
- `sendCampaign(campaignId)`
- `pauseCampaign(campaignId)`
- `resumeCampaign(campaignId)`
- `deleteCampaign(campaignId)`
- `getCampaignContacts(campaignId, { status? })`

**IP whitelist**
- `listIpWhitelist()`
- `addIp({ ipAddress, label? })`
- `removeIp(id)`
- `setIpRestriction(enabled)`

**Helpers**
- `formatPhone(phone)` - strip everything but digits
- `verifyWebhookSignature(rawBody, signatureHeader, secret)` - async constant-time HMAC-SHA256 verification

## Error handling

Any non-2xx response throws a `LoginWAError`:

```js
import { LoginWAError } from '@loginwa/sdk';

try {
  await wa.sendText({ phone: '6281234567890', message: 'hi' });
} catch (e) {
  if (e instanceof LoginWAError) {
    console.error(e.status, e.message, e.data);
  }
}
```

## License

MIT
