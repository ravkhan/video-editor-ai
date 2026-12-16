// Renders <dir>/scene.html to MP4 (1080x1920, 30 fps, no audio).
// Usage: node tools/render.js <dir> <out.mp4> | <dir> <prefix> --stills t1,t2 | <dir> --design (writes <dir>/design.json)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [dir, out, flag, val] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', e => console.error('PAGE ERROR', e.message));
  await page.goto('file://' + path.resolve(dir, 'scene.html'));
  await page.evaluate(() => window.ready);
  const stage = await page.$('#stage');
  if (out === '--design') {
    fs.writeFileSync(path.join(dir, 'design.json'), JSON.stringify(await page.evaluate(() => window.DESIGN)));
  } else if (flag === '--stills') {
    for (const t of val.split(',').map(Number)) {
      await page.evaluate(t => window.render(t), t);
      await stage.screenshot({ path: `${out}-${t}.jpg`, type: 'jpeg', quality: 80 });
    }
  } else {
    const fps = 30, duration = await page.evaluate(() => window.DURATION);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    const total = Math.round(duration * fps);
    for (let f = 0; f < total; f++) {
      await page.evaluate(t => window.render(t), f / fps);
      const buf = await stage.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (f % 300 === 0) console.log(`${dir}: frame ${f}/${total}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
    console.log('done:', out);
  }
  await browser.close();
})();
