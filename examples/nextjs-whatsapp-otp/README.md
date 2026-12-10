# LoginWA WhatsApp OTP Starter (Next.js App Router)

Single Next.js App Router handler (`app/api/whatsapp-otp/route.ts`) for starting and verifying WhatsApp OTP sessions via LoginWA.

## Setup

1. Sign up free at [loginwa.com/auth/otp](https://loginwa.com/auth/otp) and link your WhatsApp number.
2. Add `LOGINWA_SECRET_KEY=sec_...` to `.env.local`.
3. Copy [`route.ts`](./route.ts) to `app/api/whatsapp-otp/route.ts`.
4. `POST /api/whatsapp-otp` with `{"phone":"6281234567890"}` to start, then `{"session_id":"...","otp_code":"123456"}` to verify.

Docs: https://loginwa.com/blog/send-otp-via-whatsapp-api
