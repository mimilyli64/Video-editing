// Render the overlay to transparent PNG frames: node gfx.cjs <data.json> <outdir> <fps> <i,j,...>
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [data, out, fps, list] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'mg_l1h.html')); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(d => window.setData(d), JSON.parse(fs.readFileSync(data, 'utf8')));
  for (const i of list.split(',').map(Number)) {
    await p.evaluate(t => window.setT(t), i / +fps);
    await p.screenshot({ path: path.join(out, `${String(i).padStart(5, '0')}.png`), omitBackground: true });
  }
  await b.close();
})();
