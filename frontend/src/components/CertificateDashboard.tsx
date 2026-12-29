import React, { useEffect, useState } from 'react';
import { api, Certificate } from '../services/api';
import { RefreshCw, ShieldCheck, ShieldAlert, Clock } from 'lucide-react';

export const CertificateDashboard: React.FC = () => {
  const [certs, setCerts] = useState<Certificate[]>([]);
  const [loading, setLoading] = useState(true);

  const loadCerts = async () => {
    setLoading(true);
    try {
      const data = await api.getCertificates();
      setCerts(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadCerts(); }, []);

  const handleRenew = async (id: string) => {
    try {
      await api.renewCertificate(id);
      alert('Renewal started!');
      loadCerts();
    } catch (err) {
      alert('Error: ' + (err as Error).message);
    }
  };

  const handleRevoke = async (id: string) => {
    if (!window.confirm('Are you sure you want to revoke this certificate? This action cannot be undone.')) {
      return;
    }
    try {
      await api.revokeCertificate(id);
      alert('Certificate revoked successfully!');
      loadCerts();
    } catch (err) {
      alert('Error: ' + (err as Error).message);
    }
  };

  const getStatusBadge = (status: string) => {
    const styles: Record<string, string> = {
      valid: 'bg-green-100 text-green-800',
      pending: 'bg-yellow-100 text-yellow-800',
      expired: 'bg-red-100 text-red-800',
      failed: 'bg-gray-100 text-gray-800',
      revoked: 'bg-purple-100 text-purple-800',
    };
    return <span className={`px-2 py-1 rounded-full text-xs font-medium ${styles[status] || styles.failed}`}>{status}</span>;
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">Managed Certificates</h2>
        <button 
          onClick={loadCerts} 
          className="p-2 hover:bg-gray-100 rounded-full transition-colors"
          title="Refresh"
        >
          <RefreshCw className={`w-5 h-5 text-gray-600 ${loading ? 'animate-spin' : ''}`} />
        </button>
      </div>

      {loading ? (
        <div className="text-center py-10 text-gray-500">Loading certificates...</div>
      ) : (
        <div className="overflow-x-auto bg-white rounded-lg shadow-sm border border-gray-200">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-gray-50 border-b border-gray-200">
                <th className="p-4 text-sm font-semibold text-gray-600">Domain</th>
                <th className="p-4 text-sm font-semibold text-gray-600">Status</th>
                <th className="p-4 text-sm font-semibold text-gray-600">Challenge</th>
                <th className="p-4 text-sm font-semibold text-gray-600">Expires</th>
                <th className="p-4 text-sm font-semibold text-gray-600 text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {certs.length === 0 ? (
                <tr>
                  <td colSpan={5} className="p-8 text-center text-gray-400">No certificates found.</td>
                </tr>
              ) : (
                certs.map((cert) => (
                  <tr key={cert.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                    <td className="p-4 font-medium text-gray-800">{cert.domain}</td>
                    <td className="p-4">{getStatusBadge(cert.status)}</td>
                    <td className="p-4 text-sm text-gray-600">{cert.challenge_type}</td>
                    <td className="p-4 text-sm text-gray-600">
                      {cert.expiry_date ? new Date(cert.expiry_date).toLocaleDateString() : 'N/A'}
                    </td>
                    <td className="p-4 text-right">
                      <div className="flex justify-end gap-3">
                        <button 
                          onClick={() => handleRenew(cert.id)}
                          className="text-blue-600 hover:text-blue-800 text-sm font-medium underline underline-offset-4"
                        >
                          Renew Now
                        </button>
                        <button 
                          onClick={() => handleRevoke(cert.id)}
                          className="text-red-600 hover:text-red-800 text-sm font-medium underline underline-offset-4"
                        >
                          Revoke
                        </button>
                        <div className="flex gap-2">
                          <a 
                            href={`/api/certificates/${cert.id}/download/combined`} 
                            download 
                            className="text-blue-600 hover:text-blue-800 text-xs bg-blue-50 px-2 py-1 rounded border border-blue-300 font-semibold"
                          >
                            Combined
                          </a>
                          <a 
                            href={`/api/certificates/${cert.id}/download/fullchain`} 
                            download 
                            className="text-gray-600 hover:text-gray-800 text-xs bg-gray-100 px-2 py-1 rounded border border-gray-300"
                          >
                            Fullchain
                          </a>
                          <a 
                            href={`/api/certificates/${cert.id}/download/privkey`} 
                            download 
                            className="text-gray-600 hover:text-gray-800 text-xs bg-gray-100 px-2 py-1 rounded border border-gray-300"
                          >
                            Privkey
                          </a>
                        </div>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
