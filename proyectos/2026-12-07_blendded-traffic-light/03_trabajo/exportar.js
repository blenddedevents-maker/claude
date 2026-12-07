// Exporta cartel.html a PNG. Uso: node exportar.js salida.png [escala]
const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2], scale = +(process.argv[3] || 1);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
  await p.goto('file://' + __dirname + '/cartel.html');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out });
  await b.close(); console.log('OK', out);
})();
