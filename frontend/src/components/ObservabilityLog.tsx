import React from 'react';
import { useAuth } from '../context/AuthContext';
import { Terminal, Shield, CheckCircle, AlertTriangle, XCircle, X } from 'lucide-react';

export const ObservabilityLog: React.FC = () => {
  const { activeTraceLogs, isObservabilityOpen, setIsObservabilityOpen, user } = useAuth();

  if (!isObservabilityOpen) return null;

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'SUCCESS': return <CheckCircle size={14} color="var(--accent-emerald)" />;
      case 'WARNING': return <AlertTriangle size={14} color="var(--accent-amber)" />;
      case 'BLOCKED': 
      case 'DENIED': return <XCircle size={14} color="var(--accent-rose)" />;
      default: return <Terminal size={14} color="var(--primary)" />;
    }
  };

  return (
    <div style={{
      position: 'fixed',
      right: 0, top: 0, bottom: 0,
      width: '420px',
      background: 'rgba(10, 14, 26, 0.95)',
      backdropFilter: 'blur(20px)',
      borderLeft: '1px solid var(--border-color)',
      boxShadow: '-8px 0 32px rgba(0,0,0,0.6)',
      zIndex: 900,
      display: 'flex',
      flexDirection: 'column',
      padding: '20px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', paddingBottom: '12px', borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Terminal size={18} color="var(--accent-cyan)" />
          <h3 style={{ fontSize: '1rem', color: '#fff', fontWeight: 700 }}>AI Pipeline Observability Drawer</h3>
        </div>
        <button onClick={() => setIsObservabilityOpen(false)} style={{ background: 'none', color: 'var(--text-muted)' }}>
          <X size={18} />
        </button>
      </div>

      <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginBottom: '12px', background: 'rgba(255,255,255,0.04)', padding: '8px 12px', borderRadius: '8px', border: '1px solid rgba(255,255,255,0.06)' }}>
        <div>Session Identity: <strong style={{ color: '#fff' }}>{user?.custom_id}</strong> ({user?.role.toUpperCase()})</div>
        <div>Security Engine: <strong style={{ color: 'var(--accent-emerald)' }}>Active & Enforced</strong></div>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px', paddingRight: '4px' }}>
        {activeTraceLogs.length === 0 ? (
          <div style={{ textAlign: 'center', color: 'var(--text-dim)', padding: '40px 0', fontSize: '0.85rem' }}>
            Send a query in chat to inspect live AI pipeline execution traces...
          </div>
        ) : (
          activeTraceLogs.map((log, idx) => (
            <div key={idx} style={{
              background: log.status === 'BLOCKED' || log.status === 'DENIED' ? 'rgba(244, 63, 94, 0.1)' : 'rgba(18, 26, 44, 0.6)',
              border: `1px solid ${log.status === 'BLOCKED' || log.status === 'DENIED' ? 'rgba(244, 63, 94, 0.3)' : 'rgba(255,255,255,0.08)'}`,
              borderRadius: '10px',
              padding: '12px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
                {getStatusIcon(log.status)}
                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#fff' }}>{log.step}</div>
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)', fontFamily: 'monospace', wordBreak: 'break-word' }}>
                {log.details}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
