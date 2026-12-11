# Md Shafi Ud Doula · AI Engineer & Researcher

A static English and Japanese portfolio of vision-language research, academic publications, teaching and enterprise AI engineering. The site serves checked-in HTML, CSS, JavaScript, images and PDFs directly from the repository root.

## Preview

From this checkout, use Python 3.9 or later.

```sh
python3 scripts/build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the local portfolio](http://127.0.0.1:8000/). The Japanese homepage is `jp.html`. Stop the preview with Ctrl+C. The published site loads its core content, navigation, research figures and CV links with JavaScript disabled.

## Content and templates

| Source | Edit here for |
| --- | --- |
| `src/data/profile.json`, `education.json`, `experience.json` | Identity, research vision, contacts, degrees, awards, work and lab history |
| `src/data/papers.json` | Original published titles, ordered authors, status, venue, date, case-study sections, references and citation fields |
| `src/data/projects.json`, `industry.json`, `skills.json` | Public repository catalogue, featured selections, industrial work and professional skills |
| `src/data/talks.json`, `news.json` | Teaching events and announcements referring to dated talks or publication records |
| `src/templates/` | Shared page shell, homepage composition, academic CV and engineering résumé structure |
| `scripts/render.py`, `pages.py`, `ui.py` | Components, page layouts and bilingual interface copy |
| `style.css`, `script.js` | Screen and print presentation, progressive filtering, mobile navigation and language switching |
| `assets/images/index.json`, `scripts/build_images.py` | Image sources, intrinsic dimensions and WebP variants generated from the original photos and figures |

Use paired `en` and `ja` values for descriptive content. Keep stable IDs, author order and original paper titles. Record provenance and any uncertainty in the [evidence notes](docs/publication-evidence.md) and [content review](CONTENT_REVIEW.md). Missing locale values fail the build. `python3 scripts/build_japanese.py` is a compatibility entry point that regenerates both editions.

New publications generate both detail pages, citation metadata and sitemap entries. The catalogue groups by the recorded type. Add a new status label to both locales and the explicit type list when introducing a new type, with approval for any nonpublic editorial status. Set the ordered homepage selection in `profile.json` under `selectedPapers`. Mark individual public projects with `featured` for the homepage. Future research and doctoral updates can be added to profile, roles or news once confirmed. A general news entry accepts a bilingual `title`, ISO `date` and internal `page` key. Keep original photographs and diagrams with their license or attribution information.

The build uses the Python standard library. A small static generator provides shared records and repeatable HTML across both languages. Prebuilt pages also work with the existing root-based GitHub Pages configuration. Browser tooling is development-only. Pillow is optional for rebuilding image derivatives. System fonts keep rendering independent of external font services. The visual system has one light palette and print styles.

## CVs

| Document | English | Japanese |
| --- | --- | --- |
| Academic CV | [HTML](cv.html) | [HTML](cv-ja.html) |
| Engineering résumé | [HTML](resume.html) | [HTML](resume-ja.html) |

Visitors can read both CVs in the browser. The existing direct PDF addresses are retained for earlier bookmarks. After updating data, templates or print styles, build both editions, run `npm run pdf` and inspect the four exports. Commit the resulting PDFs and the checksum manifest together. A stale HTML, CSS, exporter or PDF fails `npm run pdf:check`. The Git ignore exceptions cover the four named public exports.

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

The confirmed publishing repository is [shaficse/shaficse.github.io](https://github.com/shaficse/shaficse.github.io). GitHub Pages publishes **main at the repository root**. The checkout's configured `origin` points to **shafi-collab/shafi**. The two repositories shared baseline commit `656efea` at the time of the audit. The professional layout work branches from the published redesign at `b92a16a`. A merge to the publishing repository's main branch triggers its existing Pages build.

1. Review the [content questions](CONTENT_REVIEW.md), four CVs, screenshots and the [proposed GitHub profile README](docs/github-profile-proposal.md). The profile proposal is a separate review artifact.
2. After owner approval to submit the redesign, use a fresh checkout of the publishing repository, compare its current main with the baseline, transfer the reviewed local commits onto a feature branch and open a pull request targeting that repository. Preserve any independent upstream changes.
3. Review the verification workflow and patch, including generated pages and public PDFs. Obtain production approval before merging. The repository's Pages build then serves the checked-in root. Verify the live homepages, a research record and each PDF.
4. For an approved rollback, revert the redesign merge in the publishing repository using a reviewed change. The original pages and assets remain recoverable at the baseline commit.

The redesign adds a verification workflow. Publishing continues to use the existing Pages configuration. The remote review and API evidence are recorded in [GitHub evidence](docs/github-evidence.md).

## Review files

[Pre-implementation audit](AUDIT.md) · [Change history](CHANGELOG.md) · [Publication evidence](docs/publication-evidence.md) · [Profile proposal](docs/github-profile-proposal.md) · [Quality report](docs/qa/README.md)
