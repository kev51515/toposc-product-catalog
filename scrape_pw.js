const { chromium } = require('playwright');

const PAGES = [
  { id: 'IR-QXXD', url: 'https://www.toposc.com/product-hightorque-qx-series-qxxd' },
  { id: 'IR-QX-TORQUE-MULT', url: 'https://www.toposc.com/product-hightorque-qx-torque-multiplier' },
  { id: 'IR-QX-LIMITLESS', url: 'https://www.toposc.com/product-hightorque-qx-limitless' },
  { id: 'STANLEY-B12LA', url: 'https://www.toposc.com/product-hightorque-stanley-b12la' },
  { id: 'STANLEY-B12LB', url: 'https://www.toposc.com/product-hightorque-stanley-b12lb' },
  { id: 'STANLEY-B12P', url: 'https://www.toposc.com/product-hightorque-stanley-b12p' },
  { id: 'STANLEY-B23LA', url: 'https://www.toposc.com/product-hightorque-stanley-b23la' },
  { id: 'STANLEY-B23LB', url: 'https://www.toposc.com/product-hightorque-stanley-b23lb' },
  { id: 'STANLEY-B33LA', url: 'https://www.toposc.com/product-hightorque-stanley-b33la' },
  { id: 'STANLEY-B44L', url: 'https://www.toposc.com/product-hightorque-stanley-b44l' },
  { id: 'HANTAS-MD-MINI-CTL', url: 'https://www.toposc.com/product-hantas-md-mini' },
  { id: 'HANTAS-MD-CTL', url: 'https://www.toposc.com/product-hantas-md' },
];

const BAD_PATTERNS = ['-all.webp', 'all.webp', 'features', 'automation', 'application', 'torque-recomm', 'schematic', 'poster', 'solution'];

function isBad(url) {
  const fname = url.split('/').pop().toLowerCase();
  return BAD_PATTERNS.some(p => fname.includes(p) || url.toLowerCase().includes(p));
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const results = {};

  for (const { id, url } of PAGES) {
    console.log(`\n[${id}] ${url}`);
    try {
      const page = await browser.newPage();
      const response = await page.goto(url, { waitUntil: 'networkidle', timeout: 20000 });
      const status = response ? response.status() : 0;
      console.log(`  Status: ${status}`);

      if (status !== 200) {
        console.log(`  ✗ Page not found`);
        await page.close();
        continue;
      }

      // Get all product image src attributes
      const imgs = await page.evaluate(() => {
        const all = [];
        document.querySelectorAll('img').forEach(img => {
          const src = img.src || img.dataset.src || '';
          if (src.includes('/storage/architecture/product')) all.push(src);
        });
        // Also check background-image styles
        document.querySelectorAll('[style]').forEach(el => {
          const m = el.style.backgroundImage.match(/url\(['"]?([^'"()]+)['"]?\)/);
          if (m && m[1].includes('/storage/architecture/product')) all.push(m[1]);
        });
        return [...new Set(all)];
      });

      console.log(`  Found ${imgs.length} product images`);
      imgs.forEach(i => console.log(`    ${i.split('/').pop()} ${isBad(i) ? '[BAD]' : '[OK]'}`));

      const good = imgs.filter(i => !isBad(i));
      if (good.length > 0) {
        results[id] = good[0];
        console.log(`  ✓ Best: ${good[0].split('/').pop()}`);
      } else {
        console.log(`  ✗ No good image found`);
      }
      await page.close();
    } catch (e) {
      console.log(`  ✗ Error: ${e.message}`);
    }
  }

  await browser.close();
  console.log('\n\n=== RESULTS ===');
  console.log(JSON.stringify(results, null, 2));
})();
