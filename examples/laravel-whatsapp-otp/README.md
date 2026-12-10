# LoginWA WhatsApp OTP Starter (Laravel)

Minimal Laravel controller showing how to send and verify WhatsApp OTP codes with LoginWA (`POST /api/v1/auth/start` and `POST /api/v1/auth/verify`).

## Setup

1. Create a free LoginWA account at [loginwa.com/auth/otp](https://loginwa.com/auth/otp) (100 messages/month free, paid plans from $1 / Rp15.000).
2. Add `LOGINWA_SECRET_KEY=sec_...` to `.env` and map it in `config/services.php`.
3. Copy [`WhatsAppOtpController.php`](./WhatsAppOtpController.php) into `app/Http/Controllers/`.
4. Register `POST /api/otp/start` and `POST /api/otp/verify` in `routes/api.php`.

Docs: https://loginwa.com/blog/login-otp-whatsapp-laravel
