// Instagram highlight covers for @ravkhan_ksa: node covers.js -> ../covers/*.png + preview.png
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
const OUT = path.join(__dirname, '..', 'covers');
const lg = (id, stops, x2 = 0, y2 = 1) => `<linearGradient id="${id}" x1="0" y1="0" x2="${x2}" y2="${y2}">${stops.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient>`;
const wrap = (sky, defs, body) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"><defs>${lg('sky', sky)}
<radialGradient id="sun"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".45" stop-color="#fff6d8" stop-opacity=".55"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></radialGradient>${defs}</defs><rect width="1080" height="1080" fill="url(#sky)"/>${body}</svg>`;
const sun = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r * 2}" fill="url(#sun)"/><circle cx="${x}" cy="${y}" r="${r}" fill="#fffaf0"/>`;
const crescent = (x, y, r) => `<path d="M${x + r * .5} ${y - r * .86}A${r} ${r} 0 1 0 ${x + r * .5} ${y + r * .86}A${r * .78} ${r * .78} 0 1 1 ${x + r * .5} ${y - r * .86}Z" fill="#f2bd3b" transform="rotate(-90 ${x} ${y})"/>`;
const C = {};
// --- Medina
const win = (x, y, w, h, f = '#8a6a3c') => `<path d="M${x - w / 2} ${y + h}V${y + w / 2}Q${x - w / 2} ${y} ${x} ${y - w * .25}Q${x + w / 2} ${y} ${x + w / 2} ${y + w / 2}V${y + h}Z" fill="${f}"/>`;
C.medina = wrap([[0, '#18a7c9'], [.55, '#8fe0dc'], [1, '#ffe9b0']], lg('dome', [[0, '#3fc07a'], [.45, '#149a57'], [1, '#07663a']], 1, 0) + lg('st', [[0, '#fffaf0'], [1, '#e2c99a']], 1, 0),
 `${sun(300, 330, 85)}
 <g><rect x="742" y="395" width="76" height="500" fill="url(#st)"/><path d="M716 560h128l-16 34h-96z" fill="#f2bd3b"/><rect x="722" y="536" width="116" height="26" fill="#fff6e0"/>
 <path d="M722 395h116l-14 30h-88z" fill="#f2bd3b"/><rect x="728" y="372" width="104" height="25" fill="#fff6e0"/><rect x="752" y="292" width="56" height="82" fill="url(#st)"/>${win(780, 318, 24, 44)}
 <path d="M746 294Q748 238 780 206Q812 238 814 294Z" fill="url(#dome)"/><rect x="776" y="172" width="8" height="40" fill="#f2bd3b"/>${crescent(780, 158, 19)}${win(780, 450, 30, 60)}${win(780, 640, 30, 80)}</g>
 <rect x="478" y="292" width="10" height="66" fill="#f2bd3b"/>${crescent(483, 268, 30)}
 <path d="M263 640C225 520 330 400 483 345C636 400 741 520 703 640Z" fill="url(#dome)"/>
 ${[-150, -75, 0, 75, 150].map(d => `<path d="M483 350Q${483 + d * 1.35} 470 ${483 + d * 1.25} 640" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="4"/>`).join('')}
 <rect x="250" y="636" width="466" height="24" rx="6" fill="#f2bd3b"/><rect x="268" y="660" width="430" height="122" fill="url(#st)"/>${[0, 1, 2, 3, 4, 5].map(i => win(310 + i * 69, 692, 36, 62)).join('')}
 <path d="M0 782H1080V1080H0Z" fill="#fff3d6"/><path d="M0 782H1080V800H0Z" fill="#f2bd3b"/>${Array.from({ length: 12 }, (_, i) => win(45 + i * 90, 862, 58, 218, '#d9b273')).join('')}`);
// --- Mecca: cube seen from a corner; bands follow each face's perspective
const face = (xa, ta, ba, xb, tb, bb) => (u, v) => { const x = xa + (xb - xa) * u, t = ta + (tb - ta) * u, b = ba + (bb - ba) * u; return [x, t + (b - t) * v]; };
const quad = (f, u0, v0, u1, v1, fill, ex = '') => `<polygon points="${[[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map(p => f(...p).map(n => n.toFixed(1)).join()).join(' ')}" fill="${fill}" ${ex}/>`;
const L = face(270, 372, 745, 590, 335, 830), R = face(590, 335, 830, 815, 385, 735);
const band = (f, n) => quad(f, 0, .2, 1, .31, '#f2bd3b') + quad(f, 0, .213, 1, .219, '#8a5c0c') + quad(f, 0, .291, 1, .297, '#8a5c0c') + Array.from({ length: n }, (_, i) => { const u = (i + .5) / n, w = .34 / n; const p = [[u, .228], [u + w, .255], [u, .282], [u - w, .255]].map(q => f(...q).map(k => k.toFixed(1)).join()).join(' '); return `<polygon points="${p}" fill="#8a5c0c"/>`; }).join('') + Array.from({ length: Math.ceil(n / 3) }, (_, i) => { const u = (i + .5) / Math.ceil(n / 3); return quad(f, u - .07, .35, u + .07, .39, '#d9a52f'); }).join('');
C.mekka = wrap([[0, '#ff8a3c'], [.45, '#ffc45e'], [.7, '#fff0c4'], [1, '#fff0c4']], lg('fl', [[0, '#fffdf6'], [1, '#e9d3a6']]),
 `${sun(540, 330, 150)}<g fill="#f7dca4">${Array.from({ length: 14 }, (_, i) => win(38 + i * 78, 610, 54, 90, '#e2b366')).join('')}</g><path d="M0 580H1080V596H0Z" fill="#fff6dd"/>
 <rect y="690" width="1080" height="390" fill="url(#fl)"/>${[150, 260, 380].map((r, i) => `<ellipse cx="560" cy="790" rx="${r * 1.35 + 140}" ry="${r * .42 + 30}" fill="none" stroke="#d8b777" stroke-opacity=".55" stroke-width="${4 + i}"/>`).join('')}
 <ellipse cx="560" cy="800" rx="340" ry="55" fill="#7a5a26" opacity=".25"/>
 ${quad(L, -.03, .955, 1, 1.025, '#d8c39a')}${quad(R, 0, .955, 1.04, 1.03, '#bda678')}
 ${quad(L, 0, 0, 1, .965, '#211d1f')}${quad(R, 0, 0, 1, .965, '#0f0d0f')}
 <polygon points="270,372 590,335 815,385 500,410" fill="#3a3436" opacity="0"/>${quad(L, 0, 0, 1, .018, '#4a4244')}${quad(R, 0, 0, 1, .018, '#332d2f')}
 ${band(L, 9)}${band(R, 7)}
 ${quad(R, .2, .5, .5, .84, '#f2bd3b')}${quad(R, .23, .52, .47, .82, '#c98d1c')}${quad(R, .345, .52, .355, .82, '#f6d06a')}`);
// --- Training
const plate = (x, w, h, f) => `<rect x="${x - w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="22" fill="${f}"/><rect x="${x - w / 2 + 12}" y="${-h / 2 + 22}" width="10" height="${h - 44}" rx="5" fill="#fff" opacity=".28"/>`;
C.trenirovki = wrap([[0, '#ff3d5a'], [.55, '#ff7a3d'], [1, '#ffc24a']], lg('bar', [[0, '#fff'], [.5, '#c9d2dc'], [1, '#7f8b98']]) + lg('p1', [[0, '#2b3445'], [1, '#0e131d']]) + lg('p2', [[0, '#3d4a61'], [1, '#182030']]),
 `<circle cx="540" cy="540" r="400" fill="#fff" opacity=".13"/><circle cx="540" cy="540" r="300" fill="#fff" opacity=".16"/>
 <ellipse cx="540" cy="860" rx="270" ry="26" fill="#7a1420" opacity=".25"/>
 <g transform="translate(540 540) rotate(-28)"><rect x="-385" y="-27" width="770" height="54" rx="20" fill="url(#bar)"/><rect x="-140" y="-34" width="280" height="68" rx="16" fill="#1a2130"/>${Array.from({ length: 11 }, (_, i) => `<rect x="${-122 + i * 23}" y="-34" width="7" height="68" fill="#44506a"/>`).join('')}
 ${plate(-190, 86, 400, 'url(#p1)')}${plate(-282, 74, 300, 'url(#p2)')}${plate(190, 86, 400, 'url(#p1)')}${plate(282, 74, 300, 'url(#p2)')}</g>`);
// --- Saudi: palms on dunes
const palm = (x, y, s, h) => { const top = -h, fr = [[-172, 40], [-150, -45], [-85, -112], [0, -140], [85, -112], [150, -45], [172, 40]];
 return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-17 0Q-26 ${top / 2} -9 ${top}H9Q-2 ${top / 2} 19 0Z" fill="#8a4a1c"/>${Array.from({ length: Math.floor(h / 34) }, (_, i) => `<path d="M-19 ${-14 - i * 34}q16 10 32 0" stroke="#5c2d0d" stroke-width="5" fill="none"/>`).join('')}
 ${fr.map(([dx, dy], i) => { const cx = dx * .55, cy = dy - 62; return `<path d="M0 ${top}Q${cx} ${top + cy} ${dx} ${top + dy}Q${cx * .85} ${top + cy + 58} 0 ${top}Z" fill="${i % 2 ? '#0c8a4c' : '#0a6f3e'}"/>`; }).join('')}
 <g fill="#e8862a">${[[-20, 22], [0, 30], [20, 22], [-10, 42], [11, 44]].map(([a, b]) => `<circle cx="${a}" cy="${top + b}" r="12"/>`).join('')}</g></g>`; };
C.saudiya = wrap([[0, '#1f8fe0'], [.5, '#7fd3f2'], [.75, '#ffe6a6'], [1, '#ffe6a6']], lg('d1', [[0, '#ffc95c'], [1, '#f08a24']]) + lg('d2', [[0, '#ffb23e'], [1, '#df6a18']]) + lg('d3', [[0, '#ffd77a'], [1, '#f39a2e']]),
 `${sun(690, 400, 120)}<path d="M0 730Q250 610 520 700T1080 640V1080H0Z" fill="url(#d1)"/>${palm(655, 745, .8, 300)}<path d="M0 830Q330 690 640 790T1080 750V1080H0Z" fill="url(#d2)"/>${palm(440, 800, 1.25, 330)}<path d="M0 900Q300 780 620 870T1080 860V1080H0Z" fill="url(#d3)"/>`);
// --- Moscow City towers
const T = (pts, f) => `<polygon points="${pts}" fill="${f}"/>`;
const lines = (x, y0, y1, w, sl = 0) => Array.from({ length: Math.floor((y1 - y0) / 24) }, (_, i) => `<path d="M${x} ${y0 + i * 24}l${w} ${sl}" stroke="#fff" stroke-opacity=".28" stroke-width="4"/>`).join('');
C.moskva = wrap([[0, '#5b3df0'], [.45, '#c04fe0'], [.75, '#ff8fa8'], [1, '#ffc9a0']], lg('g1', [[0, '#9fe6ff'], [1, '#2f6fe0']], 1, 1) + lg('g2', [[0, '#ffe08a'], [1, '#f0843a']], 1, 1) + lg('g3', [[0, '#4a5be8'], [1, '#1b2a86']], 1, 1) + lg('w', [[0, '#6a4be0'], [1, '#2c1f8a']]),
 `${sun(320, 420, 95)}<g fill="#7a3fd0" opacity=".45"><rect x="90" y="650" width="110" height="170"/><rect x="205" y="600" width="70" height="220"/><rect x="810" y="620" width="90" height="200"/><rect x="905" y="670" width="110" height="150"/></g>
 ${T('520,820 520,250 575,205 630,250 630,820', 'url(#g3)')}${lines(520, 270, 820, 110)}<rect x="571" y="150" width="8" height="60" fill="#dfe8ff"/>
 ${T('395,820 395,400 500,330 500,820', 'url(#g2)')}${lines(395, 420, 820, 105)}
 ${T('655,820 640,640 662,480 700,330 745,300 752,480 772,640 765,820', 'url(#g1)')}${lines(656, 500, 820, 104, -16)}
 ${T('285,820 285,560 380,520 380,820', 'url(#g1)')}${lines(285, 580, 820, 95)}
 ${T('455,820 455,600 545,570 545,820', '#fff2df')}${Array.from({ length: 9 }, (_, i) => `<path d="M467 ${620 + i * 22}h66" stroke="#c9843f" stroke-width="7" stroke-dasharray="12 6"/>`).join('')}
 <rect y="815" width="1080" height="265" fill="url(#w)"/><g stroke="#ffd9b8" stroke-width="7" stroke-linecap="round" opacity=".75"><path d="M330 850h180M560 850h210M390 885h110M540 885h170M430 920h220M480 955h120"/></g>`);
const names = { trenirovki: 'Тренировки', medina: 'Медина', mekka: 'Мекка', saudiya: 'Саудия', moskva: 'Москва' };
(async () => { fs.mkdirSync(OUT, { recursive: true }); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1080 } });
 for (const k in names) { await p.setContent(`<body style="margin:0">${C[k]}`); await p.screenshot({ path: `${OUT}/${k}.png` }); }
 const uri = k => 'data:image/png;base64,' + fs.readFileSync(`${OUT}/${k}.png`).toString('base64');
 const row = (d, f) => `<div style="display:flex;gap:${d * .22}px;justify-content:center;margin:26px 0">${Object.keys(names).map(k => `<div style="text-align:center;font:${f}px sans-serif"><div style="width:${d}px;height:${d}px;border-radius:50%;padding:${d * .035}px;border:${d * .03}px solid #dbdfe6"><img src="${uri(k)}" style="width:100%;border-radius:50%"></div><div style="margin-top:8px">${names[k]}</div></div>`).join('')}</div>`;
 await p.setViewportSize({ width: 1500, height: 480 }); await p.setContent(`<body style="margin:0;background:#fff">${row(220, 24)}${row(80, 13)}`); await p.screenshot({ path: `${OUT}/preview.png` }); await b.close(); })();
