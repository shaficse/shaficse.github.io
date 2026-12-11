import { spawn } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { serveSite } from './qa-site.mjs';

const site = await serveSite();
const temp = await mkdtemp(join(tmpdir(), 'portfolio-lighthouse-'));
try {
  const cli = fileURLToPath(import.meta.resolve('lighthouse/cli/index.js'));
  const desktop = process.argv.includes('--desktop');
  const paths = process.argv.slice(2).filter(arg => arg !== '--desktop');
  for (const path of paths.length ? paths : ['index.html', 'jp.html', 'publications.html', 'projects.html']) {
    const report = join(temp, 'lhr.json');
    const args = [cli, new URL(path, site.url).href, '--chrome-flags=--headless --disable-gpu',
      '--quiet', '--only-categories=performance,accessibility,best-practices,seo',
      '--output=json', '--output-path=' + report];
    if (desktop) args.push('--preset=desktop');
    const exit = await new Promise((resolve, reject) => {
      const child = spawn(process.execPath, args, {
        stdio: 'inherit',
        env: { ...process.env, CHROME_PATH: process.env.CHROME_PATH || chromium.executablePath() },
      });
      child.once('error', reject);
      child.once('exit', resolve);
    });
    if (exit !== 0) throw Error('Lighthouse failed on ' + path);
    const lhr = JSON.parse(await readFile(report, 'utf8'));
    const scores = Object.fromEntries(Object.entries(lhr.categories).map(([id, cat]) => [id, Math.round(cat.score * 100)]));
    const metrics = Object.fromEntries(['largest-contentful-paint', 'cumulative-layout-shift', 'total-blocking-time'].map(id => [id, lhr.audits[id].displayValue]));
    console.log(JSON.stringify({ path, formFactor: desktop ? 'desktop' : 'mobile', version: lhr.lighthouseVersion, browser: lhr.environment.hostUserAgent, scores, metrics }));
  }
} finally {
  await site.close();
  await rm(temp, { recursive: true, force: true });
}
