// Render overlay PNGs (transparent) with Playwright.
// usage: node graphics.js spec.json   spec = [{name, w, h, html}]  -> writes name (abs path)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const FONTS = path.resolve(__dirname, '../../elmira-waqf/fonts');
const css = `
@font-face{font-family:Lora;src:url(file://${FONTS}/Lora-400.ttf);font-weight:400}
@font-face{font-family:Lora;src:url(file://${FONTS}/Lora-600.ttf);font-weight:600}
@font-face{font-family:Lora;src:url(file://${FONTS}/Lora-400i.ttf);font-style:italic}
@font-face{font-family:Amiri;src:url(file://${FONTS}/Amiri-400.ttf);font-weight:400}
@font-face{font-family:Amiri;src:url(file://${FONTS}/Amiri-700.ttf);font-weight:700}
:root{--green:#0f4a37;--gold:#c9a24a;--gold2:#e7cd8a;--cream:#f6efdf}
html,body{margin:0;background:transparent}
*{box-sizing:border-box}
`;

(async () => {
  const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 1 });
  for (const s of spec) {
    await page.setViewportSize({ width: s.w, height: s.h });
    await page.setContent(`<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${s.html}</body></html>`, { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: s.name, omitBackground: true, clip: { x: 0, y: 0, width: s.w, height: s.h } });
  }
  await browser.close();
})();
