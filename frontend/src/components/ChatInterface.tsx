import React, { useState, useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { sendChatMessage, clearChatHistory } from '../services/api';
import { ChatMessage } from '../types';
import { VoiceControls, speakResponseText } from './VoiceControls';
import { Send, Trash2, Bot, User, ShieldAlert, CheckCircle2, PhoneCall, Sparkles, Volume2 } from 'lucide-react';

interface ChatInterfaceProps {
  initialQuery?: string;
  onClearInitialQuery?: () => void;
  onOpenEscalation: (type: 'TEACHER_CALL' | 'MANAGEMENT_CALL') => void;
}

export const ChatInterface: React.FC<ChatInterfaceProps> = ({ initialQuery, onClearInitialQuery, onOpenEscalation }) => {
  const { user, selectedLanguage, setAvatarState, setActiveTraceLogs, isTtsEnabled } = useAuth();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (user) {
      const welcomeMsg: ChatMessage = {
        id: 'welcome-1',
        sender: 'ai',
        text: `Hello ${user.full_name}! I am XYZ AI, your digital school assistant. How can I help you today?`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        persona: user.role
      };
      setMessages([welcomeMsg]);
    }
  }, [user]);

  useEffect(() => {
    if (initialQuery) {
      handleSend(initialQuery);
      if (onClearInitialQuery) onClearInitialQuery();
    }
  }, [initialQuery]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleSend = async (textToSend?: string) => {
    const text = textToSend || inputText;
    if (!text.trim() || loading) return;

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: text.trim(),
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputText('');
    setLoading(true);

    try {
      const res = await sendChatMessage(text.trim(), selectedLanguage);

      if (res.pipeline_trace) {
        setActiveTraceLogs(res.pipeline_trace);
      }

      const aiMsg: ChatMessage = {
        id: `ai-${Date.now()}`,
        sender: 'ai',
        text: res.response,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        intent: res.intent,
        persona: res.persona_applied,
        tool_executed: res.tool_executed,
        tool_result: res.tool_result,
        authorization: res.authorization,
        escalation_offered: res.escalation_offered,
        escalation_type: res.escalation_type,
        pipeline_trace: res.pipeline_trace
      };

      setMessages((prev) => [...prev, aiMsg]);

      // Speak response using TTS if enabled
      speakResponseText(
        res.response,
        selectedLanguage,
        isTtsEnabled,
        () => setAvatarState('speaking'),
        () => setAvatarState('idle')
      );

    } catch (err: any) {
      const errorMsg: ChatMessage = {
        id: `err-${Date.now()}`,
        sender: 'ai',
        text: `Error processing request: ${err.message || 'Server error'}`,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
        intent: 'ERROR'
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleClearHistory = async () => {
    await clearChatHistory();
    setMessages([]);
    setActiveTraceLogs([]);
  };

  return (
    <div className="glass-card" style={{ display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
      {/* Chat Sub-Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 20px', borderBottom: '1px solid var(--border-color)', background: 'rgba(0,0,0,0.2)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div style={{ padding: '6px 10px', borderRadius: '8px', background: 'rgba(99,102,241,0.2)', color: 'var(--primary)', fontSize: '0.8rem', fontWeight: 700 }}>
            {selectedLanguage}
          </div>
          <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Conversational AI Pipeline</span>
        </div>

        <button
          onClick={handleClearHistory}
          style={{ display: 'flex', alignItems: 'center', gap: '6px', padding: '6px 12px', borderRadius: '8px', background: 'rgba(255,255,255,0.06)', color: 'var(--text-muted)', fontSize: '0.8rem' }}
          title="Clear Conversation History"
        >
          <Trash2 size={14} />
          <span>Clear Memory</span>
        </button>
      </div>

      {/* Messages Stream Area */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '20px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {messages.map((m) => (
          <div
            key={m.id}
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: m.sender === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '85%',
              alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start'
            }}
          >
            {/* Sender Metadata */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '4px', fontSize: '0.75rem', color: 'var(--text-dim)' }}>
              {m.sender === 'user' ? (
                <><span>{user?.full_name || 'You'}</span><User size={12} /></>
              ) : (
                <><Bot size={12} color="var(--primary)" /><span style={{ color: 'var(--text-muted)', fontWeight: 600 }}>{m.persona || 'XYZ AI'}</span></>
              )}
              <span>• {m.timestamp}</span>
            </div>

            {/* Message Bubble */}
            <div style={{
              padding: '14px 18px',
              borderRadius: m.sender === 'user' ? '18px 18px 4px 18px' : '18px 18px 18px 4px',
              background: m.sender === 'user' ? 'var(--primary-gradient)' : 'rgba(18, 26, 44, 0.9)',
              color: '#fff',
              border: m.sender === 'user' ? 'none' : '1px solid rgba(255,255,255,0.1)',
              boxShadow: '0 4px 14px rgba(0,0,0,0.2)',
              fontSize: '0.92rem',
              lineHeight: '1.5'
            }}>
              {m.text}

              {/* Security Refusal or Warning Tag */}
              {m.intent === 'SECURITY_BLOCK' && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '10px', padding: '6px 10px', borderRadius: '6px', background: 'rgba(244,63,94,0.2)', color: '#fda4af', fontSize: '0.75rem', fontWeight: 700 }}>
                  <ShieldAlert size={14} />
                  <span>Security Blocked: Unauthorized Action / Guardrail Triggered</span>
                </div>
              )}

              {/* Tool Execution Confirmation Tag */}
              {m.tool_executed && m.authorization?.is_allowed && (
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '10px', padding: '6px 10px', borderRadius: '6px', background: 'rgba(16,185,129,0.15)', color: '#34d399', fontSize: '0.75rem', fontWeight: 600 }}>
                  <CheckCircle2 size={14} />
                  <span>Backend Executed: {m.tool_executed}()</span>
                </div>
              )}

              {/* Human Escalation Offer Button */}
              {m.escalation_offered && (
                <div style={{ marginTop: '12px', paddingTop: '10px', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                  <button
                    onClick={() => onOpenEscalation('TEACHER_CALL')}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      padding: '8px 14px',
                      borderRadius: '8px',
                      background: 'rgba(16, 185, 129, 0.25)',
                      border: '1px solid rgba(16, 185, 129, 0.5)',
                      color: '#34d399',
                      fontSize: '0.8rem',
                      fontWeight: 700
                    }}
                  >
                    <PhoneCall size={14} />
                    <span>Talk to Teacher</span>
                  </button>
                </div>
              )}

              {/* TTS Listen Button */}
              {m.sender === 'ai' && (
                <button
                  onClick={() => speakResponseText(m.text, selectedLanguage, true, () => setAvatarState('speaking'), () => setAvatarState('idle'))}
                  style={{ background: 'none', color: 'rgba(255,255,255,0.5)', marginTop: '8px', display: 'flex', alignItems: 'center', gap: '4px', fontSize: '0.7rem' }}
                >
                  <Volume2 size={12} /> Listen
                </button>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--text-muted)', fontSize: '0.85rem' }}>
            <Sparkles size={16} className="avatar-speaking-glow" color="var(--primary)" />
            <span>XYZ AI is reasoning...</span>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {/* Input Bar & Controls */}
      <div style={{ padding: '16px 20px', borderTop: '1px solid var(--border-color)', background: 'rgba(0,0,0,0.2)' }}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          style={{ display: 'flex', alignItems: 'center', gap: '10px' }}
        >
          <VoiceControls onTranscript={(t) => handleSend(t)} />

          <input
            type="text"
            placeholder={`Ask XYZ AI in ${selectedLanguage} (e.g. "What is my attendance?")...`}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            style={{
              flex: 1,
              padding: '12px 18px',
              borderRadius: '12px',
              background: 'rgba(0,0,0,0.4)',
              border: '1px solid rgba(255,255,255,0.12)',
              color: '#fff',
              fontSize: '0.92rem',
              outline: 'none'
            }}
          />

          <button
            type="submit"
            disabled={loading || !inputText.trim()}
            style={{
              padding: '12px 20px',
              borderRadius: '12px',
              background: 'var(--primary-gradient)',
              color: '#fff',
              fontWeight: 700,
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              opacity: loading || !inputText.trim() ? 0.5 : 1,
              boxShadow: '0 4px 14px rgba(99,102,241,0.4)'
            }}
          >
            <span>Send</span>
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
};
