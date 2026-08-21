import React, { createContext, useContext, useState, useEffect } from 'react';
import { supabase, isSupabaseConfigured } from '../services/supabase';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [session, setSession] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    async function initAuth() {
      if (isSupabaseConfigured) {
        try {
          const { data: { session: initialSession }, error } = await supabase.auth.getSession();
          if (error) {
            console.error('Error retrieving session:', error);
          }
          if (mounted && initialSession) {
            setSession(initialSession);
            setUser({
              id: initialSession.user.id,
              email: initialSession.user.email,
              full_name: initialSession.user.user_metadata?.full_name || '',
            });
            localStorage.setItem('scamshield_token', initialSession.access_token);
          }
        } catch (err) {
          console.error('Auth initialization error:', err);
        }
      } else {
        // Local storage fallback for offline/preview environments
        const savedToken = localStorage.getItem('scamshield_token');
        const savedUser = localStorage.getItem('scamshield_user');
        if (savedToken && savedUser) {
          try {
            setUser(JSON.parse(savedUser));
            setSession({ access_token: savedToken });
          } catch (e) {
            localStorage.removeItem('scamshield_token');
            localStorage.removeItem('scamshield_user');
          }
        }
      }
      if (mounted) setLoading(false);
    }

    initAuth();

    let authListener = null;
    if (isSupabaseConfigured) {
      const { data } = supabase.auth.onAuthStateChange((_event, currentSession) => {
        if (!mounted) return;
        if (currentSession) {
          setSession(currentSession);
          setUser({
            id: currentSession.user.id,
            email: currentSession.user.email,
            full_name: currentSession.user.user_metadata?.full_name || '',
          });
          localStorage.setItem('scamshield_token', currentSession.access_token);
        } else {
          setSession(null);
          setUser(null);
          localStorage.removeItem('scamshield_token');
          localStorage.removeItem('scamshield_user');
        }
        setLoading(false);
      });
      authListener = data?.subscription;
    }

    return () => {
      mounted = false;
      if (authListener) authListener.unsubscribe();
    };
  }, []);

  const login = async (email, password) => {
    if (isSupabaseConfigured) {
      const { data, error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });
      if (error) throw error;
      if (data.session) {
        setSession(data.session);
        const userData = {
          id: data.user.id,
          email: data.user.email,
          full_name: data.user.user_metadata?.full_name || '',
        };
        setUser(userData);
        localStorage.setItem('scamshield_token', data.session.access_token);
      }
      return data;
    } else {
      // Direct backend API login fallback
      const resp = await api.post('/auth/login', { email, password });
      const { access_token, user: userData } = resp.data;
      localStorage.setItem('scamshield_token', access_token);
      localStorage.setItem('scamshield_user', JSON.stringify(userData));
      setUser(userData);
      setSession({ access_token });
      return resp.data;
    }
  };

  const signup = async (email, password, fullName) => {
    if (isSupabaseConfigured) {
      const { data, error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: {
            full_name: fullName,
          },
        },
      });
      if (error) throw error;
      if (data.session) {
        setSession(data.session);
        const userData = {
          id: data.user.id,
          email: data.user.email,
          full_name: fullName,
        };
        setUser(userData);
        localStorage.setItem('scamshield_token', data.session.access_token);
      }
      return data;
    } else {
      // Direct backend API signup fallback
      const resp = await api.post('/auth/register', {
        email,
        password,
        full_name: fullName,
      });
      const { access_token, user: userData } = resp.data;
      localStorage.setItem('scamshield_token', access_token);
      localStorage.setItem('scamshield_user', JSON.stringify(userData));
      setUser(userData);
      setSession({ access_token });
      return resp.data;
    }
  };

  const logout = async () => {
    if (isSupabaseConfigured) {
      try {
        await supabase.auth.signOut();
      } catch (err) {
        console.error('Logout error:', err);
      }
    }
    setSession(null);
    setUser(null);
    localStorage.removeItem('scamshield_token');
    localStorage.removeItem('scamshield_user');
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
