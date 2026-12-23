// ElevenLabs client: key from text-to-speech-key.txt (never printed)
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const KEY = readFileSync(join(ROOT, 'text-to-speech-key.txt'), 'utf8').trim();
export async function el(path, opts = {}) {
  const r = await fetch('https://api.elevenlabs.io' + path, { ...opts, headers: { 'xi-api-key': KEY, 'Content-Type': 'application/json', ...(opts.headers || {}) } });
  if (!r.ok) throw new Error(r.status + ' ' + (await r.text()).slice(0, 500));
  return r;
}
