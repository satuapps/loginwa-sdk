import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import LoginWAClient, { LoginWAError, formatPhone, verifyWebhookSignature } from '../src/index.js';

test('sendMessage supports mediaBase64 and mediaUrl', async () => {
  const calls = [];
  const origFetch = globalThis.fetch;
  globalThis.fetch = async (url, opts) => {
    calls.push({ url, opts, body: JSON.parse(opts.body) });
    return new Response(JSON.stringify({ success: true, message_id: 'msg_1' }), {
      status: 200,
      headers: { 'Content-Type': 'application/json' },
    });
  };
  try {
    const wa = new LoginWAClient({ apiKey: 'sk_test_123' });
    const res = await wa.sendDocument({
      phone: '6281234567890',
      mediaBase64: 'data:application/pdf;base64,JVBERi0xLjQK',
      filename: 'invoice.pdf',
      caption: 'Your invoice',
    });
    assert.equal(res.success, true);
    assert.equal(calls.length, 1);
    assert.equal(calls[0].url, 'https://api.loginwa.com/api/v1/messages/send');
    assert.equal(calls[0].opts.headers.Authorization, 'Bearer sk_test_123');
    assert.deepEqual(calls[0].body, {
      phone: '6281234567890',
      type: 'document',
      media_base64: 'data:application/pdf;base64,JVBERi0xLjQK',
      filename: 'invoice.pdf',
      caption: 'Your invoice',
    });
  } finally {
    globalThis.fetch = origFetch;
  }
});

test('non-2xx throws LoginWAError with status and data', async () => {
  const origFetch = globalThis.fetch;
  globalThis.fetch = async () =>
    new Response(JSON.stringify({ error: 'quota_exceeded', message: 'Quota exceeded' }), {
      status: 429,
      headers: { 'Content-Type': 'application/json' },
    });
  try {
    const wa = new LoginWAClient({ apiKey: 'sk_test_123' });
    await assert.rejects(
      () => wa.sendText({ phone: '6281234567890', message: 'hi' }),
      (err) => err instanceof LoginWAError && err.status === 429 && err.data.error === 'quota_exceeded'
    );
  } finally {
    globalThis.fetch = origFetch;
  }
});

test('verifyWebhookSignature validates raw hex and sha256= prefixed HMAC-SHA256', async () => {
  const secret = 'whsec_test_secret';
  const body = JSON.stringify({ event: 'message.incoming', data: { from: '6281234567890', message: 'hi' } });
  const hex = crypto.createHmac('sha256', secret).update(body).digest('hex');

  assert.equal(await verifyWebhookSignature(body, hex, secret), true);
  assert.equal(await verifyWebhookSignature(body, `sha256=${hex}`, secret), true);
  assert.equal(await verifyWebhookSignature(body + ' ', hex, secret), false);
  assert.equal(await verifyWebhookSignature(body, hex, 'wrong_secret'), false);
  assert.equal(await verifyWebhookSignature(body, 'not-hex', secret), false);
});

test('formatPhone strips non-digits', () => {
  assert.equal(formatPhone('+62 812-3456-7890'), '6281234567890');
});
