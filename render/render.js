// Renders <out>/page.html frame by frame with Chromium and encodes it with ffmpeg.
// Usage:
//   node render.js video <out dir> <dest.mp4>
//   node render.js still <out dir> <dest prefix> <t> [<t> ...]   (PNG at each second t)
// Chromium: $CHROMIUM, else the newest ~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome.
const { chromium } = require('playwright-core');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const FPS = 25;

function chromiumPath() {
  if (process.env.CHROMIUM) return process.env.CHROMIUM;
  const base = path.join(process.env.HOME, '.cache/ms-playwright');
  const dirs = fs.readdirSync(base).filter(d => /^chromium-\d+$/.test(d))
    .sort((a, b) => +b.split('-')[1] - +a.split('-')[1]);
  for (const d of dirs) {
    const p = path.join(base, d, 'chrome-linux64/chrome');
    if (fs.existsSync(p)) return p;
  }
  throw new Error('no Chromium found: set CHROMIUM');
}

(async () => {
  const [, , mode, outDir, dest, ...times] = process.argv;
  const out = path.resolve(outDir);
  const browser = await chromium.launch({ executablePath: chromiumPath() });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.join(out, 'page.html'));
  await page.evaluate(() => document.fonts.ready);
  if (mode === 'still') {
    for (const t of times) {
      await page.evaluate(x => window.setT(x), +t);
      await page.screenshot({ path: `${dest}-${t}.png` });
    }
  } else if (mode === 'video') {
    const total = await page.evaluate(() => window.DATA.total);
    const n = Math.ceil(total * FPS);
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
      '-i', path.join(out, 'narration.wav'), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', dest],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) {
      await page.evaluate(x => window.setT(x), i / FPS);
      const buf = await page.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 250 === 0) console.error(`frame ${i}/${n}`);
    }
    ff.stdin.end();
    const code = await new Promise(r => ff.on('close', r));
    if (code !== 0) throw new Error('ffmpeg exited with ' + code);
  } else {
    throw new Error('mode must be video or still');
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
