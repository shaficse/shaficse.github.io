# Md Shafi Ud Doula · AI Researcher | Digital Forensics & AI Educator

A static English and Japanese portfolio of vision-language research, academic publications, teaching and enterprise AI engineering. The site serves checked-in HTML, CSS, JavaScript, images and PDFs directly from the repository root.

## Preview

From this checkout, use Python 3.9 or later.

```sh
python3 scripts/build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local portfolio](http://127.0.0.1:8000/). The Japanese homepage is `jp.html`. Both landing pages show the linked portrait, third-person biography and contact links. The header links to Research, Publications, Experience and Teaching. The English and Japanese project catalogues remain available at their existing URLs. Stop the preview with Ctrl+C. The published site loads its core content, navigation, research figures and contact links with JavaScript disabled.

## Content and templates

| Source | Edit here for |
| --- | --- |
| `src/data/profile.json`, `education.json`, `experience.json` | Identity, research vision, contacts, degrees, awards, work and lab history |
| `src/data/papers.json` | Original published titles, ordered authors, status, venue, date, case-study sections, references and citation fields |
| `src/data/projects.json`, `industry.json`, `skills.json` | Public repository catalogue, featured selections, industrial work and professional skills |
| `src/data/talks.json`, `news.json` | Teaching events and announcements referring to dated talks or publication records |
| `src/data/workshops.json` | Proposed workshops for law enforcement, judicial and legal professionals |
| `src/templates/` | Shared page shell, homepage composition, academic CV and engineering résumé structure |
| `scripts/render.py`, `pages.py`, `ui.py` | Components, page layouts and bilingual interface copy |
| `style.css`, `script.js` | Screen and print presentation, progressive filtering, mobile navigation and language switching |
| `assets/images/index.json`, `scripts/build_images.py` | Image sources, intrinsic dimensions and WebP variants generated from the original photos and figures |

Projects with a `preview` in `projects.json` appear in the selected group. The preview links to the saved notebook output or results table used for its example. A project with a bilingual `caseStudy` and a `preview` also generates an engineering case study linked from Experience. Its result figure uses the same data as the catalogue. Other projects appear as compact rows. Both groups share the catalogue filters. Employers with an `employerGroup` in `experience.json` share a timeline heading, and each expanded role gives its recorded organization name.

Use paired `en` and `ja` values for descriptive content. Keep stable IDs, author order and original paper titles. Record provenance and any uncertainty in the [evidence notes](docs/publication-evidence.md) and [content review](CONTENT_REVIEW.md). Missing locale values fail the build. `python3 scripts/build_japanese.py` is a compatibility entry point that regenerates both editions.

New publications generate both detail pages, citation metadata and sitemap entries. The catalogue groups by the recorded type. Add a new status label to both locales and the explicit type list when introducing a new type, with approval for any nonpublic editorial status. All papers and projects appear in their respective catalogues. Research news appears on the Research page, and event photographs appear on the Teaching page. Future research and doctoral updates can be added to profile, roles or news once confirmed. A general news entry accepts a bilingual `title`, ISO `date` and internal `page` key. Keep original photographs and diagrams with their license or attribution information.

The build uses the Python standard library. A small static generator provides shared records and repeatable HTML across both languages. Prebuilt pages also work with the existing root-based GitHub Pages configuration. Browser tooling is development-only. Pillow is optional for rebuilding image derivatives. Headings use a self-hosted STIX Two Text Latin subset from Fontsource Variable 5.3.1 with system Japanese serif fallbacks. The distribution license is in [assets/fonts/STIX-OFL.txt](assets/fonts/STIX-OFL.txt). The visual system has one light palette and print styles.

## Legacy CV addresses

The portfolio navigation and sitemap omit CV and résumé options. Existing HTML and PDF addresses continue to serve earlier bookmarks. The HTML editions carry a noindex directive.

After updating data, templates or print styles, build both editions, run `npm run pdf` and inspect the four exports. Commit the resulting PDFs and the checksum manifest together. A stale HTML, CSS, heading font, exporter or PDF fails `npm run pdf:check`. The Git ignore exceptions cover the four named public exports.

## Verification

Install Node.js 24.8+ and run the following from the repository root.

```sh
npm ci
npx playwright install chromium
python3 scripts/build.py --check
python3 -m unittest discover -s tests
python3 tests/check_site.py --external
npm run test:html
npm run pdf:check
npm run test:browser
npm run lighthouse
```

The Python checks validate local paths and fragments, translation pairs, metadata, image variants, PDF links and sitemap coverage. External checking uses curl and reports blocked or inconclusive responses separately from confirmed missing URLs. The browser suite exercises five widths, keyboard interaction, filters, language switching, downloads and no-script behavior. The pull-request workflow repeats the checks on Ubuntu with read-only repository access. Local scores, limitations and before/after screenshots are in the [QA report](docs/qa/README.md).

## Publishing and rollback

This repository forwards visits to the matching pages on [shafidoula.github.io](https://shafidoula.github.io/). The original HTML also serves as a fallback for browsers with JavaScript disabled.

GitHub Pages publishes [shafidoula.github.io](https://shafidoula.github.io/) from the root of `main` in [shafidoula/shafidoula.github.io](https://github.com/shafidoula/shafidoula.github.io). This checkout uses the `portfolio` remote for publishing. Its `origin` points to `shafi-collab/shafi`.

For owner-requested changes to this portfolio, the default delivery workflow includes pushing and merging. Follow any task-specific request to keep work local or stop at a pull request.

1. Build and test the change on a feature branch based on the publishing repository's current main.
2. Push the feature branch to the publishing repository and open or reuse its pull request into main. Review the patch and wait for verification checks to pass.
3. Merge the tested revision, wait for GitHub Pages to deploy the merge commit, and verify the affected live pages and assets.
4. For an approved rollback, revert the redesign merge in the publishing repository using a reviewed change. The original pages and assets remain recoverable at the baseline commit.

The redesign adds a verification workflow. Publishing continues to use the existing Pages configuration. The remote review and API evidence are recorded in [GitHub evidence](docs/github-evidence.md).

## Review files

[Pre-implementation audit](AUDIT.md) · [Change history](CHANGELOG.md) · [Publication evidence](docs/publication-evidence.md) · [Profile proposal](docs/github-profile-proposal.md) · [Quality report](docs/qa/README.md)
