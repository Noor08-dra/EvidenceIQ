import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 'https://placeholder-project.supabase.co';
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 'placeholder-anon-key';

export const isSupabaseConfigured = Boolean(
  import.meta.env.VITE_SUPABASE_URL && 
  import.meta.env.VITE_SUPABASE_ANON_KEY &&
  !import.meta.env.VITE_SUPABASE_URL.includes('placeholder')
);

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    persistSession: true,
    autoRefreshToken: true,
    detectSessionInUrl: true,
  },
});

export default supabase;
window.supabaseClient = supabase;

// TEMPORARY DEV-ONLY DEBUG HOOK: expose the same access token currently used by the app.
// This is not a new auth mechanism; it simply mirrors the app's current session state.
if (import.meta.env.DEV) {
  const syncDebugAuthState = () => {
    const appToken = localStorage.getItem('evidenceiq_token');
    const appUserRaw = localStorage.getItem('evidenceiq_user');
    const appUser = appUserRaw ? JSON.parse(appUserRaw) : null;

    window.EVIDENCEIQ_ACCESS_TOKEN = appToken || null;
    window.EVIDENCEIQ_SESSION = appToken
      ? {
          access_token: appToken,
          user: appUser,
          refreshed_at: Date.now(),
        }
      : null;

    if (supabase?.auth) {
      supabase.auth.getSession().then(({ data }) => {
        if (data?.session?.access_token) {
          window.EVIDENCEIQ_ACCESS_TOKEN = data.session.access_token;
          window.EVIDENCEIQ_SESSION = data.session;
        }
      }).catch(() => {
        // leave the app-local token as the source of truth when no Supabase session is active
      });
    }
  };

  syncDebugAuthState();

  window.addEventListener('storage', syncDebugAuthState);
  const { data: authListenerData } = supabase.auth.onAuthStateChange((_event, session) => {
    window.EVIDENCEIQ_ACCESS_TOKEN = session?.access_token || localStorage.getItem('evidenceiq_token') || null;
    window.EVIDENCEIQ_SESSION = session || null;
  });

  window.__EVIDENCEIQ_DEBUG__ = {
    unsubscribe: () => {
      authListenerData?.subscription?.unsubscribe();
      window.removeEventListener('storage', syncDebugAuthState);
      delete window.EVIDENCEIQ_ACCESS_TOKEN;
      delete window.EVIDENCEIQ_SESSION;
      delete window.__EVIDENCEIQ_DEBUG__;
    },
  };
}