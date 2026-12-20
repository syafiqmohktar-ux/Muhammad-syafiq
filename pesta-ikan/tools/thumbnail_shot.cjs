// Screenshot thumbnail/thumbnail.html to a JPG: node thumbnail_shot.cjs <abs html> <abs out.jpg> 1
const { chromium } = require('playwright');
(async () => {
  const [src, out, scale] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: +scale });
  await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.screenshot({ path: out, type: out.endsWith('.jpg') ? 'jpeg' : 'png', quality: out.endsWith('.jpg') ? 92 : undefined });
  await b.close();
})();
