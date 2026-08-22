import React, { createContext, useContext, useState, useEffect } from 'react';
import { supabase, isSupabaseConfigured } from '../services/supabase';
import { authService } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    async function initAuth() {
      const savedToken = localStorage.getItem('evidenceiq_token');
      const savedUser = localStorage.getItem('evidenceiq_user');

      if (savedToken) {
        try {
          if (savedUser) {
            setUser(JSON.parse(savedUser));
          }
          setSession({ access_token: savedToken });
          // Validate token with backend /api/auth/me
          const me = await authService.getCurrentUser();
          if (mounted && me) {
            setUser(me);
            localStorage.setItem('evidenceiq_user', JSON.stringify(me));
          }
        } catch (err) {
          console.warn('Session expired or invalid:', err);
          if (mounted) {
            setUser(null);
            setSession(null);
            localStorage.removeItem('evidenceiq_token');
            localStorage.removeItem('evidenceiq_user');
          }
        }
      }

      if (mounted) setLoading(false);
    }

    initAuth();

    let authListener = null;
    if (isSupabaseConfigured) {
      const { data } = supabase.auth.onAuthStateChange(async (_event, currentSession) => {
        if (!mounted) return;
        if (currentSession) {
          setSession(currentSession);
          localStorage.setItem('evidenceiq_token', currentSession.access_token);
          const userData = {
            id: currentSession.user.id,
            email: currentSession.user.email,
            full_name: currentSession.user.user_metadata?.full_name || '',
          };
          setUser(userData);
          localStorage.setItem('evidenceiq_user', JSON.stringify(userData));
        }
      });
      authListener = data?.subscription;
    }

    return () => {
      mounted = false;
      if (authListener) authListener.unsubscribe();
    };
  }, []);

  const login = async (email, password) => {
    // Flow: useAuth().login() -> authService.login() -> POST /api/auth/login
    const data = await authService.login(email, password);
    if (data && data.access_token) {
      localStorage.setItem('evidenceiq_token', data.access_token);
      if (data.user) {
        localStorage.setItem('evidenceiq_user', JSON.stringify(data.user));
        setUser(data.user);
      }
      setSession({ access_token: data.access_token, refresh_token: data.refresh_token });
      if (isSupabaseConfigured && data.refresh_token) {
        try {
          await supabase.auth.setSession({
            access_token: data.access_token,
            refresh_token: data.refresh_token,
          });
        } catch (e) {
          console.warn('Supabase setSession error:', e);
        }
      }
    }
    return data;
  };

  const signup = async (email, password, fullName) => {
    // Flow: useAuth().signup() -> authService.signup() -> POST /api/auth/signup
    const data = await authService.signup(email, password, fullName);
    if (data && data.access_token && data.access_token !== 'signup_confirmation_pending') {
      localStorage.setItem('evidenceiq_token', data.access_token);
      if (data.user) {
        localStorage.setItem('evidenceiq_user', JSON.stringify(data.user));
        setUser(data.user);
      }
      setSession({ access_token: data.access_token, refresh_token: data.refresh_token });
      if (isSupabaseConfigured && data.refresh_token) {
        try {
          await supabase.auth.setSession({
            access_token: data.access_token,
            refresh_token: data.refresh_token,
          });
        } catch (e) {
          console.warn('Supabase setSession error:', e);
        }
      }
    }
    return data;
  };

  const logout = async () => {
    try {
      await authService.logout();
    } catch (e) {
      console.warn('Backend logout warning:', e);
    }
    if (isSupabaseConfigured) {
      try {
        await supabase.auth.signOut();
      } catch (err) {
        console.warn('Supabase signOut warning:', err);
      }
    }
    setSession(null);
    setUser(null);
    localStorage.removeItem('evidenceiq_token');
    localStorage.removeItem('evidenceiq_user');
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        session,
        loading,
        login,
        signup,
        logout,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
