import React, { useState } from 'react';
import { AuthProvider } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Dashboard } from './components/Dashboard';
import { ChatInterface } from './components/ChatInterface';
import { ObservabilityLog } from './components/ObservabilityLog';
import { EscalationModal } from './components/EscalationModal';

const AppContent: React.FC = () => {
  const [quickQuery, setQuickQuery] = useState<string>('');
  const [escalationModal, setEscalationModal] = useState<{
    isOpen: boolean;
    type: 'TEACHER_CALL' | 'MANAGEMENT_CALL';
  }>({ isOpen: false, type: 'TEACHER_CALL' });

  return (
    <div className="app-container">
      <Navbar />

      <main className="main-content">
        {/* Left Side: Role Dashboard & Quick Scenario Controls */}
        <div style={{ height: '100%', overflowY: 'auto' }}>
          <Dashboard
            onQuickQuery={(q) => setQuickQuery(q)}
            onOpenEscalation={(type) => setEscalationModal({ isOpen: true, type })}
          />
        </div>

        {/* Right Side: Natural Language Conversational AI Engine */}
        <div style={{ height: '100%' }}>
          <ChatInterface
            initialQuery={quickQuery}
            onClearInitialQuery={() => setQuickQuery('')}
            onOpenEscalation={(type) => setEscalationModal({ isOpen: true, type })}
          />
        </div>
      </main>

      {/* Developer & Judge Observability Drawer */}
      <ObservabilityLog />

      {/* Escalation Call Dialog */}
      <EscalationModal
        isOpen={escalationModal.isOpen}
        type={escalationModal.type}
        onClose={() => setEscalationModal({ ...escalationModal, isOpen: false })}
        onSuccess={(ticket) => console.log('Escalation ticket created:', ticket)}
      />
    </div>
  );
};

export function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
