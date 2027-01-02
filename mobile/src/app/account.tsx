import { router } from 'expo-router';
import { useEffect, useState } from 'react';
import { ActivityIndicator, TextInput } from 'react-native';
import { Button, Card, Head, Points, Row, Screen, T } from '../components/ui';
import { deleteAccount, enterCode, sendCode, signOut, sync, useSession } from '../lib/account';
import { useT } from '../lib/i18n';
import { SANS, useTheme } from '../lib/theme';

export default function Account() {
  const t = useT(), c = useTheme(), session = useSession(), [email, setEmail] = useState(''), [code, setCode] = useState(''), [sent, setSent] = useState(''), [busy, setBusy] = useState(false), [note, setNote] = useState(''), [sure, setSure] = useState(false);
  const field = { fontFamily: SANS, fontSize: 18, color: c.ink, backgroundColor: c.card, borderWidth: 2, borderColor: c.line, borderRadius: 16, paddingHorizontal: 16, height: 58 };
  const run = async (f: () => Promise<boolean>, no: string, yes = '') => { setBusy(true); setNote(''); const ok = await f().catch(() => false); setBusy(false); setNote(ok ? yes : no); return ok; };
  const signedIn = session?.user.id;
  useEffect(() => { if (signedIn) run(sync, t('La synchronisation a échoué. Ta progression reste sur ce téléphone.', 'Sync failed. Your progress stays on this phone.'), t('Ta progression est enregistrée sur ton compte.', 'Your progress is saved to your account.')); }, [signedIn]);
  return (
    <Screen>
      <Head title={t('Mon compte', 'My account')} onBack={() => router.back()} />
      {session === undefined ? <ActivityIndicator color={c.ink} /> : session ? <>
        <T look="big">{t('Tu es connecté·e', 'You are signed in')}</T><T>{session.user.email}</T>
        <Button icon="refresh-cw" kind="line" busy={busy} title={t('Synchroniser', 'Sync')} onPress={() => run(sync, t('La synchronisation a échoué.', 'Sync failed.'), t('Ta progression est enregistrée sur ton compte.', 'Your progress is saved to your account.'))} />
        <Button kind="line" icon="log-out" title={t('Se déconnecter', 'Sign out')} onPress={() => signOut()} />
        {sure ? <Card tone="gold"><T look="strong">{t('Supprimer ton compte et la progression qu’il contient ? C’est définitif.', 'Delete your account and the progress it holds? This is permanent.')}</T><T look="small">{t('Ce qui est enregistré sur ce téléphone y reste.', 'What is saved on this phone stays here.')}</T><Row><Button style={{ flex: 1 }} kind="line" title={t('Supprimer', 'Delete')} busy={busy} onPress={async () => { if (await run(deleteAccount, t('Le compte n’a pas pu être supprimé. Réessaie.', 'The account could not be deleted. Try again.'), t('Ton compte est supprimé.', 'Your account is deleted.'))) { setSure(false); setSent(''); setCode(''); } }} /><Button style={{ flex: 1 }} title={t('Garder', 'Keep')} onPress={() => setSure(false)} /></Row></Card>
          : <Button kind="plain" icon="trash-2" title={t('Supprimer mon compte', 'Delete my account')} onPress={() => setSure(true)} />}
      </> : <>
        <T look="big">{t('Retrouve ta progression partout', 'Find your progress everywhere')}</T>
        <Points items={[t('Le compte n’est pas obligatoire.', 'An account is optional.'), t('Il garde tes leçons et dialogues terminés, aussi sur le site.', 'It keeps your finished lessons and dialogues, on the site too.'), t('Pas de mot de passe : tu reçois un code par e-mail.', 'No password: you receive a code by email.')]} />
        <TextInput style={field} value={email} onChangeText={setEmail} editable={!busy} autoCapitalize="none" autoComplete="email" inputMode="email" placeholder={t('Ton adresse e-mail', 'Your email address')} placeholderTextColor={c.muted} accessibilityLabel={t('Ton adresse e-mail', 'Your email address')} />
        <Button kind={sent ? 'line' : 'main'} busy={busy && !sent} disabled={!/^\S+@\S+\.\S+$/.test(email.trim())} title={sent ? t('Renvoyer un code', 'Send another code') : t('Recevoir un code', 'Get a code')} onPress={async () => { if (await run(() => sendCode(email.trim()), t('Le code n’a pas pu être envoyé. Vérifie l’adresse ou réessaie dans quelques minutes.', 'The code could not be sent. Check the address, or try again in a few minutes.'), t('Regarde ta boîte mail et tape le code ci-dessous.', 'Check your inbox and type the code below.'))) setSent(email.trim()); }} />
        {sent ? <><TextInput style={[field, { letterSpacing: 6, textAlign: 'center' }]} value={code} onChangeText={setCode} inputMode="numeric" autoComplete="one-time-code" maxLength={10} placeholder="000000" placeholderTextColor={c.muted} accessibilityLabel={t('Le code reçu', 'The code you received')} /><Button busy={busy} disabled={code.replace(/\D/g, '').length < 6} title={t('Me connecter', 'Sign in')} onPress={() => run(() => enterCode(sent, code), t('Ce code est faux ou trop ancien.', 'This code is wrong or too old.'))} /></> : null}
      </>}
      {note ? <T accessibilityLiveRegion="polite">{note}</T> : null}
    </Screen>
  );
}
