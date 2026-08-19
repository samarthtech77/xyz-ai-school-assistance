import React from 'react';
import { useAuth, LANGUAGES } from '../context/AuthContext';
import { Globe } from 'lucide-react';

export const LanguageSelector: React.FC = () => {
  const { selectedLanguage, setSelectedLanguage } = useAuth();

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(0,0,0,0.3)', padding: '4px 10px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
      <Globe size={16} color="var(--accent-cyan)" />
      <select
        value={selectedLanguage}
        onChange={(e) => setSelectedLanguage(e.target.value)}
        style={{
          background: 'transparent',
          color: 'var(--text-main)',
          border: 'none',
          outline: 'none',
          fontSize: '0.85rem',
          fontWeight: 600,
          cursor: 'pointer',
        }}
      >
        {LANGUAGES.map((lang) => (
          <option key={lang} value={lang} style={{ background: '#0f172a', color: '#fff' }}>
            {lang}
          </option>
        ))}
      </select>
    </div>
  );
};
