// Draws the three dial faces used as textures: node tools/dial.js  (needs Playwright + Chrome)
const { chromium } = require('playwright');
const path = require('path');
const DIALS = { blue: ['#2c4f7c', '#0b1830', '#eef2f8'], silver: ['#f4f2ec', '#a9aaa8', '#1c2026'], green: ['#2f6150', '#0a211b', '#eef2ea'] };
(async () => {
  const browser = await chromium.launch({ channel: 'chrome' });
  const page = await browser.newPage();
  await page.setContent('<link href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:wght@500&family=Jost:wght@400;500&display=swap" rel="stylesheet"><canvas width="2048" height="2048"></canvas><p style="font-family:Bodoni Moda">a</p><p style="font-family:Jost">a</p>', { waitUntil: 'networkidle' });
  await page.evaluate(() => Promise.all([document.fonts.load('500 90px "Bodoni Moda"'), document.fonts.load('500 40px Jost'), document.fonts.load('400 40px Jost')]));
  for (const [name, [inner, outer, ink]] of Object.entries(DIALS)) {
    const url = await page.evaluate(([inner, outer, ink]) => {
      const c = document.querySelector('canvas'), g = c.getContext('2d'), R = 1024;
      g.setTransform(1, 0, 0, 1, 0, 0);
      const bg = g.createRadialGradient(R, R * .8, 60, R, R, R);
      bg.addColorStop(0, inner); bg.addColorStop(1, outer); g.fillStyle = bg; g.fillRect(0, 0, 2048, 2048);
      g.translate(R, R);
      for (let i = 0; i < 1440; i++) { // sunburst brushing
        g.rotate(Math.PI / 720);
        g.strokeStyle = Math.random() > .5 ? `rgba(255,255,255,${Math.random() * .07})` : `rgba(0,0,0,${Math.random() * .09})`;
        g.lineWidth = 3; g.beginPath(); g.moveTo(0, 30); g.lineTo(0, R); g.stroke();
      }
      g.fillStyle = ink;
      for (let i = 0; i < 300; i++) { g.save(); g.rotate(i * Math.PI / 150); g.globalAlpha = i % 5 ? .55 : 1; g.fillRect(-2, -985, i % 5 ? 3 : 6, i % 5 ? 22 : 44); g.restore(); }
      g.textAlign = 'center';
      for (let i = 1; i <= 12; i++) { const a = i * Math.PI / 6; g.font = '400 40px Jost'; g.globalAlpha = .7; g.fillText(String(i * 5).padStart(2, '0'), Math.sin(a) * 905, -Math.cos(a) * 905 + 14); }
      g.globalAlpha = 1;
      g.letterSpacing = '16px'; g.font = '500 96px "Bodoni Moda"'; g.fillText('MERIDIAN', 8, -390);
      g.letterSpacing = '12px'; g.font = '500 40px Jost'; g.fillText('AUTOMATIC', 6, -310);
      g.letterSpacing = '6px'; g.font = '400 36px Jost'; g.globalAlpha = .8; g.fillText('No. 01  ·  100 m', 3, 440); g.globalAlpha = 1;
      return c.toDataURL('image/png');
    }, [inner, outer, ink]);
    require('fs').writeFileSync(path.join(__dirname, `dial-${name}.png`), Buffer.from(url.split(',')[1], 'base64'));
  }
  await browser.close();
})();
