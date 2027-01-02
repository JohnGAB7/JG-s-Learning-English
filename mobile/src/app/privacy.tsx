import { router } from 'expo-router';
import { Card, Head, Points, Screen, T } from '../components/ui';
import { useT } from '../lib/i18n';
export default function Privacy() {
  const t = useT();
  return (
    <Screen>
      <Head title={t('Confidentialité', 'Privacy')} onBack={() => router.back()} /><T look="big">{t('Tes données restent à toi', 'Your data stays yours')}</T>
      <Card><T look="head">{t('Sur ce téléphone', 'On this phone')}</T><Points items={[t('Ta progression, tes mots, tes textes et tes réglages.', 'Your progress, your words, your texts and your settings.'), t('Ta voix : chaque enregistrement reste sur le téléphone, n’est envoyé nulle part et s’efface quand tu quittes l’écran.', 'Your voice: each recording stays on the phone, is sent nowhere and is erased when you leave the screen.'), t('L’heure de ton rappel.', 'The time of your reminder.')]} /></Card>
      <Card><T look="head">{t('Si tu crées un compte', 'If you create an account')}</T><T>{t('Nous gardons ton adresse e-mail et la liste des leçons et dialogues terminés, dans l’Union européenne (Supabase). Tu peux tout supprimer depuis « Mon compte ».', 'We keep your email address and the list of finished lessons and dialogues, in the European Union (Supabase). You can delete everything from “My account”.')}</T></Card>
      <Card><T look="head">{t('Ce qu’il n’y a pas', 'What there is not')}</T><T>{t('Nous n’ajoutons ni publicité, ni pistage, ni mesure d’utilisation. YouTube peut montrer ses publicités dans une vidéo.', 'We add no advertising, no tracking and no usage statistics. YouTube may show its own advertising in a video.')}</T></Card>
      <Card><T look="head">{t('Les vidéos', 'Videos')}</T><T>{t('Elles passent par YouTube. Quand tu ouvres une vidéo ou la liste des vidéos, YouTube (Google) reçoit ton adresse IP et applique ses propres règles de confidentialité.', 'They are played by YouTube. When you open a video or the list of videos, YouTube (Google) receives your IP address and applies its own privacy rules.')}</T></Card>
      <T look="small">{t('Les sons des niveaux A2 à C1 sont téléchargés depuis notre site, chez Cloudflare. Une question : jgsteam.official@gmail.com', 'Sounds of levels A2 to C1 are downloaded from our site, hosted by Cloudflare. A question: jgsteam.official@gmail.com')}</T>
    </Screen>
  );
}
