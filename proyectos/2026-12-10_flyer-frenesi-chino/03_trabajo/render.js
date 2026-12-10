// Uso: node render.js v01 [escala]
const { chromium } = require("playwright");
const path = require("path");
const v = process.argv[2] || "v01";
const scale = +(process.argv[3] || 1);
const out = path.join(__dirname, "../04_salidas/borradores");
const formatos = [["post", 1350], ["story", 1920]];
(async () => {
  const b = await chromium.launch();
  for (const [n, h] of formatos) {
    const p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: scale });
    await p.goto("file://" + path.join(__dirname, "flyer.html") + "?h=" + h);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    const f = path.join(out, `flyer-frenesi_${n}_${v}.png`);
    await p.locator("#flyer").screenshot({ path: f });
    console.log(f);
  }
  await b.close();
})();
