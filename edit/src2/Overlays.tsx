import React from 'react'; import { C, SH, cl, mixIn, out, pop, ss } from './util'; import { interpolate } from 'remotion';
export type Anch = Record<string, [number, number]>;
const io = (t: number, a: number, b: number) => ({ p: pop(t, a, 0.42), o: Math.min(1, pop(t, a, 0.2, 0)) * (1 - ss(t, b - 0.18, b)) });
const vis = (t: number, a: number, b: number) => t >= a && t < b;
const stroke = (_px: number): React.CSSProperties => ({ textShadow: SH });
const SUB: Record<string, string> = { '₂': '2', '₄': '4' }; const SUP: Record<string, string> = { '⁺': '+', '⁻': '−' };
const Chem: React.FC<{ s: string }> = ({ s }) => (<>{[...s].map((c, i) => (SUB[c] ? <span key={i} style={{ fontSize: '0.62em', position: 'relative', top: '0.22em' }}>{SUB[c]}</span> : SUP[c] ? <span key={i} style={{ fontSize: '0.62em', position: 'relative', top: '-0.42em' }}>{SUP[c]}</span> : c))}</>);
export const Title: React.FC<{ t: number; a: number; b: number; lines: string[]; y: number; size?: number; color?: string; sub?: string; ss_?: number; dx?: number }> = ({ t, a, b, lines, y, size = 104, color = C.white, sub, ss_ = 40, dx = 0 }) => {
  if (!vis(t, a, b)) return null; const { o } = io(t, a, b);
  return (<div style={{ position: 'absolute', left: 50 + dx, right: 50 - dx, top: y, textAlign: 'center', opacity: o, fontFamily: 'Unbounded', fontWeight: 700, color, lineHeight: 1.12 }}>
    {lines.map((l, i) => { const p = pop(t, a + i * 0.09, 0.55); return <div key={i} style={{ fontSize: size * 0.94, opacity: p, letterSpacing: `${(1 - p) * 0.10}em`, transform: `translateY(${(1 - p) * 22}px)`, ...stroke(13) }}><Chem s={l} /></div>; })}
    {sub ? <div style={{ marginTop: 18, fontFamily: 'Rubik', fontWeight: 500, fontSize: ss_, color: '#fff', opacity: out(t, a + 0.3, a + 0.6), ...stroke(10) }}>{sub}</div> : null}
  </div>);
};
export const Chip: React.FC<{ t: number; a: number; b: number; x?: number; y: number; text: string; sub?: string; color?: string; size?: number; dark?: boolean }> = ({ t, a, b, x = 540, y, text, sub, color = C.white, size = 46, dark = true }) => {
  if (!vis(t, a, b)) return null; const { p, o } = io(t, a, b);
  return (<div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) translateY(${(1 - p) * 14}px) scale(${mixIn(p)})`, opacity: o }}><div style={{ padding: `${size * 0.40}px ${size * 0.72}px`, borderRadius: size * 0.46, background: 'rgba(7,11,24,.66)', border: '2px solid rgba(255,255,255,.20)', textAlign: 'center', whiteSpace: 'nowrap', boxShadow: '0 10px 40px rgba(4,7,18,.35)' }}>
    <div style={{ fontFamily: 'Unbounded', fontWeight: 600, fontSize: size * 0.94, color, lineHeight: 1.18 }}><Chem s={text} /></div>
    {sub ? <div style={{ fontFamily: 'Rubik', fontWeight: 400, fontSize: size * 0.68, color: dark ? 'rgba(255,255,255,.90)' : '#fff', marginTop: 7, lineHeight: 1.2 }}>{sub}</div> : null}</div></div>);
};
const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
const Counter: React.FC<{ t: number }> = ({ t }) => { if (!vis(t, 6.62, 10.3)) return null; const { o } = io(t, 6.62, 10.3); const k = interpolate(t, [6.9, 9.5], [0, 1], { ...cl, easing: (x) => 1 - (1 - x) ** 3 });
  return (<div style={{ position: 'absolute', left: 0, right: 0, top: 250, textAlign: 'center', opacity: o, color: '#fff' }}><div style={{ fontFamily: 'Unbounded', fontWeight: 700, fontSize: 80, fontVariantNumeric: 'tabular-nums', ...stroke(16) }}>{k < 0.0005 ? 'сегодня' : fmt(3e9 * k)}</div><div style={{ fontFamily: 'Rubik', fontWeight: 500, fontSize: 46, color: C.yellow, opacity: k < 0.0005 ? 0 : 1, ...stroke(10) }}>лет назад</div></div>); };
const Atmos: React.FC<{ t: number }> = ({ t }) => { if (!vis(t, 14.75, 19.3)) return null; const { o } = io(t, 14.75, 19.3); const R = [['N₂', 'азот', 0.92, 'как сейчас или в несколько раз меньше', C.blue, 15.4], ['CO₂', 'углекислый газ', 0.62, 'в 10–2500 раз больше, чем сейчас', C.orange, 15.95], ['CH₄', 'метан', 0.40, 'в 100–10 000 раз больше, чем сейчас', C.yellow, 17.1], ['O₂', 'кислород', 0.012, 'меньше миллионной доли от нынешнего', C.red, 17.75]] as const;
  return (<div style={{ position: 'absolute', left: 70, right: 70, top: 215, opacity: o, background: 'rgba(7,11,24,.70)', border: '2px solid rgba(255,255,255,.16)', borderRadius: 28, padding: '34px 42px 32px', transform: `translateY(${(1 - out(t, 14.75, 15.15)) * -26}px)`, boxShadow: '0 20px 50px rgba(30,5,20,.4)' }}><div style={{ fontFamily: 'Unbounded', fontWeight: 600, fontSize: 36, color: '#fff', marginBottom: 16 }}>Воздух 3 млрд лет назад</div>
    {R.map(([f, n, w, s, c, a], i) => { const k = out(t, a, a + 0.6); const zero = i === 3; const sh = zero ? 0 : 0; return (<div key={i} style={{ marginTop: 13, opacity: out(t, a - 0.05, a + 0.2), transform: `translateX(${(1 - k) * -40 + sh}px)` }}><div style={{ display: 'flex', alignItems: 'baseline', gap: 18, color: '#fff' }}><span style={{ fontFamily: 'Unbounded', fontWeight: 600, fontSize: 42, color: c, width: 142 }}><Chem s={f} /></span><span style={{ fontFamily: 'Rubik', fontWeight: 500, fontSize: 40 }}>{n}</span>{zero ? <span style={{ marginLeft: 'auto', fontFamily: 'Unbounded', fontWeight: 600, fontSize: 44, color: C.red, opacity: pop(t, 18.8, 0.4, 3) }}>≈ 0</span> : null}</div><div style={{ height: 10, borderRadius: 5, background: 'rgba(255,255,255,.14)', marginTop: 10 }}><div style={{ height: 10, borderRadius: 5, width: `${Math.max(w * k * 100, 1.6)}%`, background: c }} /></div><div style={{ fontFamily: 'Rubik', fontWeight: 400, fontSize: 28, color: 'rgba(255,255,255,.80)', marginTop: 9 }}>{s}</div></div>); })}</div>); };
const Hyp: React.FC<{ t: number; a: number; b: number; n: number; text: string; color: string }> = ({ t, a, b, n, text, color }) => { if (!vis(t, a, b)) return null; const { o } = io(t, a, b); const p = pop(t, a, 0.45);
  return (<div style={{ position: 'absolute', left: 0, right: 0, top: 225, opacity: o, display: 'flex', flexDirection: 'column', alignItems: 'center' }}><div style={{ display: 'flex', alignItems: 'center', gap: 30, opacity: p, transform: `translateY(${(1 - p) * 18}px)` }}><div style={{ width: 112, height: 112, borderRadius: 56, background: 'rgba(7,11,24,.60)', border: `4px solid ${color}`, color, fontFamily: 'Unbounded', fontWeight: 600, fontSize: 58, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 12px 30px rgba(10,5,40,.4)' }}>{n}</div><div style={{ fontFamily: 'Unbounded', fontWeight: 700, fontSize: text.length > 9 ? 55 : 76, color: '#fff', ...stroke(18), opacity: pop(t, a + 0.4, 0.45), transform: `translateX(${(1 - pop(t, a + 0.4, 0.45)) * -18}px)` }}>{text}</div></div></div>); };
const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; o: number; c?: string }> = ({ x1, y1, x2, y2, o, c = '#fff' }) => (<svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0, opacity: o }}><line x1={x1} y1={y1} x2={x2} y2={y2} stroke="rgba(7,11,24,.45)" strokeWidth={8} strokeLinecap="round" /><line x1={x1} y1={y1} x2={x2} y2={y2} stroke={c} strokeWidth={3} strokeLinecap="round" /><circle cx={x2} cy={y2} r={9} fill={c} stroke="rgba(7,11,24,.6)" strokeWidth={3} /></svg>);
const Q: React.FC<{ t: number; a: number; b: number; x: number; y: number; s: number; r: number; c?: string }> = ({ t, a, b, x, y, s, r, c = C.yellow }) => { if (!vis(t, a, b)) return null; const { p, o } = io(t, a, b); return <div style={{ position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) scale(${mixIn(p, 0.12)}) rotate(${r * 0.6 + 2 * Math.sin(t * 1.6 + x)}deg)`, opacity: o * 0.92, fontFamily: 'Unbounded', fontWeight: 500, fontSize: s, color: c, ...stroke(18) }}>?</div>; };
const at = (an: Anch, k: string, d: [number, number]) => an[k] ?? d;
export const Overlays: React.FC<{ t: number; an: Anch; shot: string }> = ({ t, an, shot }) => {
  const b7 = at(an, 'B', [225, 440]); const a7 = at(an, 'A', [540, 245]); const k7 = at(an, 'K', [855, 385]); const N = at(an, 'N', [550, 985]); const M = at(an, 'M', [850, 740]);
  return (<>
    <Title t={t} a={0.26} b={1.40} lines={['ТЫ —', 'АРХЕЯ']} y={1130} size={150} color={C.pink} />
    <Counter t={t} />
    <Chip t={t} a={11.2} b={12.5} y={300} text="Зелёный океан" sub="в воде растворено железо" color={C.green} />
    <Chip t={t} a={13.35} b={14.65} y={300} text="Метановая дымка" sub="временами закрывала небо" color={C.orange} />
    <Atmos t={t} />
    <Chip t={t} a={21.0} b={22.75} x={775} y={300} text="БАКТЕРИИ" color={C.orange} size={56} /><Chip t={t} a={21.8} b={22.75} x={845} y={1285} text="АРХЕИ" color={C.pink} size={56} />
    <Chip t={t} a={24.0} b={25.9} y={285} text="ЦИАНОБАКТЕРИИ" sub="изобрели кислородный фотосинтез" color={C.green} size={52} />
    <Chip t={t} a={26.0} b={27.2} y={285} text="Энергия света" color={C.yellow} size={52} />
    <Chip t={t} a={27.35} b={28.25} y={285} text="Вода H₂O" color={C.blue} size={48} />
    <Chip t={t} a={28.4} b={30.6} y={285} text="2H₂O → O₂ + 4H⁺ + 4e⁻" color={C.white} size={42} />
    <Title t={t} a={30.82} b={31.5} lines={['КИСЛОРОД!']} y={300} size={100} color={C.red} />
    <Chip t={t} a={32.4} b={34.95} y={285} text="Железо + O₂ = ржавчина" sub="так рождались полосчатые железные руды" color={C.orange} size={44} />
    <Chip t={t} a={35.2} b={37.55} y={285} text="≈ 2,4 млрд лет назад" color={C.yellow} size={52} />
    <Title t={t} a={37.72} b={39.9} lines={['ВЕЛИКОЕ', 'КИСЛОРОДНОЕ', 'СОБЫТИЕ']} y={205} size={80} color={C.blue} />
    <Chip t={t} a={40.1} b={41.2} y={285} text="Глобальное оледенение" color={C.white} size={48} />
    <Title t={t} a={42.4} b={44.3} lines={['O₂ = ЯД']} y={225} size={112} color={C.red} />
    <Chip t={t} a={44.75} b={46.75} y={240} text="≈ 2 млрд лет назад" color={C.yellow} size={52} />
    <Chip t={t} a={47.65} b={49.65} y={1292} text="АСГАРД-АРХЕЯ" sub="ближайшая родня всех сложных клеток" color={C.pink} size={52} />
    <Chip t={t} a={50.35} b={52.1} y={330} text="АЛЬФА-ПРОТЕОБАКТЕРИЯ" sub="или её близкая родственница" color={C.orange} size={46} />
    <Chip t={t} a={54.95} b={56.7} y={1292} text="ЭНДОСИМБИОЗ" sub="один организм живёт внутри другого" color={C.yellow} size={52} />
    <Q t={t} a={57.1} b={58.85} x={170} y={330} s={210} r={-14} /><Q t={t} a={57.25} b={58.85} x={900} y={290} s={260} r={12} c={C.pink} /><Q t={t} a={57.4} b={58.85} x={545} y={215} s={150} r={3} c={C.blue} />
    <Hyp t={t} a={59.1} b={62.6} n={1} text="ЗАЩИТА" color={C.red} /><Hyp t={t} a={62.8} b={66.4} n={2} text="ОБМЕН" color={C.green} /><Hyp t={t} a={66.6} b={70.05} n={3} text="НЕУДАЧНЫЙ ОБЕД" color={C.orange} />
    <Chip t={t} a={63.95} b={66.3} x={300} y={1262} text="H₂ — водород" color={C.white} size={48} />
    <Title t={t} a={74.05} b={76.6} lines={['МИТОХОНДРИЯ']} y={238} size={82} color={C.yellow} sub="электростанция клетки" />
    {vis(t, 78.95, 80.4) ? (<><Arrow x1={260} y1={1270} x2={N[0]} y2={N[1]} o={out(t, 79.62, 79.8) * (1 - ss(t, 80.25, 80.4))} c="#c9bcf5" /><Chip t={t} a={79.55} b={80.4} x={260} y={1270} text="Ядро" color="#c9bcf5" size={44} /><Arrow x1={800} y1={280} x2={M[0]} y2={M[1]} o={out(t, 79.05, 79.25) * (1 - ss(t, 80.25, 80.4))} c={C.orange} /><Chip t={t} a={78.95} b={80.4} x={760} y={265} text="Митохондрии" color={C.orange} size={44} /></>) : null}
    <Chip t={t} a={80.95} b={82.0} y={235} text="Многоклеточность" color={C.green} size={52} />
    <Chip t={t} a={82.3} b={84.9} y={255} text="≈ 539 млн лет назад" sub="начало кембрийского периода" color={C.yellow} size={50} />
    <Title t={t} a={85.0} b={86.05} lines={['КЕМБРИЙСКИЙ', 'ВЗРЫВ']} y={220} size={80} color={C.yellow} />
    <Chip t={t} a={86.12} b={86.7} y={1300} text="Опабиния: 5 глаз" color={C.green} size={48} /><Chip t={t} a={86.76} b={87.27} y={1300} text="Трилобит" color={C.orange} size={52} /><Chip t={t} a={87.32} b={87.95} y={1300} text="Первые рыбы" color={C.blue} size={52} />
    <Title t={t} a={90.33} b={91.0} lines={['ТЫ']} y={215} size={190} color={C.pink} />
    <Title t={t} a={92.6} b={93.75} lines={['3 ДОМЕНА']} y={1255} size={84} />
    {shot === 's07a' ? (<><Chip t={t} a={91.95} b={93.8} x={b7[0]} y={b7[1] + 285} text="Бактерии" color={C.orange} size={32} /><Chip t={t} a={92.3} b={93.8} x={a7[0]} y={a7[1] + 480} text="Археи" color={C.pink} size={32} /><Chip t={t} a={92.65} b={93.8} x={k7[0] - 5} y={k7[1] + 345} text="Эукариоты" color={C.green} size={32} /></>) : null}
    <Chip t={t} a={94.7} b={97.05} y={345} text="2015 год, Арктика" sub="недалеко от источников «Замок Локи»" color={C.blue} size={48} />
    {shot === 's07b' ? (<><Chip t={t} a={97.15} b={99.0} x={200} y={925} text="Археи" color={C.pink} size={36} /><Chip t={t} a={97.75} b={99.0} x={880} y={925} text="Мы" color={C.green} size={36} /><Chip t={t} a={97.4} b={99.0} y={290} text="Общие гены" color={C.yellow} size={54} /></>) : null}
    <Title t={t} a={100.8} b={102.95} lines={['2 ДОМЕНА']} y={1262} size={80} dx={-165} color={C.white} />
    {shot === 's07c' ? (<><Chip t={t} a={101.55} b={103.3} x={Math.max(b7[0], 170)} y={b7[1] + 285} text="Бактерии" color={C.orange} size={34} /><Chip t={t} a={102.3} b={105.0} x={a7[0] - 215 * ss(t, 103, 103.6)} y={a7[1] + 235} text="Археи" color={C.pink} size={34} /><Chip t={t} a={103.95} b={105.05} x={Math.min(k7[0], 850)} y={k7[1] + 385} text="Мы" sub="эукариоты" color={C.green} size={42} /></>) : null}
    <Chip t={t} a={103.3} b={105.1} y={1312} text="Ведущая версия, но споры ещё идут" color={C.white} size={29} />
    <Title t={t} a={111.35} b={999} lines={['ТЫ — АРХЕЯ']} y={225} size={96} color={C.pink} sub="Отправь это другой архее" ss_={56} />
  </>);
};
