// Single source of the Averforge brand geometry and colours. Imported by the build and review scripts.
export const C = { ink:'#1C1A17', ink2:'#2A2723', ember:'#F28C28', emberDeep:'#C2610F', hot:'#FFC06B', paper:'#FAF7F2', iron:'#6E665D', ash:'#B9B1A8' };
// The mark: a check (proof) whose long stroke is a hammer handle (forge). Centred on a 256 box.
export const mark = (check=C.ember, head=C.hot) =>
  `<g transform="translate(-6 8)"><path d="M58 134 L106 182 L182 92" fill="none" stroke="${check}" stroke-width="30" stroke-linecap="square" stroke-linejoin="miter"/>` +
  `<rect x="-44" y="-20" width="88" height="40" rx="6" fill="${head}" transform="translate(186 80) rotate(39.8)"/></g>`;
// A hairline inner border keeps the tile visible on dark tool themes.
export const tile = (bg=C.ink, rx=56) => `<rect width="256" height="256" rx="${rx}" fill="${bg}"/>` +
  (rx ? `<rect x="3" y="3" width="250" height="250" rx="${rx-3}" fill="none" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="6"/>` : '');
// Wordmark: geometric monoline capitals on a 100-unit cap height, stroke 15.
const S = 18, h = S/2, T = 18;  // stroke, half stroke, tracking
const L = {
  A: [86, `M${h} 100 L43 4 L${86-h} 100 M22 68 H64`],
  V: [86, `M${h} 0 L43 96 L${86-h} 0`],
  E: [62, `M62 ${h} H${h} V${100-h} H62 M${h} 50 H54`],
  R: [74, `M${h} 100 V${h} H40 A21.5 21.5 0 0 1 40 ${50+h} H${h} M38 ${50+h} L70 100`],
  F: [60, `M60 ${h} H${h} V100 M${h} 52 H50`],
  O: [90, `M45 ${h} A${45-h} ${50-h} 0 1 1 45 ${100-h} A${45-h} ${50-h} 0 1 1 45 ${h} Z`],
  G: [90, `M72.6 23.6 A${45-h} ${50-h} 0 1 0 80.8 54 H52`],
};
export function wordmark(color, word='AVERFORGE') {
  let x = 0, d = '';
  for (const ch of word) { const [w, p] = L[ch]; d += `<path transform="translate(${x} 0)" d="${p}"/>`; x += w + T; }
  const width = x - T;
  return { width, svg: `<g fill="none" stroke="${color}" stroke-width="${S}" stroke-linejoin="miter" stroke-miterlimit="1.5">${d}</g>` };
}
