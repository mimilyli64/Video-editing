// Render the overlay timeline to transparent PNG frames: node gfx.cjs <data.json> <outdir> <nframes> <fps> [only=i,j,...]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [data, out, n, fps, only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, 'nye2.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(d => window.setData(d), JSON.parse(fs.readFileSync(data, 'utf8')));
  const list = only ? only.split(',').map(Number) : [...Array(+n).keys()];
  for (const i of list) { await p.evaluate(t => window.setT(t), i / +fps); await p.screenshot({ path: path.join(out, `${String(i).padStart(5, '0')}.png`), omitBackground: true }); }
  await b.close();
})();
