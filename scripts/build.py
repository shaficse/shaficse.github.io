#!/usr/bin/env python3
"""Generate deterministic English and Japanese HTML and crawl metadata."""

import argparse
from xml.etree import ElementTree as ET

from pages import Portfolio
from render import DATA, ROOT, TYPES, read_json, route, validate_locales
from ui import LABELS


def validate_content(data):
    validate_locales(data)
    for key, labels in LABELS.items():
        if len(labels) != 2 or not all(label.strip() for label in labels):
            raise ValueError(f"Missing interface translation: {key}")
    for collection in ("papers", "projects", "experience"):
        ids = [record["id"] for record in data[collection]]
        if len(ids) != len(set(ids)):
            raise ValueError(f"Duplicate ID in {collection}")
    for paper in data["papers"]:
        if paper["type"] not in TYPES:
            raise ValueError(f"Unknown publication type for {paper['id']}")
        if not paper["authors"] or not paper["url"]:
            raise ValueError(f"Missing author or source record for {paper['id']}")


def build(check=False):
    data = {path.stem: read_json(path) for path in sorted(DATA.glob("*.json"))}
    validate_content(data)
    images = read_json(ROOT / "assets/images/index.json")
    outputs = {}
    urls = []
    for lang in ("en", "ja"):
        view = Portfolio(lang, data, images)
        pages = {
            name: getattr(view, name)()
            for name in ("home", "research", "publications", "projects", "experience", "teaching")
        }
        pages.update({key: view.cv(key) for key in ("cv", "resume")})
        pages.update({"paper-" + p["id"]: view.paper(p) for p in data["papers"]})
        pages.update({
            "case-" + p["id"]: view.engineering_case(p)
            for p in data["projects"] if "caseStudy" in p
        })
        for key, html in pages.items():
            outputs[route(key, lang)] = html
            if key not in ("cv", "resume"):
                urls.append(view.canonical(key, lang))
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for url in urls:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = url
    ET.indent(sitemap)
    outputs["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(sitemap, encoding="unicode") + "\n"
    )
    outputs["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {view.base}sitemap.xml\n"
    stale = []
    for name, content in outputs.items():
        path = ROOT / name
        if check:
            if not path.exists() or path.read_text() != content:
                stale.append(name)
        else:
            path.write_text(content)
    orphans = [
        p.name
        for p in ROOT.glob("*.html")
        if p.name not in outputs and "Generated with scripts/build.py" in p.read_text()
    ]
    if stale or orphans:
        raise SystemExit("Stale or obsolete generated files: " + ", ".join(stale + orphans))
    print(f"{'Checked' if check else 'Built'} {len(outputs) - 2} pages and crawl metadata.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
