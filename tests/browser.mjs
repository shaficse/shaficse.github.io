import assert from 'node:assert/strict';
import { readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { createRequire } from 'node:module';
import { chromium } from 'playwright';
import { root, serveSite } from '../scripts/qa-site.mjs';

const require = createRequire(import.meta.url);
const widths = [320, 390, 768, 1024, 1440];
const pages = (await readdir(root)).filter(name => name.endsWith('.html')).sort();
const takeScreenshots = process.argv.includes('--screenshots');
const errors = new Set();
const site = await serveSite();
let browser;

async function checkLayout(page, name, width) {
  await page.setViewportSize({ width, height: width === 390 ? 844 : 900 });
  const response = await page.goto(site.url + name);
  assert.equal(response.status(), 200, name);
  assert.equal(await page.locator('main h1').count(), 1, name);
  const layout = await page.evaluate(() => {
    const clipped = [...document.querySelectorAll('main *')].filter(el => {
      const box = el.getBoundingClientRect();
      return box.width && (box.right > innerWidth + 1 || box.left < -1);
    });
    return {
      overflow: document.documentElement.scrollWidth > innerWidth,
      elements: clipped.slice(0, 5).map(el => el.tagName + '.' + el.className),
    };
  });
  assert.equal(layout.overflow, false, name + ' overflows at ' + width + 'px: ' + layout.elements.join(', '));
  if (name === 'index.html' || name === 'jp.html') {
    const crop = await page.locator('.profile-photo').evaluate(link => {
      const box = link.getBoundingClientRect();
      const style = getComputedStyle(link);
      const image = getComputedStyle(link.querySelector('img'));
      return { ratio: box.width / box.height, radius: style.borderRadius, overflow: style.overflow, fit: image.objectFit };
    });
    assert(Math.abs(crop.ratio - 0.8) < 0.001, name + ' portrait ratio at ' + width + 'px');
    assert.equal(crop.radius, '50%');
    assert.equal(crop.overflow, 'hidden');
    assert.equal(crop.fit, 'cover');
  }
  if (takeScreenshots && name === 'index.html' && [390, 1440].includes(width)) {
    await page.screenshot({ path: join(root, 'docs', 'qa', 'after-' + width + '.png'), animations: 'disabled' });
  }
}

async function axeScan(page, name, width) {
  await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
  const violations = await page.evaluate(async () => {
    const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22a', 'wcag22aa'];
    const { violations } = await axe.run(document, { runOnly: { type: 'tag', values: tags } });
    return violations.map(v => v.id + ' ' + v.nodes.map(node => node.target.join(' ')).join(', '));
  });
  if (violations.length) errors.add(name + ' @ ' + width + ': ' + violations.join(' / '));
}

async function checkImages(page, name) {
  for (const image of await page.locator('main img').all()) {
    await image.scrollIntoViewIfNeeded();
    assert(await image.isVisible(), name + ' image visibility');
    await image.evaluate(img => img.decode());
    assert(await image.evaluate(img => img.naturalWidth > 0), name + ' image decoding');
  }
}

async function checkLanding(page, name) {
  const japanese = name === 'jp.html';
  const suffix = japanese ? '-ja.html' : '.html';
  const sections = ['research', 'publications', 'experience', 'teaching'];
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(site.url + name);
  assert.deepEqual(await page.locator('main > *').evaluateAll(els => els.map(el => el.id)), ['hero']);
  assert.equal(await page.locator('h2, footer').count(), 0);
  assert.equal(await page.locator('main h1').innerText(), 'Md Shafi Ud Doula');
  const headline = japanese ? 'AI研究者｜デジタルフォレンジックとAIの教育者' : 'AI Researcher | Digital Forensics & AI Educator';
  const role = japanese ? 'シニアAI研究開発エンジニア' : 'Senior AI R&D Engineer';
  assert.equal(await page.locator('.identity').innerText(), headline);
  assert.equal(await page.locator('.affiliation').innerText(), role + ' · Deloitte Tohmatsu LLC');
  assert.match(await page.locator('#about').innerText(), japanese ? /^Shafiは.+デジタル証拠/ : /^Shafi .+teaching interests/);
  const profile = JSON.parse(await page.locator('script[type="application/ld+json"]').textContent());
  assert.equal(profile.headline, headline);
  assert.equal(profile.mainEntity.jobTitle, role);
  assert.equal(profile.mainEntity.worksFor.name, 'Deloitte Tohmatsu LLC');
  const portrait = 'assets/images/shafi-fy27-cutout.png';
  assert.equal(await page.locator('.profile-photo').getAttribute('href'), portrait);
  assert.equal(await page.locator('.profile-photo img').getAttribute('src'), portrait);
  assert.match(await page.locator('.profile-photo img').evaluate(img => new URL(img.currentSrc).pathname),
    /\/shafi-fy27-cutout-(480|960)\.webp$/);
  assert.equal(await page.locator('meta[property="og:image"]').getAttribute('content'), 'https://shafidoula.github.io/' + portrait);
  assert.equal(await page.locator('main img').count(), 1);
  await checkImages(page, name);
  const frame = await page.locator('.profile-photo').evaluate(el => {
    const style = getComputedStyle(el);
    return [style.borderWidth, style.padding];
  });
  assert.deepEqual(frame, ['0px', '0px']);
  const cornerAlpha = await page.locator('.profile-photo img').evaluate(img => {
    const context = document.createElement('canvas').getContext('2d');
    context.drawImage(img, 0, 0);
    return context.getImageData(0, 0, 1, 1).data[3];
  });
  assert.equal(cornerAlpha, 0, 'The portrait should be transparent over the oval background.');
  assert.deepEqual(await page.locator('#contact a').evaluateAll(els => els.map(el => el.href)), [
    'mailto:mdshafiud.doula@alumni.ait.asia',
    'https://github.com/shaficse',
    'https://www.linkedin.com/in/shafi-doula-157063150',
    'https://orcid.org/0009-0007-6948-7768',
    'https://scholar.google.com/citations?user=0TuGmmcAAAAJ&hl=en',
  ]);
  assert.deepEqual(await page.locator('#primary-nav a:visible').evaluateAll(els => els.map(el => el.getAttribute('href'))),
    sections.map(section => section + suffix));
  for (const section of sections) {
    const route = section + suffix;
    await page.locator('#primary-nav a[href="' + route + '"]').click();
    assert.equal(new URL(page.url()).pathname, '/' + route);
    assert(await page.locator('main h1').isVisible());
    if (section === 'research') {
      assert(await page.locator('#news li').count() > 0);
      assert(await page.locator('.fusion-figure').getByText('YOLOv7').isVisible());
      assert.equal(await page.locator('.fusion-figure a').getAttribute('href'), 'Research-and-Collaboration/Debris.png');
      assert.equal(await page.locator('.study-grid .study-art picture').count(), 3);
    }
    if (section === 'teaching') {
      assert.equal(await page.locator('main > #workshops h2').innerText(), japanese ? '実務家向けワークショップ案' : 'Proposed workshops');
      assert.equal(await page.locator('#workshops article picture img[alt]:not([alt=""])').count(), 3);
      assert.equal(await page.locator('#workshops article p').count(), 0);
      assert.equal(await page.locator('#workshops a').getAttribute('href'), 'mailto:mdshafiud.doula@alumni.ait.asia');
      assert.equal(await page.locator('#workshops time').count(), 0);
      assert.equal(await page.locator('#talks img[src^="photos/"]').count(), 3);
    }
    if (section === 'experience') {
      const cases = page.locator('#engineering-cases h3 a');
      assert.equal(await cases.count(), 3);
      for (const study of await cases.all()) {
        await study.click();
        assert(await page.locator('.case-evidence figure').isVisible());
        assert(await page.locator('#scope p').isVisible());
        assert(await page.locator('.case-sources a[href*="/blob/"]').isVisible());
        await page.locator('.case-back a').click();
      }
      assert.equal(await page.locator('#employment img[src="logos/dl.png"]').count(), 1);
      const roles = page.locator('#employment .timeline details');
      assert.equal(await roles.count(), 3);
      await roles.first().locator('summary').click();
      assert(await roles.first().getByText('Deloitte Tohmatsu LLC').isVisible());
      const degrees = page.locator('#education details');
      assert.equal(await degrees.count(), 2);
      assert.equal(await page.locator('#education h2').innerText(), japanese ? '学歴' : 'Education');
      assert.match(await degrees.first().locator('summary').innerText(), japanese ? /最優秀学位論文賞/ : /Best Thesis Award/);
      await degrees.first().locator('summary').click();
      assert(await degrees.first().locator('em').isVisible());
    }
    if (section === 'teaching' || section === 'experience') await checkImages(page, route);
    await page.locator('.brand').click();
    assert.equal(new URL(page.url()).pathname, '/' + name);
  }
  await page.goto(site.url + name + '#projects');
  await page.waitForURL(site.url + 'projects' + suffix);
  assert(await page.locator('#selected h2').isVisible());
  await page.goto(site.url + name + '#education');
  await page.waitForURL(site.url + 'experience' + suffix + '#education');
  assert(await page.locator('#education h2').isVisible());
}

async function checkCatalog(page, name) {
  await page.goto(site.url + name);
  const form = page.locator('form[data-filters]');
  assert(await form.isVisible(), name + ' controls');
  const all = await page.locator('[data-entry]').count();
  assert(all > 1);
  for (const select of await form.locator('select').all()) {
    const options = await select.locator('option').allTextContents();
    assert(options.length > 1);
    let narrowed = false;
    for (let i = 1; i < options.length; i++) {
      await select.selectOption({ index: i });
      const visible = await page.locator('[data-entry]:visible').count();
      if (visible > 0 && visible < all) {
        narrowed = true;
        break;
      }
    }
    assert(narrowed, name + ' filter ' + await select.getAttribute('name'));
    await select.selectOption({ index: 0 });
  }
  // Pick a real record so the combined facet test always has a valid match.
  const records = await page.locator('[data-entry]').evaluateAll(entries => entries.map(entry => ({ ...entry.dataset })));
  const facets = await form.locator('select').evaluateAll(selects => selects.map(select => select.name));
  for (const field of facets) await form.locator('select[name="' + field + '"]').selectOption(records[0][field]);
  const expected = records.filter(record => facets.every(key => record[key] === records[0][key])).length;
  assert.equal(await page.locator('[data-entry]:visible').count(), expected, name + ' combined facets');
  await form.locator('button[type="reset"]').click();
  await page.waitForFunction(() => [...document.querySelectorAll('[data-entry]')].every(entry => !entry.hidden));
  const query = form.locator('input[type="search"]');
  if (name.startsWith('projects')) {
    assert.equal(await page.locator('#selected .project-preview').count(), 3);
    assert.equal(await page.locator('#selected mark').innerText(), 'quarterly');
    assert.equal(await page.locator('#selected table').count(), 2);
    const remaining = page.locator('#more-projects details');
    assert.equal(await remaining.count(), all - 3);
    await remaining.first().locator('summary').click();
    assert(await remaining.first().locator('a[href^="https://github.com/"]').isVisible());
    assert.equal(await query.count(), 1);
    await query.fill('zznonexistentzz');
    assert.equal(await page.locator('[data-entry]:visible').count(), 0);
    assert(await page.locator('[data-empty]').isVisible());
    await query.fill('Ollama');
    const count = await page.locator('[data-entry]:visible').count();
    assert(count > 0 && count < all, name + ' search');
    await query.fill('');
  } else {
    const firstAuthor = page.locator('.first-author');
    assert.equal(await firstAuthor.count(), 3);
    assert.equal(await page.locator('.paper-row .authors').count(), 0);
    const debris = page.locator('.paper-row').filter({ has: page.locator('a[href^="paper-floating-debris"]') });
    assert(await debris.locator('.first-author').isVisible());
    assert(await debris.locator('.paper-takeaway').isVisible());
    await debris.locator('h3 a').click();
    assert(await page.locator('.byline').isVisible());
    assert(await page.locator('#citation summary').isVisible());
    await page.goBack();
  }
  assert.equal(await page.locator('[data-entry]:visible').count(), all, name + ' reset');
}

async function checkLanguage(page, name) {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(site.url + name);
  const section = page.locator('main section[id]').first();
  const id = await (await section.count() ? section : page.locator('main[id]')).getAttribute('id');
  await page.goto(site.url + name + '#' + id);
  const alternate = page.locator('a.lang-link').filter({ visible: true }).first();
  await alternate.click();
  assert(new URL(page.url()).pathname.endsWith(name === 'index.html' ? '/jp.html' : '-ja.html'));
  assert.equal(new URL(page.url()).hash, '#' + id);
  assert.equal(await page.locator('html').getAttribute('lang'), 'ja');
}

async function checkKeyboard(page) {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(site.url);
  await page.keyboard.press('Tab');
  const first = page.locator(':focus');
  assert((await first.getAttribute('href'))?.startsWith('#'), 'First Tab should reach the skip link.');
  await page.keyboard.press('Enter');
  assert(await page.locator('main').evaluate(el => el.contains(document.activeElement)), 'Skip must move focus to main.');
  await page.goto(site.url + 'research.html');
  const toggle = page.locator('.menu-toggle');
  await toggle.focus();
  await page.keyboard.press('Space');
  assert.equal(await toggle.getAttribute('aria-expanded'), 'true');
  await page.keyboard.press('Tab');
  assert(await page.locator('#primary-nav').evaluate(el => el.contains(document.activeElement)));
  await page.keyboard.press('Escape');
  assert.equal(await toggle.getAttribute('aria-expanded'), 'false');
  assert(await toggle.evaluate(el => el === document.activeElement));
}

async function checkNoScript(browser) {
  const context = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 320, height: 800 } });
  try {
    const page = await context.newPage();
    for (const route of ['index.html', 'jp.html', 'projects.html', 'publications-ja.html']) {
      await page.goto(site.url + route);
      assert(await page.locator('main h1').isVisible());
      assert(await page.locator('#primary-nav a').first().isVisible(), route + ' static nav');
      const controls = page.locator('form[data-filters]');
      if (await controls.count()) {
        assert.equal(await controls.isVisible(), false, 'Inactive filter controls should be hidden');
        assert.equal(await page.locator('[data-entry]:visible').count(), await page.locator('[data-entry]').count());
      }
      if (route === 'projects.html') {
        const method = page.locator('#selected details').first();
        await method.locator('summary').focus();
        await page.keyboard.press('Enter');
        assert(await method.locator('a[href^="https://github.com/"]').isVisible());
        assert(await method.locator('a[href^="case-"]').isVisible());
      }
      const lang = await page.locator('html').getAttribute('lang');
      await page.locator('.lang-link:visible').first().click();
      assert.equal(await page.locator('html').getAttribute('lang'), lang === 'en' ? 'ja' : 'en');
      const english = route.replace('-ja', '');
      const expected = lang === 'en' ? (route === 'index.html' ? 'jp.html' : route.replace('.html', '-ja.html')) : (route === 'jp.html' ? 'index.html' : english);
      assert.equal(new URL(page.url()).pathname, '/' + expected);
    }
  } finally {
    await context.close();
  }
}

try {
  browser = await chromium.launch();
  const page = await browser.newPage();
  page.on('pageerror', error => errors.add(error.message));
  page.on('console', msg => { if (msg.type() === 'error') errors.add(msg.text()); });
  page.on('response', response => {
    if (response.status() >= 400 && response.url().startsWith(site.url)) errors.add(response.status() + ' ' + response.url());
  });
  let scans = 0;
  for (const width of widths) {
    for (const name of pages) {
      await checkLayout(page, name, width);
      if ([390, 1440].includes(width)) {
        await axeScan(page, name, width);
        scans++;
      }
    }
  }
  for (const name of ['publications.html', 'publications-ja.html', 'projects.html', 'projects-ja.html']) {
    await checkCatalog(page, name);
  }
  for (const name of ['index.html', 'publications.html', 'projects.html', 'case-langgraph-ollama-contract-review.html']) await checkLanguage(page, name);
  for (const stem of ['cv', 'cv-ja', 'resume', 'resume-ja']) {
    await page.goto(site.url + stem + '.html');
    assert.equal(await page.locator('a[download]').count(), 0, stem + ' offers a download');
    const response = await page.request.get(site.url + stem + '.pdf');
    assert.equal(response.status(), 200);
    assert.equal(response.headers()['content-type'], 'application/pdf');
    assert.equal((await response.body()).subarray(0, 5).toString(), '%PDF-');
  }
  for (const name of ['index.html', 'jp.html']) await checkLanding(page, name);
  await checkKeyboard(page);
  await checkNoScript(browser);
  assert.deepEqual([...errors], [], 'Console, response or automated accessibility failures');
  console.log(pages.length + ' routes passed at ' + widths.join(', ') + 'px; ' + scans + ' axe scans passed.');
  console.log('Bilingual filters, searches, language links, keyboard menu and no-script checks passed.');
} finally {
  await browser?.close();
  await site.close();
}
