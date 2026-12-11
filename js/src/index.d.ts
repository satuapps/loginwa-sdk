export class LoginWAError extends Error {
  status: number;
  data: any;
  constructor(message: string, status: number, data?: any);
}

export interface LoginWAClientOptions {
  apiKey: string;
  baseUrl?: string;
}

export interface SendMessageParams {
  phone: string;
  message?: string;
  type?: 'text' | 'image' | 'video' | 'document' | 'audio';
  mediaUrl?: string;
  mediaBase64?: string;
  caption?: string;
  filename?: string;
  mimetype?: string;
  ptt?: boolean;
  deviceId?: string;
  meta?: Record<string, any>;
  replyTo?: string | { id: string; remote_jid?: string; from_me?: boolean };
}

export class LoginWAClient {
  apiKey: string;
  baseUrl: string;
  constructor(options: LoginWAClientOptions);
  _get(path: string, query?: Record<string, any>): Promise<any>;
  _post(path: string, body?: Record<string, any>): Promise<any>;
  _put(path: string, body?: Record<string, any>): Promise<any>;
  _delete(path: string): Promise<any>;
  startOtp(params: { phone: string; countryCode?: string; otpLength?: number; messageTemplate?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  verifyOtp(params: { sessionId: string; otpCode: string }): Promise<any>;
  startReverseOtp(params?: { phone?: string; countryCode?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  getReverseOtp(sessionId: string): Promise<any>;
  sendMessage(params: SendMessageParams): Promise<any>;
  sendText(params: { phone: string; message: string; deviceId?: string; meta?: Record<string, any>; replyTo?: SendMessageParams['replyTo'] }): Promise<any>;
  deleteMessage(params: { messageId: string; phone: string; deviceId?: string }): Promise<any>;
  getMessage(messageId: string): Promise<any>;
  sendImage(params: { phone: string; mediaUrl?: string; mediaBase64?: string; caption?: string; filename?: string; mimetype?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  sendVideo(params: { phone: string; mediaUrl?: string; mediaBase64?: string; caption?: string; filename?: string; mimetype?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  sendDocument(params: { phone: string; mediaUrl?: string; mediaBase64?: string; filename?: string; caption?: string; mimetype?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  sendAudio(params: { phone: string; mediaUrl?: string; mediaBase64?: string; ptt?: boolean; filename?: string; mimetype?: string; deviceId?: string; meta?: Record<string, any> }): Promise<any>;
  checkNumbers(params: { phones: string[]; deviceId?: string }): Promise<any>;
  listDevices(): Promise<any>;
  createDevice(params?: { label?: string }): Promise<any>;
  getDevice(deviceId: string): Promise<any>;
  deleteDevice(deviceId: string): Promise<any>;
  refreshQr(deviceId: string): Promise<any>;
  requestPairingCode(deviceId: string, phone: string): Promise<any>;
  listGroups(deviceId: string): Promise<any>;
  listWebhooks(): Promise<any>;
  createWebhook(params: { url: string; events?: string[]; secret?: string; retryCount?: number }): Promise<any>;
  getWebhook(id: string | number): Promise<any>;
  updateWebhook(id: string | number, params?: { url?: string; events?: string[]; active?: boolean; secret?: string; retryCount?: number }): Promise<any>;
  deleteWebhook(id: string | number): Promise<any>;
  regenerateWebhookSecret(id: string | number): Promise<any>;
  testWebhook(id: string | number): Promise<any>;
  listCampaigns(params?: { page?: number }): Promise<any>;
  createCampaign(params: { name: string; message: string; contacts: Array<{ phone: string; name?: string; variables?: Record<string, any> }>; mediaUrl?: string; mediaType?: 'image' | 'document' | 'video' | 'audio'; delaySeconds?: number; scheduleAt?: string }): Promise<any>;
  getCampaign(campaignId: string): Promise<any>;
  sendCampaign(campaignId: string): Promise<any>;
  pauseCampaign(campaignId: string): Promise<any>;
  resumeCampaign(campaignId: string): Promise<any>;
  deleteCampaign(campaignId: string): Promise<any>;
  getCampaignContacts(campaignId: string, opts?: { status?: 'pending' | 'sending' | 'sent' | 'failed' }): Promise<any>;
  listIpWhitelist(): Promise<any>;
  addIp(params: { ipAddress: string; label?: string }): Promise<any>;
  removeIp(id: string | number): Promise<any>;
  setIpRestriction(enabled: boolean): Promise<any>;
}

export function formatPhone(phone?: string): string;
export function verifyWebhookSignature(rawBody: string | Uint8Array, signatureHeader: string, secret: string): Promise<boolean>;
export default LoginWAClient;
