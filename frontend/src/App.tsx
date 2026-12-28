import React from 'react';
import { CertificateDashboard } from './components/CertificateDashboard';
import { CertificateForm } from './components/CertificateForm';
import { ShieldCheck } from 'lucide-react';

const App: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-4 md:p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        <header className="flex items-center gap-3 mb-8">
          <div className="bg-blue-600 p-2 rounded-lg">
            <ShieldCheck className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-gray-900">CertManager</h1>
            <p className="text-gray-500">Let's Encrypt Certificate Administration</p>
          </div>
        </header>

        <div className="grid grid-cols-1 gap-8">
          <CertificateForm />
          <CertificateDashboard />
        </div>
      </div>
    </div>
  );
};

export default App;
