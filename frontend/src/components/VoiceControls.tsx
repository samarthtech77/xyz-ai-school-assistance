import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { Mic, MicOff, Volume2, VolumeX } from 'lucide-react';

interface VoiceControlsProps {
  onTranscript: (text: string) => void;
}

export const VoiceControls: React.FC<VoiceControlsProps> = ({ onTranscript }) => {
  const { setAvatarState, selectedLanguage, isTtsEnabled, setIsTtsEnabled } = useAuth();
  const [isListening, setIsListening] = useState<boolean>(false);
  const [recognition, setRecognition] = useState<any>(null);

  useEffect(() => {
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (SpeechRecognition) {
      const rec = new SpeechRecognition();
      rec.continuous = false;
      rec.interimResults = false;
      
      const langMap: Record<string, string> = {
        'Hindi': 'hi-IN', 'Tamil': 'ta-IN', 'Telugu': 'te-IN', 'Marathi': 'mr-IN',
        'Bengali': 'bn-IN', 'Gujarati': 'gu-IN', 'Punjabi': 'pa-IN', 'Kannada': 'kn-IN',
        'Malayalam': 'ml-IN', 'Urdu': 'ur-IN', 'English': 'en-US'
      };
      rec.lang = langMap[selectedLanguage] || 'en-US';

      rec.onstart = () => {
        setIsListening(true);
        setAvatarState('listening');
      };

      rec.onresult = (event: any) => {
        const transcript = event.results[0][0].transcript;
        if (transcript) {
          onTranscript(transcript);
        }
      };

      rec.onerror = (event: any) => {
        console.warn('Speech recognition error:', event.error);
        setIsListening(false);
        setAvatarState('idle');
      };

      rec.onend = () => {
        setIsListening(false);
        setAvatarState('idle');
      };

      setRecognition(rec);
    }
  }, [selectedLanguage]);

  const toggleListening = () => {
    if (!recognition) {
      alert('Browser Speech Recognition is not supported in this browser. You can type queries directly in chat.');
      return;
    }
    if (isListening) {
      recognition.stop();
    } else {
      recognition.start();
    }
  };

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
      <button
        type="button"
        onClick={toggleListening}
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          padding: '8px 14px',
          borderRadius: '10px',
          background: isListening ? 'rgba(239, 68, 68, 0.25)' : 'rgba(255,255,255,0.08)',
          border: isListening ? '1px solid #ef4444' : '1px solid rgba(255,255,255,0.12)',
          color: isListening ? '#f87171' : 'var(--text-main)',
          fontSize: '0.85rem',
          fontWeight: 600,
        }}
        title="Voice Input (Speech-to-Text)"
      >
        {isListening ? <MicOff size={16} /> : <Mic size={16} color="var(--accent-cyan)" />}
        <span>{isListening ? 'Listening...' : 'Voice'}</span>
      </button>

      <button
        type="button"
        onClick={() => {
          const nextState = !isTtsEnabled;
          setIsTtsEnabled(nextState);
          if (!nextState && ('speechSynthesis' in window)) {
            window.speechSynthesis.cancel();
          }
        }}
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: '36px',
          height: '36px',
          borderRadius: '10px',
          background: isTtsEnabled ? 'rgba(99, 102, 241, 0.2)' : 'rgba(255,255,255,0.08)',
          border: '1px solid rgba(255,255,255,0.12)',
          color: isTtsEnabled ? '#818cf8' : 'var(--text-dim)',
        }}
        title={isTtsEnabled ? 'Text-to-Speech Enabled' : 'Text-to-Speech Disabled'}
      >
        {isTtsEnabled ? <Volume2 size={18} /> : <VolumeX size={18} />}
      </button>
    </div>
  );
};

export const speakResponseText = (
  text: string, 
  language: string, 
  isTtsEnabled: boolean,
  onStart?: () => void, 
  onEnd?: () => void
) => {
  if (!isTtsEnabled || !('speechSynthesis' in window)) {
    if (onEnd) onEnd();
    return;
  }

  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  
  const langMap: Record<string, string> = {
    'Hindi': 'hi-IN', 'Tamil': 'ta-IN', 'Telugu': 'te-IN', 'Marathi': 'mr-IN',
    'Bengali': 'bn-IN', 'Gujarati': 'gu-IN', 'Punjabi': 'pa-IN', 'Kannada': 'kn-IN',
    'Malayalam': 'ml-IN', 'Urdu': 'ur-IN', 'English': 'en-US'
  };
  utterance.lang = langMap[language] || 'en-US';
  utterance.rate = 1.0;

  utterance.onstart = () => onStart && onStart();
  utterance.onend = () => onEnd && onEnd();
  utterance.onerror = () => onEnd && onEnd();

  window.speechSynthesis.speak(utterance);
};
