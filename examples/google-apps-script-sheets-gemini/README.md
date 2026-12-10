# LoginWA + Google Sheets + Gemini AI (Google Apps Script)

Log incoming WhatsApp messages into Google Sheets and optionally auto-reply using Google Gemini AI grounded in your `Katalog` tab, with zero VPS cost.

LoginWA natively accepts Google Apps Script's post-execution `HTTP 302` echo redirect (`script.googleusercontent.com`), so webhooks succeed on the first attempt with no duplicate rows.

## Quick Setup (3 Minutes)

1. Sign up free at [loginwa.com](https://loginwa.com/auth/otp) (100 messages/month free, paid plans from $1 / Rp15.000) and link your WhatsApp number.
2. Create a Google Sheet with two tabs: `Inbox` and `Katalog`.
3. Open **Extensions > Apps Script**, paste [`Code.gs`](./Code.gs), and save.
4. Go to **Project Settings > Script Properties** and add:
   - `LOGINWA_API_KEY`: your LoginWA app Secret Key
   - `GEMINI_API_KEY` *(optional)*: your Google AI Studio key to enable AI auto-replies
5. Click **Deploy > New deployment > Web app**:
   - Execute as: **Me**
   - Who has access: **Anyone**
6. Copy the `/exec` URL and register it in **LoginWA Dashboard > App > Webhooks**.

## Useful Links

- Full Indonesian Guide: https://loginwa.com/blog/whatsapp-ke-google-sheets-apps-script
- Full English Guide: https://loginwa.com/blog/whatsapp-to-google-sheets-apps-script
- Free WhatsApp Number Cleaner: https://loginwa.com/tools/wa-number-cleaner
