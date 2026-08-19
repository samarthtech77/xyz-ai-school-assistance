import React, { useState } from 'react';
import { createSupportRequest } from '../services/api';
import { SupportTicket } from '../types';
import { PhoneCall, ShieldAlert, CheckCircle, X } from 'lucide-react';

interface EscalationModalProps {
  isOpen: boolean;
  type: 'TEACHER_CALL' | 'MANAGEMENT_CALL';
  onClose: () => void;
  onSuccess: (ticket: SupportTicket) => void;
}

export const EscalationModal: React.FC<EscalationModalProps> = ({ isOpen, type, onClose, onSuccess }) => {
  const [topic, setTopic] = useState('');
  const [details, setDetails] = useState('');
  const [loading, setLoading] = useState(false);
  const [ticketResult, setTicketResult] = useState<SupportTicket | null>(null);

  if (!isOpen) return null;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const ticket = await createSupportRequest(
        type, 
        topic || (type === 'TEACHER_CALL' ? 'Teacher Discussion Request' : 'Management Assistance Request'),
        details
      );
      setTicketResult(ticket);
      onSuccess(ticket);
    } catch (err: any) {
      alert(err.message || 'Escalation failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0, left: 0, right: 0, bottom: 0,
      background: 'rgba(0,0,0,0.75)',
      backdropFilter: 'blur(8px)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      padding: '20px'
    }}>
      <div className="glass-card" style={{ width: '100%', maxWidth: '480px', padding: '24px', position: 'relative', border: '1px solid rgba(255,255,255,0.15)' }}>
        <button onClick={onClose} style={{ position: 'absolute', top: '16px', right: '16px', background: 'none', color: 'var(--text-muted)' }}>
          <X size={20} />
        </button>

        {!ticketResult ? (
          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
              <div style={{ padding: '10px', borderRadius: '12px', background: 'rgba(99,102,241,0.2)', color: 'var(--primary)' }}>
                {type === 'TEACHER_CALL' ? <PhoneCall size={24} /> : <ShieldAlert size={24} />}
              </div>
              <div>
                <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>
                  {type === 'TEACHER_CALL' ? 'Request Teacher Call' : 'Contact School Management'}
                </h3>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  Submit an official support request to school staff.
                </p>
              </div>
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px' }}>
                Topic / Subject
              </label>
              <input
                type="text"
                placeholder={type === 'TEACHER_CALL' ? "e.g. Discuss Aarav's Attendance" : "e.g. Leave Application Policy"}
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                style={{
                  width: '100%',
                  padding: '10px 14px',
                  borderRadius: '8px',
                  background: 'rgba(0,0,0,0.3)',
                  border: '1px solid rgba(255,255,255,0.1)',
                  color: '#fff',
                  fontSize: '0.9rem'
                }}
              />
            </div>

            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-muted)', marginBottom: '6px' }}>
                Details / Notes (Optional)
              </label>
              <textarea
                rows={3}
                placeholder="Provide any context for the teacher or principal..."
                value={details}
                onChange={(e) => setDetails(e.target.value)}
                style={{
                  width: '100%',
                  padding: '10px 14px',
                  borderRadius: '8px',
                  background: 'rgba(0,0,0,0.3)',
                  border: '1px solid rgba(255,255,255,0.1)',
                  color: '#fff',
                  fontSize: '0.9rem',
                  resize: 'none'
                }}
              />
            </div>

            <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end', marginTop: '8px' }}>
              <button
                type="button"
                onClick={onClose}
                style={{ padding: '10px 16px', borderRadius: '8px', background: 'rgba(255,255,255,0.08)', color: '#fff', fontWeight: 600 }}
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading}
                style={{
                  padding: '10px 20px',
                  borderRadius: '8px',
                  background: 'var(--primary-gradient)',
                  color: '#fff',
                  fontWeight: 700,
                  boxShadow: '0 4px 12px rgba(99,102,241,0.4)'
                }}
              >
                {loading ? 'Submitting...' : 'Submit Call Request'}
              </button>
            </div>
          </form>
        ) : (
          <div style={{ textAlign: 'center', padding: '16px 0', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '12px' }}>
            <CheckCircle size={48} color="var(--accent-emerald)" />
            <h3 style={{ fontSize: '1.2rem', color: '#fff' }}>Support Ticket Submitted!</h3>
            <div style={{ background: 'rgba(16,185,129,0.15)', padding: '12px 18px', borderRadius: '12px', border: '1px solid rgba(16,185,129,0.3)' }}>
              <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Ticket Confirmation ID</div>
              <div style={{ fontSize: '1.2rem', fontWeight: 800, color: 'var(--accent-emerald)', marginTop: '2px' }}>
                {ticketResult.request_id}
              </div>
            </div>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', maxWidth: '360px' }}>
              The backend support system has confirmed receipt of your request. The assigned school staff will contact you soon.
            </p>
            <button
              onClick={onClose}
              style={{ padding: '10px 24px', borderRadius: '8px', background: 'var(--primary-gradient)', color: '#fff', fontWeight: 700, marginTop: '8px' }}
            >
              Done
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
