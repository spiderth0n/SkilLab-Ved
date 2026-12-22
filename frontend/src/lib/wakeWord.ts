// The wake word is configurable in Settings (default "Ved"). Speech-to-text often
// mishears short names, so the default word also accepts the usual spellings.
// Keep this table in step with src/ultron/wake.py (the desktop app's copy).

export const DEFAULT_WAKE_WORD = 'Ved';

const ALIASES: Record<string, string[]> = {
  ved: ['veds', 'vedd', 'veed', 'wade'],
};

const escapeRegex = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Regex source (no flags, no anchors) matching the wake word and its common mishearings. */
export function wakeWordSource(word?: string): string {
  const clean = (word || '').replace(/[^\p{L}\p{N} '-]/gu, ' ').replace(/\s+/g, ' ').trim().slice(0, 40);
  const main = (clean || DEFAULT_WAKE_WORD).toLowerCase();
  const variants = [main, ...(ALIASES[main] ?? [])]
    .sort((a, b) => b.length - a.length)
    .map((v) => escapeRegex(v).replace(/ /g, '\\s+'));
  return `(${variants.join('|')})`;
}

/** Whole-word detector for the wake word, anywhere in an utterance. */
export function wakeWordRegex(word?: string): RegExp {
  return new RegExp(`\\b${wakeWordSource(word)}\\b`, 'i');
}

/** Strip everything up to and including the wake word (and a trailing comma etc.). */
export function stripWakeWord(said: string, word?: string): string {
  return said.replace(new RegExp(`^.*?\\b${wakeWordSource(word)}\\b[,.!?]?\\s*`, 'i'), '');
}
