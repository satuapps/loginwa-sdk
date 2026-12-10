/**
 * LoginWA <-> Google Sheets + Gemini AI Starter (Google Apps Script)
 *
 * Set Script Properties (Project Settings > Script Properties):
 *   LOGINWA_API_KEY = your LoginWA app secret key
 *   GEMINI_API_KEY  = optional, set to enable AI auto-reply from "Katalog" sheet
 *
 * Deploy as Web App:
 *   Execute as: Me
 *   Who has access: Anyone
 *
 * Register the /exec URL in LoginWA Dashboard -> App -> Webhooks.
 * Docs: https://loginwa.com/blog/whatsapp-ke-google-sheets-apps-script
 */

const INBOX_SHEET = 'Inbox';
const CATALOG_SHEET = 'Katalog';

function doPost(e) {
  const payload = JSON.parse((e && e.postData && e.postData.contents) || '{}');
  if (payload.event !== 'message.incoming') {
    return jsonOk();
  }

  const data = payload.data || {};
  const from = String(data.from || '');
  const text = String(data.message || '').trim();
  const msgId = String(data.message_id || '');

  // Deduplicate by message_id (5-minute window)
  const cache = CacheService.getScriptCache();
  if (msgId && cache.get(msgId)) {
    return jsonOk();
  }
  if (msgId) {
    cache.put(msgId, '1', 300);
  }

  // Log incoming message into Inbox sheet
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const inbox = ss.getSheetByName(INBOX_SHEET) || ss.insertSheet(INBOX_SHEET);
  if (inbox.getLastRow() === 0) {
    inbox.appendRow(['Timestamp', 'From', 'Type', 'Message', 'Message ID', 'AI Reply']);
  }

  let reply = '';
  const geminiKey = PropertiesService.getScriptProperties().getProperty('GEMINI_API_KEY');
  if (geminiKey && from && !from.endsWith('@g.us') && text) {
    reply = askGemini(geminiKey, readCatalog(ss), text);
    if (reply) {
      sendWhatsApp(from, reply);
    }
  }

  inbox.appendRow([new Date(), from, data.type || 'text', text, msgId, reply]);
  return jsonOk();
}

function readCatalog(ss) {
  const sheet = ss.getSheetByName(CATALOG_SHEET);
  if (!sheet) return '';
  return sheet.getDataRange().getValues().map((row) => row.join(' | ')).join('\n');
}

function askGemini(apiKey, catalogContext, userMessage) {
  const url =
    'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=' +
    encodeURIComponent(apiKey);
  const prompt = [
    'You are a concise, helpful customer support assistant. Answer using only the catalog below.',
    'If the answer is not in the catalog, politely say a human admin will follow up shortly.',
    '--- CATALOG ---',
    catalogContext || '(empty)',
    '--- CUSTOMER MESSAGE ---',
    userMessage
  ].join('\n');

  const res = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify({ contents: [{ parts: [{ text: prompt }] }] }),
    muteHttpExceptions: true
  });

  const body = JSON.parse(res.getContentText() || '{}');
  const part = body.candidates && body.candidates[0] && body.candidates[0].content && body.candidates[0].content.parts[0];
  return part && part.text ? String(part.text).trim() : '';
}

function sendWhatsApp(phone, message) {
  const apiKey = PropertiesService.getScriptProperties().getProperty('LOGINWA_API_KEY');
  if (!apiKey) {
    throw new Error('Missing Script Property: LOGINWA_API_KEY');
  }

  const res = UrlFetchApp.fetch('https://api.loginwa.com/api/v1/messages/send', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + apiKey },
    payload: JSON.stringify({ phone: String(phone), message: String(message) }),
    muteHttpExceptions: true
  });

  Logger.log(res.getResponseCode() + ' ' + res.getContentText());
  return res.getResponseCode();
}

function jsonOk() {
  return ContentService.createTextOutput(JSON.stringify({ ok: true }))
    .setMimeType(ContentService.MimeType.JSON);
}
