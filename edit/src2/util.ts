import { Easing, interpolate } from 'remotion';
export const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ss = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
export const out = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
export const pop = (t: number, a: number, d = 0.45, o = 1.9) => { const x = Math.max(0, Math.min(1, (t - a) / d)); return 1 - (1 - x) ** (o > 0 ? 4 : 3); };
export const C = { pink: '#ff94bd', orange: '#f7b267', red: '#ff7a6b', green: '#8fe0a8', yellow: '#f7dc7a', blue: '#93d0f5', white: '#ffffff', ink: '#070b18' };
// мягкая тень вместо обводки
export const SH = '0 0 5px rgba(4,7,18,.75), 0 2px 10px rgba(4,7,18,.70), 0 4px 34px rgba(4,7,18,.60)';
export const mixIn = (p: number, k = 0.06) => 1 - k + k * p;
