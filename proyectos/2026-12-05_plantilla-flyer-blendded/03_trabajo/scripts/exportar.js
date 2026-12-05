// Renderiza la plantilla con una foto y guarda el PNG 1080x1350 + captura de la interfaz.
// Uso: node exportar.js plantilla.html foto.jpg salida.png [captura-ui.png|-] ['{"zoom":0.8}']
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, foto, out, ui, ajustes] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1180, height: 900 } });
  p.on('console', m => m.type() === 'error' && console.log('consola:', m.text()));
  await p.goto('file://' + path.resolve(html));
  await p.waitForFunction(() => window.listo);
  if (foto) { await p.setInputFiles('#foto', path.resolve(foto)); await p.waitForTimeout(800); }
  if (ajustes) await p.evaluate(a => { for (const [k, v] of Object.entries(a)) { const e = document.getElementById(k); if (e.type === 'checkbox') e.checked = v; else e.value = v; } window.render(); }, JSON.parse(ajustes));
  const data = await p.evaluate(() => document.getElementById('c').toDataURL('image/png'));
  require('fs').writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
  if (ui && ui !== '-') await p.screenshot({ path: ui, fullPage: true });
  await b.close(); console.log('ok', out);
})();
