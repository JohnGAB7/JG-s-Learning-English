// Optional account, the same as on the site: finished lessons and talks, nothing else. Sign-in with a code sent by email.
import type { Session, SupabaseClient } from '@supabase/supabase-js';
import { useEffect, useState } from 'react';
import { get, set } from './store';

const URL = 'https://fowrmohjqkufxujvucdy.supabase.co';
const KEY = 'sb_publishable_ySV0X4QP1PeW4bG1J5I87w_E-7Jzx1p';       // public key: the database only opens each person's own rows
const SESSION = 'jg-session';
let made: SupabaseClient | null = null;
function client(): SupabaseClient {
  if (!made) {
    const { createClient } = require('@supabase/supabase-js') as typeof import('@supabase/supabase-js');
    made = createClient(URL, KEY, { auth: { storage: localStorage, storageKey: SESSION, persistSession: true, autoRefreshToken: true, detectSessionInUrl: false } });
  }
  return made;
}
export const mayBeSignedIn = () => !!localStorage.getItem(SESSION);

export function useSession() {
  const [session, setSession] = useState<Session | null | undefined>(mayBeSignedIn() ? undefined : null);
  useEffect(() => {
    const { data } = client().auth.onAuthStateChange((_, s) => setSession(s));
    return () => data.subscription.unsubscribe();
  }, []);
  return session;
}

export async function sendCode(email: string) { const { error } = await client().auth.signInWithOtp({ email, options: { shouldCreateUser: true } }); return !error; }
export async function enterCode(email: string, code: string) {
  const { error } = await client().auth.verifyOtp({ email, token: code.replace(/\D/g, ''), type: 'email' });
  return !error;
}
export const signOut = () => client().auth.signOut({ scope: 'local' });
export async function deleteAccount() {
  const { error } = await client().rpc('delete_my_account');
  if (error) return false;
  await signOut();
  return true;
}

/** Sends what is finished here, then adds what was finished elsewhere. Nothing is ever removed. */
export async function sync(): Promise<boolean> {
  if (!mayBeSignedIn()) return false;
  try {
    const sb = client(), { data: { session } } = await sb.auth.getSession();
    if (!session) return false;
    const s = get(), user_id = session.user.id;
    const rows = [...Object.entries(s.lessons).map(([k, at]) => ['lesson:' + k, at]), ...Object.entries(s.talks).map(([k, at]) => ['speak:' + k, at])]
      .map(([item_id, updated_at]) => ({ user_id, item_id, status: 'completed', updated_at }));
    if (rows.length) { const { error } = await sb.from('progress').upsert(rows, { onConflict: 'user_id,item_id' }); if (error) return false; }
    const { data, error } = await sb.from('progress').select('item_id,status,updated_at').eq('user_id', user_id).limit(5000);
    if (error) return false;
    const lessons: Record<string, string> = {}, talks: Record<string, string> = {};
    data.forEach((r) => { if (r.status !== 'completed') return; const [kind, id] = r.item_id.split(/:(.*)/); if (kind === 'lesson') lessons[id] = r.updated_at; if (kind === 'speak') talks[id] = r.updated_at; });
    set((now) => ({ lessons: { ...lessons, ...now.lessons }, talks: { ...talks, ...now.talks } }));
    return true;
  } catch { return false; }
}
