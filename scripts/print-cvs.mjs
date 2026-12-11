import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile, writeFile, rename, mkdtemp, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { chromium } from 'playwright';
import { root, serveSite } from './qa-site.mjs';

const stems = ['cv', 'cv-ja', 'resume', 'resume-ja'];
const manifest = join(root, 'docs', 'qa', 'pdf-sources.json');
const digest = data => createHash('sha256').update(data).digest('hex');

async function fingerprints(staging = root) {
  const css = await readFile(join(root, 'style.css'));
  const headingFont = await readFile(join(root, 'assets/fonts/stix-two-text-latin.woff2'));
  const exporter = await readFile(new URL(import.meta.url));
  const hashes = {};
  for (const stem of stems) {
    const html = await readFile(join(root, stem + '.html'));
    hashes[stem] = {
      source: digest(Buffer.concat([html, css, headingFont, exporter])),
      pdf: digest(await readFile(join(staging, stem + '.pdf'))),
    };
  }
  return hashes;
}

if (process.argv.includes('--check')) {
  const recorded = JSON.parse(await readFile(manifest, 'utf8'));
  assert.deepEqual(await fingerprints(), recorded, 'CV source or PDF changed; run npm run pdf and review the exports.');
  console.log('All four CV exports match their recorded inputs and PDF checksums.');
} else {
  const staging = await mkdtemp(join(tmpdir(), 'portfolio-cvs-'));
  const site = await serveSite();
  let browser;
  try {
    browser = await chromium.launch();
    const page = await browser.newPage({ javaScriptEnabled: false });
    for (const stem of stems) {
      const response = await page.goto(site.url + stem + '.html', { waitUntil: 'networkidle' });
      assert.equal(response.status(), 200);
      await page.emulateMedia({ media: 'print' });
      await page.evaluate(async () => {
        // PDF annotations must remain usable when the file is opened offline.
        const canonical = document.querySelector('link[rel="canonical"]').href;
        for (const link of document.querySelectorAll('a[href]')) {
          const target = link.getAttribute('href');
          if (!target.startsWith('#')) link.href = new URL(target, canonical).href;
        }
        await document.fonts.ready;
      });
      const pdf = await page.pdf({
        path: join(staging, stem + '.pdf'), format: 'A4', preferCSSPageSize: true,
        printBackground: true, tagged: true, outline: true, displayHeaderFooter: false,
        margin: { top: '16mm', right: '16mm', bottom: '16mm', left: '16mm' },
      });
      assert(!pdf.includes(Buffer.from(site.url)), 'PDF contains a loopback link: ' + stem);
    }
    const hashes = await fingerprints(staging);
    for (const stem of stems) await rename(join(staging, stem + '.pdf'), join(root, stem + '.pdf'));
    await writeFile(manifest, JSON.stringify(hashes, null, 2) + '\n');
    console.log('Exported four tagged CV PDFs and refreshed the source manifest.');
  } finally {
    await browser?.close();
    await site.close();
    await rm(staging, { recursive: true, force: true });
  }
}
