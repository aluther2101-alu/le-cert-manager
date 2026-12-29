const API_BASE_URL = '/api';

export interface Certificate {
  id: string;
  domain: string;
  expiry_date: string | null;
  status: 'pending' | 'valid' | 'expired' | 'failed' | 'revoked';
  last_renewal: string;
  challenge_type: 'http-01' | 'dns-01';
}

export interface RequestCertPayload {
  domain: string;
  email: string;
  challenge_type: 'http-01' | 'dns-01';
}

export const api = {
  async getCertificates(): Promise<Certificate[]> {
    const res = await fetch(`${API_BASE_URL}/certificates/`);
    if (!res.ok) throw new Error('Failed to fetch certificates');
    return res.json();
  },

  async requestCertificate(data: RequestCertPayload) {
    const res = await fetch(`${API_BASE_URL}/certificates/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!res.ok) throw new Error('Failed to request certificate');
    return res.json();
  },

  async renewCertificate(id: string) {
    const res = await fetch(`${API_BASE_URL}/certificates/${id}/renew`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to renew certificate');
    return res.json();
  },

  async revokeCertificate(id: string) {
    const res = await fetch(`${API_BASE_URL}/certificates/${id}/revoke`, {
      method: 'POST',
    });
    if (!res.ok) throw new Error('Failed to revoke certificate');
    return res.json();
  },
};
