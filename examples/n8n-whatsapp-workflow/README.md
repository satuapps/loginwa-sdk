# LoginWA + n8n Starter Workflow

Importable n8n workflow to receive incoming WhatsApp messages via LoginWA webhook, filter out group chats, and reply via `POST https://api.loginwa.com/api/v1/messages/send` without running Evolution API or WAHA Docker containers.

## How to Use

1. In n8n, open **Workflows > Import from File** and select [`workflow.json`](./workflow.json).
2. Replace `YOUR_LOGINWA_SECRET_KEY` in the **Reply via LoginWA** node with your LoginWA app Secret Key (or move it to an n8n Header Auth credential).
3. Activate the workflow and copy the **Production URL** (`/webhook/loginwa-incoming`) from the **LoginWA Webhook** node.
4. Register that Production URL in **LoginWA Dashboard > App > Webhooks**.

## Guides

- English guide: https://loginwa.com/blog/whatsapp-api-n8n-make-integration
- Indonesian guide: https://loginwa.com/blog/integrasi-whatsapp-api-n8n-make
- Managed vs Self-Hosted: https://loginwa.com/vs/evolution-api
