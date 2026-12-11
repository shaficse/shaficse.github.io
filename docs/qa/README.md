# Browser and accessibility verification

## Environment and reproduction

The baseline is the English homepage at commit `656efea`. The screenshots show the same viewport sizes in each version. Desktop uses 1440 × 900 CSS pixels and mobile uses 390 × 844, both at a device scale factor of 1. The screenshot pair covers the first viewport. The reflow test checks complete documents at 320, 390, 768, 1024 and 1440 CSS pixels.

| Viewport | Baseline | Redesigned |
| --- | --- | --- |
| Desktop | [Before](before-1440.png) | [After](after-1440.png) |
| Mobile | [Before](before-390.png) | [After](after-390.png) |

Install Node.js 24.8 or later and run these commands from the repository root. The test and export commands each start and close their own local server.

```sh
npm ci
npx playwright install chromium
npm run test:html
npm run test:browser
npm run pdf:check
npm run lighthouse
npm run lighthouse -- --desktop index.html
```

On a Linux CI runner, use `npx playwright install --with-deps chromium`. Refresh the after screenshots with `npm run test:browser -- --screenshots`. To export both CVs in both languages after a reviewed source change, run `python3 scripts/build.py`, then `npm run pdf`. The generator uses Chromium's tagged A4 PDF export and retains internal document outlines. Review the page breaks and Japanese glyphs after changing fonts. The checksum manifest records the public HTML, stylesheet, heading font, export script and binary PDF for each edition.

## Baseline measurements

Each Lighthouse observation is one local simulated navigation. The mobile preset emulates a mid-tier Android device and applies simulated network and CPU throttling. The desktop preset uses Lighthouse's desktop settings. All four category scores use a 0–100 scale. Local measurements vary with machine load, browser version and network availability. These measurements cover lab conditions, with local origin delivery.

| Baseline page | Preset | Performance | Accessibility | Best practices | SEO | Largest contentful paint | Layout shift | Blocking time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English homepage | Mobile | 93 | 100 | 100 | 100 | 1.9 s | 0.134 | 0 ms |
| English homepage | Desktop | 98 | 100 | 100 | 100 | 0.6 s | 0.087 | 0 ms |

Lighthouse 13.8.0 and Chrome 158 on macOS measured the baseline. A separate Chrome run with axe-core 4.13.0 reported zero automated WCAG A/AA violations on the original homepage at all five widths. The HTML validator identified invalid `aria-label` attributes on three generic elements in each homepage. Automated rules cover a subset of WCAG 2.2 AA. Human review is still needed for translation nuance, assistive-technology usability and the meaning of scientific image descriptions.

## Professional layout measurements at commit 22de86a

Measured on 11 December 2026 with Lighthouse 13.8.0 and the same Chrome 158 installation as the baseline. Use the optional `CHROME_PATH` environment variable to select an installed Chrome executable for comparison. Without it, the measurement script uses Playwright's installed Chromium.

| Redesigned page | Preset | Performance | Accessibility | Best practices | SEO | Largest contentful paint | Layout shift | Blocking time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English homepage | Mobile | 100 | 100 | 100 | 100 | 1.1 s | 0 | 0 ms |
| Japanese homepage | Mobile | 100 | 100 | 100 | 100 | 0.9 s | 0 | 0 ms |
| Publications | Mobile | 100 | 100 | 100 | 100 | 0.8 s | 0 | 0 ms |
| Projects | Mobile | 100 | 100 | 100 | 100 | 0.9 s | 0 | 0 ms |
| English homepage | Desktop | 100 | 100 | 100 | 100 | 0.3 s | 0 | 0 ms |

## Functional results

- All 35 HTML pages passed html-validate 11.28.0 using its HTML standard preset.
- Playwright 1.63.0 and Chromium 153.0.8010.12 tested 35 pages across five widths, including the 404 and both CV tracks. All 175 reflow checks passed. The browser reported zero script or console errors.
- Axe-core 4.13.0 scanned each page at 390 and 1440 pixels. All 70 scans found zero violations under the WCAG 2.0, 2.1 and 2.2 A/AA rule tags.
- The publication and project catalogues passed single and combined filter checks in both languages. The search test covered a matching query, no matches, visible empty-state feedback and recovery after clearing the input.
- Keyboard checks covered the skip link, moving focus to main, opening the mobile menu with Space, tabbing into navigation, dismissing with Escape and restored focus. The language switch preserved a section fragment with JavaScript enabled. With JavaScript disabled, both catalogues exposed all entries, controls were hidden, the navigation was available, and language links opened the corresponding page.
- All 35 HTML pages passed the check for links to CV PDFs. The four HTML CV pages passed the browser check for the absence of download controls. Existing direct PDF URLs returned the expected content type. Each academic CV has three pages and each engineering résumé has two. Text extraction found content on every page in both languages.
- The two finished homepage screenshots were visually inspected alongside the baseline captures. Eight active source images have checked-in WebP width variants with original JPEG/PNG fallbacks. To rebuild these derivatives with Pillow installed, run `python3 scripts/build_images.py`.

The landing-page check follows all four section links from each language at mobile width and checks that old Projects bookmarks reach the matching catalogue. It checks the linked original portrait and the five contact and profile destinations on Home, the employer logo on Experience, and three event photographs on Teaching. Chromium decodes the images on each of those pages. The [earlier talk gallery](talk-photos.png) documents the previous homepage.

## External links

On 11 December 2026 the generated site linked to 40 distinct external HTTPS destinations. The checker followed redirects and received 38 HTTP 200 responses. LinkedIn returned 999 and ResearchGate returned 403. The owner-supplied professional profile and the POS author-copy link are retained for manual review. No destination returned 404 or 410. Run `python3 tests/check_site.py --external` for the individual current responses.
