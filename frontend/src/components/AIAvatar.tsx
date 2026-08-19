import React from 'react';
import { useAuth } from '../context/AuthContext';
import { Bot, Mic, Volume2 } from 'lucide-react';

export const AIAvatar: React.FC = () => {
  const { avatarState, user } = useAuth();

  const getStatusLabel = () => {
    switch (avatarState) {
      case 'listening': return 'Listening...';
      case 'speaking': return 'XYZ AI Speaking...';
      default: return 'XYZ AI Ready';
    }
  };

  const getBorderColor = () => {
    switch (avatarState) {
      case 'listening': return 'var(--accent-cyan)';
      case 'speaking': return '#d946ef';
      default: return 'var(--primary)';
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px', padding: '16px', borderRadius: '16px', background: 'rgba(0,0,0,0.2)', border: '1px solid rgba(255,255,255,0.06)' }}>
      <div 
        style={{
          position: 'relative',
          width: '90px',
          height: '90px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(99,102,241,0.25) 0%, rgba(10,14,26,0.9) 80%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          border: `2px solid ${getBorderColor()}`,
          boxShadow: avatarState === 'speaking' ? '0 0 24px rgba(217, 70, 239, 0.5)' : avatarState === 'listening' ? '0 0 24px rgba(6, 182, 212, 0.5)' : '0 0 12px rgba(99, 102, 241, 0.2)',
          transition: 'all 0.3s ease'
        }}
        className={avatarState === 'speaking' ? 'avatar-speaking-glow' : ''}
      >
        {/* Animated Avatar Face / Icon */}
        <svg width="54" height="54" viewBox="0 0 100 100" fill="none">
          <circle cx="50" cy="50" r="45" fill="#1e1b4b" stroke="#6366f1" strokeWidth="3" />
          
          {/* Eyes */}
          <ellipse cx="35" cy="42" rx="6" ry={avatarState === 'speaking' ? "8" : "6"} fill={avatarState === 'listening' ? '#06b6d4' : '#818cf8'} />
          <ellipse cx="65" cy="42" rx="6" ry={avatarState === 'speaking' ? "8" : "6"} fill={avatarState === 'listening' ? '#06b6d4' : '#818cf8'} />
          <circle cx="37" cy="40" r="2" fill="#ffffff" />
          <circle cx="67" cy="40" r="2" fill="#ffffff" />

          {/* Smile / Mouth expression */}
          {avatarState === 'speaking' ? (
            <path d="M 35 62 Q 50 78 65 62" fill="none" stroke="#f0abfc" strokeWidth="4" strokeLinecap="round" />
          ) : avatarState === 'listening' ? (
            <path d="M 38 65 Q 50 60 62 65" fill="none" stroke="#06b6d4" strokeWidth="4" strokeLinecap="round" />
          ) : (
            <path d="M 36 63 Q 50 72 64 63" fill="none" stroke="#818cf8" strokeWidth="3.5" strokeLinecap="round" />
          )}
        </svg>

        {/* Status Indicator Icon Badge */}
        <div style={{
          position: 'absolute',
          bottom: '-4px',
          right: '-4px',
          width: '28px',
          height: '28px',
          borderRadius: '50%',
          background: avatarState === 'speaking' ? '#d946ef' : avatarState === 'listening' ? '#06b6d4' : '#6366f1',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#fff',
          boxShadow: '0 2px 8px rgba(0,0,0,0.5)'
        }}>
          {avatarState === 'speaking' ? <Volume2 size={14} /> : avatarState === 'listening' ? <Mic size={14} /> : <Bot size={14} />}
        </div>
      </div>

      <div style={{ textAlign: 'center' }}>
        <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-main)' }}>XYZ AI Assistant</div>
        <div style={{ fontSize: '0.75rem', fontWeight: 600, color: avatarState === 'speaking' ? '#f0abfc' : avatarState === 'listening' ? '#06b6d4' : 'var(--text-muted)' }}>
          {getStatusLabel()}
        </div>
      </div>

      {/* Audio Waves when Speaking */}
      {avatarState === 'speaking' && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '4px', height: '24px' }}>
          <div style={{ width: '4px', background: '#d946ef', borderRadius: '4px', animation: 'waveSpeaking 0.6s infinite ease-in-out' }}></div>
          <div style={{ width: '4px', background: '#8b5cf6', borderRadius: '4px', animation: 'waveSpeaking 0.8s infinite ease-in-out 0.2s' }}></div>
          <div style={{ width: '4px', background: '#06b6d4', borderRadius: '4px', animation: 'waveSpeaking 0.5s infinite ease-in-out 0.4s' }}></div>
          <div style={{ width: '4px', background: '#d946ef', borderRadius: '4px', animation: 'waveSpeaking 0.7s infinite ease-in-out 0.1s' }}></div>
        </div>
      )}
    </div>
  );
};
