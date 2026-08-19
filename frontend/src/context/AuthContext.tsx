import React, { createContext, useContext, useState, useEffect } from 'react';
import { UserInfo, DemoAccount, PipelineLogTrace } from '../types';
import { login, fetchDemoAccounts, fetchCurrentUser } from '../services/api';

interface AuthContextType {
  user: UserInfo | null;
  demoAccounts: DemoAccount[];
  selectedLanguage: string;
  setSelectedLanguage: (lang: string) => void;
  switchRole: (customId: string) => Promise<void>;
  loading: boolean;
  avatarState: 'idle' | 'listening' | 'speaking';
  setAvatarState: (state: 'idle' | 'listening' | 'speaking') => void;
  activeTraceLogs: PipelineLogTrace[];
  setActiveTraceLogs: (logs: PipelineLogTrace[]) => void;
  isObservabilityOpen: boolean;
  setIsObservabilityOpen: (open: boolean) => void;
  isTtsEnabled: boolean;
  setIsTtsEnabled: (enabled: boolean) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const LANGUAGES = [
  'English', 'Hindi', 'Tamil', 'Telugu', 'Marathi', 
  'Bengali', 'Gujarati', 'Punjabi', 'Kannada', 'Malayalam', 'Urdu'
];

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserInfo | null>(null);
  const [demoAccounts, setDemoAccounts] = useState<DemoAccount[]>([]);
  const [selectedLanguage, setSelectedLanguage] = useState<string>('English');
  const [loading, setLoading] = useState<boolean>(true);
  const [avatarState, setAvatarState] = useState<'idle' | 'listening' | 'speaking'>('idle');
  const [activeTraceLogs, setActiveTraceLogs] = useState<PipelineLogTrace[]>([]);
  const [isObservabilityOpen, setIsObservabilityOpen] = useState<boolean>(false);
  const [isTtsEnabled, setIsTtsEnabled] = useState<boolean>(true);

  useEffect(() => {
    async function initAuth() {
      try {
        const demos = await fetchDemoAccounts();
        setDemoAccounts(demos);

        // Fetch current user or login STU001 to get valid JWT token
        try {
          const u = await fetchCurrentUser();
          setUser(u);
        } catch {
          const defaultAuth = await login('STU001');
          setUser(defaultAuth.user);
        }
      } catch (e) {
        console.error('Auth initialization error:', e);
      } finally {
        setLoading(false);
      }
    }
    initAuth();
  }, []);

  const switchRole = async (customId: string) => {
    setLoading(true);
    try {
      const res = await login(customId);
      setUser(res.user);
    } catch (e) {
      console.error('Failed to switch role:', e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <AuthContext.Provider value={{
      user,
      demoAccounts,
      selectedLanguage,
      setSelectedLanguage,
      switchRole,
      loading,
      avatarState,
      setAvatarState,
      activeTraceLogs,
      setActiveTraceLogs,
      isObservabilityOpen,
      setIsObservabilityOpen,
      isTtsEnabled,
      setIsTtsEnabled
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
};
