import { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { authApi } from '../api/services';
import { setAccessToken } from '../api/client';

const AuthContext = createContext(null);

export const PREVIEW_SAMPLE_USERS = {
  farmer: {
    id: 101,
    email: 'ramesh.farmer@agrisathi.in',
    full_name: 'Ramesh Reddy',
    phone: '+91 98480 12345',
    role: 'farmer',
    preferred_language: 'en',
    is_active: true,
    is_verified: true,
  },
  expert: {
    id: 102,
    email: 'dr.srinivas@agrisathi.in',
    full_name: 'Dr. Srinivas Rao',
    phone: '+91 98480 67890',
    role: 'expert',
    preferred_language: 'en',
    is_active: true,
    is_verified: true,
  },
  admin: {
    id: 103,
    email: 'admin@agrisathi.in',
    full_name: 'AgriSathi Administrator',
    phone: '+91 98480 00001',
    role: 'admin',
    preferred_language: 'en',
    is_active: true,
    is_verified: true,
  },
};

export function AuthProvider({ children }) {
  const { i18n } = useTranslation();
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [backendReachable, setBackendReachable] = useState(true);
  const [previewMode, setPreviewMode] = useState(false);

  const applyUserLanguage = useCallback(
    (u) => {
      if (u?.preferred_language && (u.preferred_language === 'en' || u.preferred_language === 'te')) {
        i18n.changeLanguage(u.preferred_language);
      }
    },
    [i18n]
  );

  const restoreSession = useCallback(async () => {
    setLoading(true);
    try {
      const data = await authApi.refresh();
      setAccessToken(data.access_token);
      setUser(data.user);
      setBackendReachable(true);
      applyUserLanguage(data.user);
    } catch (err) {
      setAccessToken(null);
      setUser(null);
      if (!err.response) {
        setBackendReachable(false);
      } else {
        setBackendReachable(true);
      }
    } finally {
      setLoading(false);
    }
  }, [applyUserLanguage]);

  useEffect(() => {
    restoreSession();
  }, [restoreSession]);

  const login = async (email, password) => {
    const data = await authApi.login({ email, password });
    setAccessToken(data.access_token);
    setUser(data.user);
    setPreviewMode(false);
    setBackendReachable(true);
    applyUserLanguage(data.user);
    return data.user;
  };

  const register = async (payload) => {
    const data = await authApi.register(payload);
    setAccessToken(data.access_token);
    setUser(data.user);
    setPreviewMode(false);
    setBackendReachable(true);
    applyUserLanguage(data.user);
    return data.user;
  };


  const logout = async () => {
    if (!previewMode) {
      try {
        await authApi.logout();
      } catch {
        // Ignore network errors during logout cleanup
      }
    }
    setAccessToken(null);
    setUser(null);
    setPreviewMode(false);
  };

  const enterUiPreview = (role = 'farmer') => {
    setPreviewMode(true);
    setUser(PREVIEW_SAMPLE_USERS[role] || PREVIEW_SAMPLE_USERS.farmer);
  };

  const switchPreviewRole = (role) => {
    if (!previewMode) return;
    setUser(PREVIEW_SAMPLE_USERS[role] || PREVIEW_SAMPLE_USERS.farmer);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        setUser,
        loading,
        backendReachable,
        previewMode,
        login,
        register,
        logout,
        restoreSession,
        enterUiPreview,
        switchPreviewRole,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used inside AuthProvider');
  }
  return ctx;
}
