#!/usr/bin/env python3
"""Check generated navigation, academic metadata, downloads and language pairing."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = json.loads((ROOT / "src/data/profile.json").read_text())["baseUrl"]


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.links = []
        self.meta = {}
        self.schemata = []
        self.in_schema = False
        self.lang = None
        self.anchors = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids, f"Duplicate id: {a['id']}"
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a["lang"]
        if tag == "a":
            self.anchors.append(a["href"])
        if tag == "img":
            assert all(key in a for key in ("alt", "width", "height"))
        if tag == "link":
            self.links.append(a)
        if tag == "meta":
            self.meta.setdefault(a.get("name") or a.get("property"), []).append(a.get("content"))
        for key in ("href", "src"):
            if key in a:
                self.urls.append(a[key])
        if "srcset" in a:
            self.urls.extend(item.strip().split()[0] for item in a["srcset"].split(","))
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_schema = True

    def handle_data(self, data):
        if self.in_schema:
            self.schemata.append(json.loads(data))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_schema = False


def local_checks():
    docs = {p.name: Document(p) for p in ROOT.glob("*.html")}
    papers = json.loads((ROOT / "src/data/papers.json").read_text())
    public_exports = {stem + ".pdf" for stem in ("cv", "cv-ja", "resume", "resume-ja")}
    legacy_pages = {Path(pdf).with_suffix(".html").name for pdf in public_exports}
    urls = set()
    for name, doc in docs.items():
        for anchor in doc.anchors:
            path = urlsplit(urljoin(BASE + name, anchor))
            if path.netloc == urlsplit(BASE).netloc:
                target = unquote(path.path).lstrip("/")
                assert target not in public_exports, f"{name} offers a CV download"
                if target in legacy_pages:
                    assert name in legacy_pages and name.replace("-ja", "") == target.replace("-ja", ""), f"{name} offers a CV link"
        for url in doc.urls:
            resolved = urlsplit(urljoin(BASE + name, url))
            if resolved.scheme == "mailto" or resolved.netloc != urlsplit(BASE).netloc:
                continue
            path = unquote(resolved.path).lstrip("/") or "index.html"
            assert (ROOT / path).is_file(), f"{name} -> {url}"
            if resolved.fragment and path in docs:
                assert unquote(resolved.fragment) in docs[path].ids, f"{name} -> {url} missing fragment"
        if name == "404.html":
            continue
        assert doc.lang in ("en", "ja")
        assert len(doc.meta["description"]) == 1
        (canonical,) = [l["href"] for l in doc.links if l["rel"] == "canonical"]
        assert canonical == BASE + ("" if name == "index.html" else name)
        if name in legacy_pages:
            assert doc.meta["robots"] == ["noindex"]
        else:
            urls.add(canonical)
        alternates = {l["hreflang"]: l["href"] for l in doc.links if l["rel"] == "alternate"}
        assert set(alternates) == {"en", "ja", "x-default"}
        assert alternates["x-default"] == alternates["en"] and alternates[doc.lang] == canonical
        other_name = urlsplit(alternates["en" if doc.lang == "ja" else "ja"]).path.lstrip("/") or "index.html"
        assert doc.ids == docs[other_name].ids, f"{name}: translated section anchors differ"
        assert doc.meta["og:url"] == [canonical]
    for p in papers:
        for suffix in ("", "-ja"):
            doc = docs["paper-" + p["id"] + suffix + ".html"]
            assert doc.meta["citation_author"] == p["authors"]
            assert doc.meta["citation_title"] == [p["title"]]
            (schema,) = doc.schemata
            assert schema["@type"] == "ScholarlyArticle" and schema["headline"] == p["title"]
    locations = {e.text for e in ET.parse(ROOT / "sitemap.xml").findall(".//{*}loc")}
    assert locations == urls, "Sitemap drift"
    for filename in public_exports:
        assert (ROOT / filename).read_bytes().startswith(b"%PDF-")
    for name in ("index.html", "jp.html"):
        assert docs[name].schemata[0]["mainEntity"]["@type"] == "Person"
    print(
        f"Validated {len(docs)} HTML files, internal links and fragments, assets, language pairs, sitemap, scholarly metadata and four PDFs."
    )
    return sorted(
        {u for d in docs.values() for u in d.anchors if u.startswith("https://") and not u.startswith(BASE)}
    )


def external_status(url):
    args = [
        "curl",
        "--silent",
        "--show-error",
        "--location",
        "--max-time",
        "25",
        "--retry",
        "1",
        "--proto",
        "=https",
        "--output",
        "/dev/null",
        "--write-out",
        "%{http_code}",
        "--user-agent",
        "PortfolioLinkCheck/1.0",
        url,
    ]
    run = subprocess.run(args, capture_output=True, text=True)
    code = run.stdout[-3:] or "000"
    if code in ("404", "410"):
        result = "broken"
    elif code.startswith("2"):
        result = "ok"
    else:
        result = "manual review"
    return (result, code, url)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--external", action="store_true", help="Probe external HTTPS links with curl")
    args = parser.parse_args()
    external = local_checks()
    if args.external:
        with ThreadPoolExecutor(max_workers=6) as pool:
            rows = list(pool.map(external_status, external))
        for row in rows:
            print(*row, sep="\t")
        if any(row[0] == "broken" for row in rows):
            raise SystemExit("External destinations returned 404 or 410.")
