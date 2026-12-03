const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const scale = parseFloat(process.argv[2] || '1');
  fs.rmSync(__dirname + '/out', { recursive: true, force: true });
  fs.mkdirSync(__dirname + '/out');
  const b = await chromium.launch({args:['--allow-file-access-from-files']});
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: scale });
  await p.goto('file://' + __dirname + '/deck.html');
  await p.waitForSelector('body[data-ready="1"]', {timeout: 20000});
  await p.waitForTimeout(500);
  for (let i = 1; i <= 5; i++) {
    const el = await p.$('#s' + i);
    await el.screenshot({ path: __dirname + '/out/slide' + i + '.png' });
  }
  await b.close();
})();
