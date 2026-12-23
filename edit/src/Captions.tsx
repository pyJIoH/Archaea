import React from 'react'; import tl from '../../timeline.json'; import { C, pop } from './util';
type W = { w: string; a: number; b: number; s: string };
const key = (w: string): string | null => { const x = w.toLowerCase(); if (/арх(е[яийюей]|ей)/.test(x)) return C.pink; if (/митохонд/.test(x)) return C.yellow; if (/бактери/.test(x)) return C.orange; if (/кислород/.test(x)) return C.red; return null; };
const len = (q: W[]) => q.map((x) => x.w).join(' ').length; const weak = /^(и|в|с|у|а|но|на|до|по|из|к|не|от|для|это|их|им|как|что)$/i; const MAX = 27;
// фразы по знакам препинания → длинные делим поровну → короткие соседние склеиваем
const phrases: W[][] = []; let g: W[] = []; (tl.words as W[]).forEach((w) => { if (g.length && g[0].s !== w.s) { phrases.push(g); g = []; } g.push(w); if (/[.,!?:]$|—$/.test(w.w)) { phrases.push(g); g = []; } }); if (g.length) phrases.push(g);
const split = (q: W[]): W[][] => { if (len(q) <= MAX || q.length < 2) return [q]; let best = 1, bv = 1e9; for (let i = 1; i < q.length; i++) { const v = Math.abs(len(q.slice(0, i)) - len(q.slice(i))) + (weak.test(q[i - 1].w) ? 14 : 0); if (v < bv) { bv = v; best = i; } } return [...split(q.slice(0, best)), ...split(q.slice(best))]; };
const groups: W[][] = []; phrases.flatMap(split).forEach((q) => { const p = groups[groups.length - 1]; const end = p ? p[p.length - 1].w : '.'; const joinable = p && p[0].s === q[0].s && !/[.!?]$/.test(end) && len(p) + len(q) + 1 <= 24 && (len(p) < 12 || len(q) < 9); if (joinable) p.push(...q); else groups.push([...q]); });
export { groups };
export const Captions: React.FC<{ t: number }> = ({ t }) => {
  const i = groups.findIndex((q, k) => { const end = groups[k + 1] ? Math.min(groups[k + 1][0].a - 0.05, q[q.length - 1].b + 0.45) : q[q.length - 1].b + 0.5; return t >= q[0].a - 0.05 && t < end; });
  if (i < 0 || t < 1.38 || t > 111.35) return null; const q = groups[i]; const p = pop(t, q[0].a - 0.05, 0.22, 1.4); const L = len(q); const fs = L > 24 ? 70 : L > 15 ? 76 : 86; const g0 = q[0].a; const y = g0 > 69.9 && g0 < 71.3 ? 1282 : g0 > 96.2 && g0 < 98.8 ? 1510 : 1452;
  return (<div style={{ position: 'absolute', left: 80, right: 80, top: y - 130, height: 260, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ transform: `scale(${0.88 + 0.12 * p})`, opacity: Math.min(1, p * 1.6), textAlign: 'center', fontFamily: 'Rubik', fontWeight: 900, fontSize: fs, lineHeight: 1.14, textWrap: 'balance' } as React.CSSProperties}>
      {q.map((w, k) => { const on = t >= w.a - 0.03 && t < (q[k + 1]?.a ?? 1e9) - 0.03; const col = key(w.w) ?? (on ? C.yellow : C.white);
        return (<span key={k} style={{ display: 'inline-block', margin: '0 0.17em', color: col, transform: `translateY(${on ? -5 : 0}px) scale(${on ? 1.045 : 1})`, WebkitTextStroke: `13px ${C.ink}`, paintOrder: 'stroke fill', filter: 'drop-shadow(0 6px 10px rgba(10,5,40,.45))' } as React.CSSProperties}>{w.w}</span>); })}
    </div></div>);
};
