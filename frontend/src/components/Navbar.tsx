import React from 'react';
import { useAuth } from '../context/AuthContext';
import { RoleSwitcher } from './RoleSwitcher';
import { LanguageSelector } from './LanguageSelector';
import { GraduationCap, Terminal, Sparkles } from 'lucide-react';

export const Navbar: React.FC = () => {
  const { user, isObservabilityOpen, setIsObservabilityOpen } = useAuth();

  const getRoleBadgeClass = (role?: string) => {
    switch (role) {
      case 'student': return 'badge-student';
      case 'parent': return 'badge-parent';
      case 'teacher': return 'badge-teacher';
      case 'principal': return 'badge-principal';
      default: return 'badge-student';
    }
  };

  return (
    <nav className="glass-card" style={{
      margin: '16px 20px 0 20px',
      padding: '12px 24px',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      borderRadius: '16px'
    }}>
      {/* Brand Header */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{
          width: '40px',
          height: '40px',
          borderRadius: '12px',
          background: 'var(--primary-gradient)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          boxShadow: '0 4px 14px rgba(99,102,241,0.5)'
        }}>
          <GraduationCap size={22} color="#fff" />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <h1 style={{ fontSize: '1.25rem', fontWeight: 800 }} className="gradient-text">XYZ AI</h1>
            <span style={{ fontSize: '0.65rem', background: 'rgba(217,70,239,0.2)', color: '#f0abfc', padding: '2px 6px', borderRadius: '4px', border: '1px solid rgba(217,70,239,0.4)', fontWeight: 700 }}>
              MVP PROD
            </span>
          </div>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Human-Like AI School Assistant</p>
        </div>
      </div>

      {/* Role Switcher & Controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <RoleSwitcher />
        <LanguageSelector />

        {/* User Role Badge */}
        {user && (
          <div className={`badge ${getRoleBadgeClass(user.role)}`}>
            <Sparkles size={12} />
            <span>{user.full_name} ({user.custom_id})</span>
          </div>
        )}

        {/* Dev Observability Drawer Button */}
        <button
          onClick={() => setIsObservabilityOpen(!isObservabilityOpen)}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            padding: '8px 12px',
            borderRadius: '10px',
            background: isObservabilityOpen ? 'rgba(6, 182, 212, 0.25)' : 'rgba(255,255,255,0.06)',
            border: isObservabilityOpen ? '1px solid #06b6d4' : '1px solid rgba(255,255,255,0.1)',
            color: isObservabilityOpen ? '#67e8f9' : 'var(--text-muted)',
            fontSize: '0.8rem',
            fontWeight: 600
          }}
          title="Toggle AI Pipeline Traces"
        >
          <Terminal size={14} />
          <span>Pipeline Trace</span>
        </button>
      </div>
    </nav>
  );
};
