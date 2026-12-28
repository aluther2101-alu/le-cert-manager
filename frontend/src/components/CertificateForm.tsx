import React, { useState } from 'react';
import { api, RequestCertPayload } from '../services/api';

export const CertificateForm: React.FC = () => {
  const [formData, setFormData] = useState<RequestCertPayload>({
    domain: '',
    email: '',
    challenge_type: 'http-01',
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.requestCertificate(formData);
      alert('Certificate request submitted successfully!');
      setFormData({ domain: '', email: '', challenge_type: 'http-01' });
    } catch (err) {
      alert('Error: ' + (err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-lg shadow-sm border border-gray-200 space-y-4">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Request New Certificate</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Domain</label>
          <input
            type="text"
            required
            className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 outline-none"
            placeholder="example.com"
            value={formData.domain}
            onChange={(e) => setFormData({ ...formData, domain: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Admin Email</label>
          <input
            type="email"
            required
            className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 outline-none"
            placeholder="admin@example.com"
            value={formData.email}
            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Challenge Type</label>
          <select
            className="w-full p-2 border rounded-md focus:ring-2 focus:ring-blue-500 outline-none"
            value={formData.challenge_type}
            onChange={(e) => setFormData({ ...formData, challenge_type: e.target.value as any })}
          >
            <option value="http-01">HTTP-01 (Standalone)</option>
            <option value="dns-01">DNS-01 (Manual/API)</option>
          </select>
        </div>
      </div>
      <button
        type="submit"
        disabled={loading}
        className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:bg-blue-300 transition-colors font-medium"
      >
        {loading ? 'Processing...' : 'Request Certificate'}
      </button>
    </form>
  );
};
