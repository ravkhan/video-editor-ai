// Shared engine for the sadaqa reels: scene cross-dissolves, subtitles, logo badge, end card,
// and the real-time -> design-time mapping written by tools/retime.py (timing.js).
const C = { gold:'#d4a94f', gold2:'#f0d28a', gold3:'#b8893a', cream:'#f3ede3', green:'#0b3d2e', green2:'#13603f', sand:'#e3c48d' };
const clamp = (x, a=0, b=1) => Math.min(b, Math.max(a, x));
const smooth = x => { x = clamp(x); return x*x*(3-2*x); };
const lerp = (a, b, k) => a + (b - a) * k;
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const $ = id => document.getElementById(id);
const setT = (el, tr) => el && el.setAttribute('transform', tr);
const op = (el, v) => el && el.setAttribute('opacity', (+v).toFixed(3));
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(7);
function cam(i, k, cx=540, cy=960, dx=0, dy=0) {
  setT(document.querySelector(`#s${i} .cam`), `translate(${cx + dx},${cy + dy}) scale(${k}) translate(${-cx},${-cy})`);
}
// 8-pointed star (khatam) centred on 0,0
function star8(r, r2 = r * 0.72) {
  let d = '';
  for (let i = 0; i < 16; i++) { const a = Math.PI * i / 8 - Math.PI / 2, R = i % 2 ? r2 : r; d += (i ? 'L' : 'M') + (R * Math.cos(a)).toFixed(1) + ',' + (R * Math.sin(a)).toFixed(1); }
  return d + 'Z';
}
// Medina umbrella (as in the logo). Base of the pole at 0,0; `open` 0..1 folds the canopy.
function umbrella(w, poleH, id='', fill='url(#umbG)') {
  const h = w * 0.42, n = 8;
  let top = `M${-w/2},0`;
  for (let i = 0; i < n; i++) top += ` Q${-w/2 + (i + .5) * w / n},-14 ${-w/2 + (i + 1) * w / n},0`;
  const canopy = `${top} C${w*.28},${h*.18} ${w*.06},${h*.62} 10,${h} L-10,${h} C${-w*.06},${h*.62} ${-w*.28},${h*.18} ${-w/2},0 Z`;
  let ribs = '';
  for (let i = 0; i <= n; i++) { const x = -w/2 + i * w / n; ribs += `<path d="M0,${h} Q${x*.35},${h*.35} ${x},0" stroke="rgba(120,100,70,.22)" stroke-width="2.5" fill="none"/>`; }
  return `<g id="${id}"><g transform="translate(0,${-poleH-h})"><g class="canopy"><path d="${canopy}" fill="${fill}"/>${ribs}</g>` +
    `<rect x="-9" y="${h-4}" width="18" height="34" rx="3" fill="${C.gold}"/>` +
    `<rect x="-6" y="${h+30}" width="12" height="${poleH-30}" fill="url(#poleG)"/>` +
    `<path d="M-18,${h+poleH} L18,${h+poleH} L12,${h+poleH-18} L-12,${h+poleH-18} Z" fill="${C.gold3}"/></g></g>`;
}
// Faceless robed silhouette standing on 0,0 (height ~ 420*s)
function figure(fill, s=1, id='', ghutra=true) {
  return `<g id="${id}" transform="scale(${s})"><path d="M-62,0 C-66,-120 -70,-250 -50,-300 C-40,-322 40,-322 50,-300 C70,-250 66,-120 62,0 Z" fill="${fill}"/>` +
    (ghutra ? `<path d="M-40,-318 C-46,-360 -34,-410 0,-412 C34,-410 46,-360 40,-318 C30,-300 -30,-300 -40,-318 Z" fill="${fill}"/>`
            : `<circle cx="0" cy="-350" r="38" fill="${fill}"/>`) + `</g>`;
}
const COMMON_DEFS = `
  <linearGradient id="umbG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbf7ee"/><stop offset="1" stop-color="#e4dccb"/></linearGradient>
  <linearGradient id="poleG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bfc3c6"/><stop offset=".5" stop-color="#f4f5f6"/><stop offset="1" stop-color="#9ea3a8"/></linearGradient>
  <radialGradient id="glowG"><stop offset="0" stop-color="#fff3c8" stop-opacity="1"/><stop offset=".35" stop-color="#f0d28a" stop-opacity=".55"/><stop offset="1" stop-color="#f0d28a" stop-opacity="0"/></radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="blur20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>`;

function mapT(tr) {
  const K = window.KNOTS; if (!K) return tr;
  for (let i = 0; i < K.length - 1; i++) { const [r0, d0] = K[i], [r1, d1] = K[i + 1]; if (tr <= r1) return d0 + (tr - r0) * (d1 - d0) / (r1 - r0); }
  const [r, d] = K[K.length - 1]; return d + (tr - r);
}

// V = { defs, scenes:[{len, build(), anim(lt, L)}], cues:[{ru, ar?, src?} per scene], outroLen, tag:{ar, ru} }
function startVideo(V) {
  const D = [0]; V.scenes.forEach(s => D.push(D[D.length - 1] + s.len));
  const OUT = D[D.length - 1];
  $('svg').innerHTML = `<defs>${COMMON_DEFS}${PROPS_DEFS}${V.defs || ''}</defs>` +
    V.scenes.map((s, i) => `<g id="s${i + 1}"><g class="cam">${s.build()}</g></g>`).join('');
  $('cues').innerHTML = V.cues.map((c, i) => c ? `<div class="cue" id="cue${i}">${c.ar ? `<div class="ar">${c.ar}</div>` : ''}<div class="ru">${c.ru}</div>${c.src ? `<div class="src">${c.src}</div>` : ''}</div>` : '').join('');
  document.querySelector('#outro .a').textContent = V.tag.ar;
  document.querySelector('#outro .r').textContent = V.tag.ru;
  const sceneEls = V.scenes.map((_, i) => $('s' + (i + 1)));

  function render(tr) {
    const t = mapT(tr);
    V.scenes.forEach((s, i) => {
      // the incoming scene dissolves in on top; the outgoing one stays until it is covered
      const a = i === 0 ? 1 : ramp(t, D[i] - 0.45, D[i] + 0.45), covered = i < V.scenes.length - 1 && t > D[i + 1] + 0.45;
      const v = covered ? 0 : a, el = sceneEls[i];
      el.setAttribute('opacity', v.toFixed(3)); el.style.display = v > 0.001 ? '' : 'none';
      if (v > 0.001) s.anim(t - D[i], s.len);
    });
    V.cues.forEach((c, i) => {
      if (!c) return;
      const el = $('cue' + i);
      const [cs, ce, tt] = window.CUE_REAL && window.CUE_REAL[i] ? [...window.CUE_REAL[i], tr] : [D[i] + 0.6, D[i + 1] - 0.4, t];
      const a = ramp(tt, cs, cs + 0.55), b = 1 - ramp(tt, ce - 0.4, ce);
      el.style.opacity = (a * b).toFixed(3);
      el.style.transform = `translateY(${(1 - a) * 16}px)`;
      el.style.filter = `blur(${((1 - a) * 8).toFixed(2)}px)`;
    });
    const o = ramp(t, OUT - 0.2, OUT + 0.6);
    $('scrim').style.opacity = (1 - o).toFixed(3);
    $('wm').style.opacity = (0.96 * (1 - o)).toFixed(3);
    const outro = $('outro'); outro.style.opacity = o.toFixed(3);
    const li = ramp(t, OUT + 0.2, OUT + 1.4), img = outro.querySelector('img');
    img.style.transform = `scale(${lerp(0.9, 1, li)})`; img.style.opacity = li.toFixed(3);
    const tg = outro.querySelector('.tag'), ti = ramp(t, OUT + 1.4, OUT + 2.1);
    tg.style.opacity = ti.toFixed(3); tg.style.transform = `translateY(${(1 - ti) * 18}px)`;
  }
  window.DESIGN = V.scenes.map(s => s.len).concat([V.outroLen]);
  window.DURATION = window.TOTAL || OUT + V.outroLen;
  window.render = render;
  window.ready = document.fonts.ready.then(() => { render(0); return true; });
}

// ---------- shared props (added for later reels) ----------
// open hand seen from the side, palm up, fingertips to the left, sleeve to the right
function handSide(sleeve = '#f7f2e8') {
  return `<g><path d="M170,-60 L620,-150 L640,120 L190,90 Z" fill="${sleeve}"/>
  <path d="M200,60 C90,95 -110,95 -215,45 C-262,22 -275,-18 -255,-52 C-245,-68 -226,-66 -222,-48 C-214,-24 -196,-8 -160,-2
           C-60,14 50,12 110,-10 C118,-40 112,-78 96,-104 C86,-122 104,-134 120,-122 C152,-98 176,-62 196,-50 Z" fill="#c8956d"/>
  <path d="M-200,40 C-120,70 60,74 180,44" stroke="#a87552" stroke-width="5" fill="none" opacity=".55"/></g>`;
}
function dateFruit(s = 1) {
  return `<g transform="scale(${s})"><ellipse rx="46" ry="64" fill="url(#dateFruitG)"/><ellipse cx="-14" cy="-22" rx="11" ry="26" fill="#d98a52" opacity=".55"/>
  <path d="M-6,-62 q6,-14 16,-16" stroke="#c9a46a" stroke-width="6" fill="none" stroke-linecap="round"/></g>`;
}
function waterBottle(s = 1) {
  return `<g transform="scale(${s})"><rect x="-26" y="-120" width="52" height="120" rx="14" fill="#cfeef6" stroke="#8cc6d6" stroke-width="3"/>
  <rect x="-26" y="-80" width="52" height="34" fill="${C.green2}"/><rect x="-12" y="-138" width="24" height="20" rx="4" fill="#2f7fa0"/>
  <path d="M-14,-108 L-14,-90" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/></g>`;
}
// palm tree, base at 0,0; fronds open by `open` (0..1) in anim via setT on .frond
function palmTree(id, trunkH = 520, frondCol = ['#2f7d4f', '#3d9460'], trunkCol = ['#8a5a35', '#7b4f2e']) {
  let fr = '';
  [-160, -130, -100, -70, -40, -10, 20, 50, 80, 110, 140].forEach((a, i) => fr += `<g class="frond" data-a="${a}" transform="rotate(${a})"><path d="M0,0 C60,-40 170,-40 300,30 C180,-10 70,0 0,14 Z" fill="${frondCol[i % 2]}"/>
    ${[60, 110, 160, 210, 250].map(x => `<path d="M${x},${-14 + x * 0.04} l26,${i % 2 ? 26 : -26}" stroke="${frondCol[i % 2]}" stroke-width="7" stroke-linecap="round"/>`).join('')}</g>`);
  let trunk = ''; const n = Math.round(trunkH / 40);
  for (let k = 0; k < n; k++) trunk += `<path d="M${-30 + k * 0.6},${-k * 40} L${30 - k * 0.6},${-k * 40} L${26 - k * 0.6},${-k * 40 - 44} L${-26 + k * 0.6},${-k * 40 - 44} Z" fill="${trunkCol[k % 2]}"/>`;
  return `<g id="${id}"><g class="trunk">${trunk}</g><g class="crown" transform="translate(0,${-n * 40 - 10})">${fr}</g></g>`;
}
const PROPS_DEFS = `<radialGradient id="dateFruitG" cx=".4" cy=".35"><stop offset="0" stop-color="#b5582b"/><stop offset=".6" stop-color="#6e2c12"/><stop offset="1" stop-color="#3d1608"/></radialGradient>`;
