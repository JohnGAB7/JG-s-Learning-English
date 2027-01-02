// Makes the PDF of a summary sheet on the phone itself, so it also works without a connection.
import { File, Paths } from 'expo-file-system';
import * as Print from 'expo-print';
import * as Sharing from 'expo-sharing';
import { Lesson, sheet } from './content';
import { sheetHtml } from './sheetHtml';
import type { Lang } from './store';

const logo: string = require('../content/logo.js');

async function make(l: Lesson, lang: Lang): Promise<string> {
  const { uri } = await Print.printToFileAsync({ html: sheetHtml(l, sheet(l), lang, logo), width: 595, height: 842, textZoom: 100 });
  const named = new File(Paths.cache, `JG-${lang === 'fr' ? 'fiche' : 'sheet'}-${l.id}.pdf`);
  if (named.exists) named.delete();
  await new File(uri).move(named);
  return named.uri;
}

/** Opens the phone's own "Save as PDF" screen. */
export const savePdf = async (l: Lesson, lang: Lang) => { const uri = await make(l, lang); await Print.printAsync({ uri }).catch((e) => { if (!/did not complete|cancel/i.test(String(e))) throw e; }); };
export const sharePdf = async (l: Lesson, lang: Lang) => Sharing.shareAsync(await make(l, lang), { mimeType: 'application/pdf', dialogTitle: l.title });
