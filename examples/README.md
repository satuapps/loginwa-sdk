# LoginWA Production Starter Examples

Copy-paste starter templates for integrating the [LoginWA](https://loginwa.com) WhatsApp API and OTP platform into popular web frameworks, e-commerce stores, and automation tools.

Every template calls the hosted LoginWA API (`https://api.loginwa.com`) directly with zero VPS or Docker container maintenance.

## Starter Templates

| Template | Stack | Use Case | Path |
|----------|-------|----------|------|
| Laravel WhatsApp OTP | Laravel / PHP | Start and verify WhatsApp OTP sessions in two controller actions | [`laravel-whatsapp-otp/`](./laravel-whatsapp-otp/) |
| Next.js WhatsApp OTP | Next.js App Router / TypeScript | Single serverless Route Handler for OTP start and verification | [`nextjs-whatsapp-otp/`](./nextjs-whatsapp-otp/) |
| WooCommerce Order Notifications | WordPress / WooCommerce / PHP | Drop-in mu-plugin sending WhatsApp updates on order status changes | [`woocommerce-order-notification/`](./woocommerce-order-notification/) |
| n8n Incoming Webhook Auto-Reply | n8n / Low-Code JSON | Importable workflow filtering direct messages and replying via LoginWA | [`n8n-whatsapp-workflow/`](./n8n-whatsapp-workflow/) |
| Google Sheets + Gemini AI Bot | Google Apps Script / JavaScript | Log WhatsApp inbox rows to Google Sheets with optional Gemini AI replies | [`google-apps-script-sheets-gemini/`](./google-apps-script-sheets-gemini/) |

## Prerequisites

1. Create a free account at [loginwa.com](https://loginwa.com) (includes 100 free messages/month).
2. Connect your WhatsApp number in the dashboard at [loginwa.com/welcome](https://loginwa.com/welcome).
3. Copy your app's Secret API Key into the environment variable or config file documented in each template's README. Never commit real API keys to git.

## More Resources

- Integration Guides: [loginwa.com/integrations](https://loginwa.com/integrations)
- API Documentation: [loginwa.com/docs](https://loginwa.com/docs)
- Plans & Pricing: [loginwa.com/pricing](https://loginwa.com/pricing)
