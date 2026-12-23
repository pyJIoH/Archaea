import { Easing, interpolate } from 'remotion';
export const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
export const ss = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...cl, easing: Easing.inOut(Easing.cubic) });
export const out = (t: number, a: number, b: number) => interpolate(t, [a, b], [0, 1], { ...cl, easing: Easing.out(Easing.cubic) });
export const pop = (t: number, a: number, d = 0.45, o = 1.9) => { const x = Math.max(0, Math.min(1, (t - a) / d)); if (x <= 0) return 0; if (x >= 1) return 1; const c3 = o + 1; return 1 + c3 * (x - 1) ** 3 + o * (x - 1) ** 2; };
export const C = { pink: '#ff7fb0', orange: '#ffab3d', red: '#ff6257', green: '#6ff08c', yellow: '#ffe14d', blue: '#7fd4ff', white: '#ffffff', ink: '#140f33' };
