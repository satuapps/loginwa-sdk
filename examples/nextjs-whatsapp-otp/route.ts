import { NextRequest, NextResponse } from 'next/server';

/**
 * Minimal Next.js App Router endpoint for WhatsApp OTP via LoginWA.
 * Place in: app/api/whatsapp-otp/route.ts
 * Env: LOGINWA_SECRET_KEY=sec_your_key_here
 */
export async function POST(req: NextRequest) {
  const apiKey = process.env.LOGINWA_SECRET_KEY;
  if (!apiKey) {
    return NextResponse.json({ error: 'LOGINWA_SECRET_KEY is not configured' }, { status: 500 });
  }

  const body = await req.json();
  const otpCode = body?.otp_code ?? body?.code;
  const isVerify = Boolean(body?.session_id && otpCode);
  const endpoint = isVerify
    ? 'https://api.loginwa.com/api/v1/auth/verify'
    : 'https://api.loginwa.com/api/v1/auth/start';

  const upstream = await fetch(endpoint, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${apiKey}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(
      isVerify
        ? { session_id: String(body.session_id), otp_code: String(otpCode) }
        : { phone: String(body.phone || '') }
    )
  });

  const payload = await upstream.json();
  return NextResponse.json(payload, { status: upstream.status });
}
