import React from 'react';
import { useAuth } from '../context/AuthContext';
import { UserCheck, Shield, User, GraduationCap, Briefcase } from 'lucide-react';

export const RoleSwitcher: React.FC = () => {
  const { user, demoAccounts, switchRole } = useAuth();

  const getRoleIcon = (role: string) => {
    switch (role) {
      case 'student': return <GraduationCap size={16} />;
      case 'parent': return <User size={16} />;
      case 'teacher': return <UserCheck size={16} />;
      case 'principal': return <Shield size={16} />;
      default: return <Briefcase size={16} />;
    }
  };

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(0,0,0,0.3)', padding: '4px', borderRadius: '12px', border: '1px solid rgba(255,255,255,0.08)' }}>
      <span style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-muted)', paddingLeft: '8px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Demo Identity:</span>
      <div style={{ display: 'flex', gap: '4px' }}>
        {demoAccounts.map((acc) => {
          const isActive = user?.custom_id === acc.custom_id;
          return (
            <button
              key={acc.custom_id}
              onClick={() => switchRole(acc.custom_id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '6px 12px',
                borderRadius: '8px',
                fontSize: '0.8rem',
                fontWeight: isActive ? 700 : 500,
                background: isActive ? 'var(--primary-gradient)' : 'transparent',
                color: isActive ? '#fff' : 'var(--text-muted)',
                boxShadow: isActive ? '0 4px 12px rgba(99, 102, 241, 0.4)' : 'none',
                opacity: isActive ? 1 : 0.75,
              }}
              title={`${acc.full_name} (${acc.role.toUpperCase()})`}
            >
              {getRoleIcon(acc.role)}
              <span>{acc.role.charAt(0).toUpperCase() + acc.role.slice(1)}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
