// node tools/voice.mjs <take> [stability]  → audio/vo_<take>.mp3 + .json (посимвольные тайминги)
import {el,ROOT} from './el.mjs'; import {readFileSync,writeFileSync} from 'node:fs';
const S=JSON.parse(readFileSync(ROOT+'/script.json')); const [take='a',stab='0.5',model]=process.argv.slice(2);
const text=S.scenes.map(s=>s.text).join('\n\n');
const j=await (await el(`/v1/text-to-speech/${S.voice}/with-timestamps?output_format=mp3_44100_128`,{method:'POST',body:JSON.stringify({text,model_id:model||S.model,language_code:'ru',voice_settings:{stability:+stab,similarity_boost:0.8}})})).json();
writeFileSync(`${ROOT}/audio/vo_${take}.mp3`,Buffer.from(j.audio_base64,'base64')); writeFileSync(`${ROOT}/audio/vo_${take}.json`,JSON.stringify(j.alignment));
const a=j.alignment; const plain=a.characters.join(''); let pos=0; console.log('take',take,'chars',text.length,'dur',a.character_end_times_seconds.at(-1));
for(const s of S.scenes){const i=plain.indexOf(s.text,pos); const e=i+s.text.length-1; console.log(s.id,a.character_start_times_seconds[i]?.toFixed(2),a.character_end_times_seconds[e]?.toFixed(2)); pos=e;}
