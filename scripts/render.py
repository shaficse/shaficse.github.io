"""Shared HTML components for the portfolio's static editions."""

from datetime import date
from html import escape
import json
from pathlib import Path
from string import Template
from urllib.parse import urljoin

from ui import LABELS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src/data"
TEMPLATES = ROOT / "src/templates"
NAV = ("research", "publications", "experience", "teaching")
TYPES = ("journal", "conference", "preprint", "conference-manuscript", "abstract", "project")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def route(key, lang):
    if key == "home":
        return "index.html" if lang == "en" else "jp.html"
    return key + ("-ja" if lang == "ja" else "") + ".html"


def link(url, label, cls="", attrs=""):
    attributes = [f'href="{escape(url)}"']
    if cls:
        attributes.append(f'class="{cls}"')
    if attrs:
        attributes.append(attrs)
    return "<a " + " ".join(attributes) + ">" + label + "</a>"


# Small interface symbols are decorative. Every control has a visible text label.
PATHS = {
    "pin": '<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0z"/><circle cx="12" cy="10" r="2"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
    "code": '<path d="m8 7-5 5 5 5m8-10 5 5-5 5m-3-13-2 16"/>',
    "mail": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
    "menu": '<path d="M3 6h18M3 12h18M3 18h18"/>',
}


def icon(key):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{PATHS[key]}</svg>'


def template(filename, **values):
    return Template((TEMPLATES / filename).read_text()).substitute(values)


def validate_locales(record, path="data"):
    if isinstance(record, dict):
        if "en" in record or "ja" in record:
            if set(record) != {"en", "ja"} or not all(
                isinstance(s, str) and s.strip() for s in record.values()
            ):
                raise ValueError(f"Missing or invalid translation at {path}")
        else:
            for key, value in record.items():
                validate_locales(value, f"{path}.{key}")
    elif isinstance(record, list):
        for index, value in enumerate(record):
            validate_locales(value, f"{path}[{index}]")


class Edition:
    def __init__(self, lang, data, images):
        self.lang = lang
        self.data = data
        self.profile = data["profile"]
        roles = {r["id"]: r for r in data["experience"]}
        self.current_role = roles[self.profile["currentRole"]]
        self.images = images
        self.papers = {p["id"]: p for p in data["papers"]}
        self.base = self.profile["baseUrl"]

    def l(self, key):
        return escape(LABELS[key][int(self.lang == "ja")])

    def v(self, value):
        return escape(value[self.lang])

    def url(self, key):
        return route(key, self.lang)

    def go(self, key, label=None, cls="text-link"):
        return link(self.url(key), self.l(label or key), cls)

    def day(self, value):
        if len(value) == 7:
            y, m = value.split("-")
            return f"{y}年{int(m)}月" if self.lang == "ja" else date(int(y), int(m), 1).strftime("%B %Y")
        d = date.fromisoformat(value)
        if self.lang == "ja":
            return f"{d.year}年{d.month}月{d.day}日"
        return f"{d:%b} {d.day}, {d.year}"

    def img(self, key, alt, sizes="(max-width: 700px) 90vw, 360px", priority=False):
        record = self.images[key]
        sources = ", ".join(f"{s['src']} {s['width']}w" for s in record["sources"])
        loading = 'fetchpriority="high"' if priority else 'loading="lazy"'
        return (
            f'<picture><source type="image/webp" srcset="{sources}" sizes="{sizes}">'
            f'<img src="{record["fallback"]}" alt="{alt}" width="{record["width"]}" '
            f'height="{record["height"]}" decoding="async" {loading}></picture>'
        )

    def logo(self, path, alt=""):
        return (f'<img class="record-logo" src="{escape(path)}" alt="{escape(alt)}" '
                'width="60" height="40" loading="lazy" decoding="async">')

    def entry_header(self, logo, heading, detail=""):
        return f'<div class="entry-header"><div class="entry-mark">{logo}</div><div>{heading}{detail}</div></div>'

    def artwork(self, paper, **options):
        key = next(k for k, v in self.images.items() if v["fallback"] == paper["image"])
        return self.img(key, self.v(paper["alt"]), **options)

    def section(self, anchor, title, body, cls="", more=""):
        return (
            f'<section class="section {cls}" id="{anchor}"><div class="wrap">'
            f'<div class="section-head"><h2>{title}</h2>{more}</div>{body}</div></section>'
        )

    def top(self, title, desc, parent=None, more=""):
        crumbs = self.go("home", cls="")
        if parent:
            crumbs += '<span aria-hidden="true">/</span>' + self.go(parent, cls="")
        return f'<div class="page-top"><div class="wrap"><div class="crumb">{crumbs}</div><h1>{title}</h1><p class="lede">{desc}</p>{more}</div></div>'

    def canonical(self, key, lang):
        return urljoin(self.base, "" if key == "home" and lang == "en" else route(key, lang))

    def page(self, key, title, desc, content, structured=None, extra="", share=None):
        profile = self.profile
        name = escape(profile["name"])
        family = "publications" if key.startswith("paper-") else key
        if key.startswith("case-"):
            family = "experience"
        nav = "".join(
            link(self.url(k), self.l(k), attrs='aria-current="page"' if k == family else "") for k in NAV
        )
        other = "ja" if self.lang == "en" else "en"
        langlink = link(
            route(key, other),
            icon("globe") + ("日本語" if other == "ja" else "English"),
            "lang-link",
            f'hreflang="{other}" lang="{other}"',
        )
        footer = ""
        if key != "home":
            email = link("mailto:" + profile["email"], profile["email"])
            footer = template("footer.html", name=name, footerlink=email).rstrip()
        if key in ("cv", "resume"):
            extra += '<meta name="robots" content="noindex">'
        if structured:
            json_text = json.dumps(structured, ensure_ascii=False).replace("<", r"\u003c")
            extra += f'<script type="application/ld+json">{json_text}</script>'
        return template(
            "page.html",
            lang=self.lang,
            title=title,
            description=desc,
            canonical=self.canonical(key, self.lang),
            english=self.canonical(key, "en"),
            japanese=self.canonical(key, "ja"),
            home=self.url("home"),
            home_label=self.l("home"),
            ogtype="profile" if key == "home" else "article" if key.startswith(("paper-", "case-")) else "website",
            locale="en_US" if self.lang == "en" else "ja_JP",
            share_image=self.base + (share or self.images["portrait"]["fallback"]),
            image_alt=escape(profile["name"]) if not share else title,
            metadata=extra,
            pageclass=family,
            name=name,
            skip=self.l("skip"),
            menu=icon("menu") + self.l("menu"),
            navlabel=self.l("nav"),
            nav=nav,
            langlink=langlink,
            content=content,
            footer=footer,
        )

    def filters(self, fields, search=False):
        controls = ""
        if search:
            controls += f'<label>{self.l("search")}<input type="search" name="q" autocomplete="off"></label>'
        for key, options in fields.items():
            opts = f'<option value="">{self.l("all")}</option>'
            opts += "".join(
                f'<option value="{escape(str(value))}">{label}</option>' for value, label in options
            )
            controls += f'<label>{self.l(key)}<select name="{key}">{opts}</select></label>'
        return (
            f'<form data-filters hidden>{controls}<button type="reset">{self.l("reset")}</button>'
            f'<output aria-live="polite" data-label="{self.l("resultslabel")}"></output></form>'
            f"<p data-empty hidden>{self.l('zero')}</p>"
        )

    def is_profile_author(self, name):
        return name in (self.profile["name"], "Md. Shafi-Ud-Doula")

    def authors(self, paper):
        return ", ".join(
            f"<strong>{escape(n)}</strong>"
            if self.is_profile_author(n)
            else escape(n)
            for n in paper["authors"]
        )

    def paper_row(self, p, thumb=False, compact=False):
        target = self.url("paper-" + p["id"])
        title = link(target, '<span lang="en">' + escape(p["title"]) + "</span>")
        meta = f'{self.l(p["type"])} <span aria-hidden="true">/</span> {p["year"]}'
        byline = f'<p class="authors">{self.authors(p)}</p>'
        takeaway = ""
        if compact:
            meta = str(p["year"])
            byline = ""
            for position, author in enumerate(p["authors"], start=1):
                if self.is_profile_author(author):
                    label = self.l("firstauthor") if position == 1 else self.l("authorposition").format(position=position, count=len(p["authors"]))
                    cls = "first-author" if position == 1 else "author-position"
                    meta += f' · <span class="{cls}">{label}</span>'
                    break
            if "takeaway" in p:
                takeaway = f'<p class="paper-takeaway">{self.v(p["takeaway"])}</p>'
        fig = (
            f'<div class="paper-thumb">{self.artwork(p, sizes="180px")}</div>'
            if thumb and "image" in p
            else ""
        )
        domain = self.v(p["domain"])
        return (
            f'<article class="paper-row" data-entry data-type="{p["type"]}" data-year="{p["year"]}" data-domain="{domain}">{fig}'
            f'<div><p class="meta">{meta}</p><h3>{title}</h3>{byline}'
            f'<p class="venue" lang="en">{escape(p["venue"])}</p>{takeaway}</div></article>'
        )

    def project_preview(self, preview):
        if "clause" in preview:
            before, phrase, after = preview["clause"].partition(preview["highlight"])
            clause = f'{escape(before)}<mark>{escape(phrase)}</mark>{escape(after)}'
            output = (
                f'<dl class="clause-review"><dt>{self.l("clause")}</dt><dd lang="en">{clause}</dd>'
                f'<dt>{self.l("flagged")}</dt><dd>{self.v(preview["finding"])}</dd></dl>'
            )
        else:
            unit = preview.get("unit", "")
            rows = []
            for row in preview["rows"]:
                value = row["value"]
                bar = f'<span class="score-track" aria-hidden="true"><i style="width:{value}%"></i></span>' if unit == "%" else ""
                rows.append(
                    f'<tr><th scope="row">{self.v(row["label"])}</th>'
                    f'<td>{bar}{value}{unit}</td></tr>'
                )
            output = (
                f'<p class="sample-size">{self.v(preview["sample"])}</p>'
                f'<table><thead><tr><th scope="col">{self.v(preview["column"])}</th>'
                f'<th scope="col">{self.v(preview["metric"])}</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table>'
            )
        return (
            f'<figure class="project-preview"><figcaption>{self.v(preview["caption"])}</figcaption>'
            f'{output}</figure>'
        )

    def project(self, p):
        domain, kind = self.v(p["domain"]), self.v(p["kind"])
        name = self.v(p["title"])
        mark = self.logo(p["logo"]) if p.get("logo") else ""
        tech = " · ".join(escape(s) for s in p["technologies"])
        attrs = f'data-entry data-domain="{domain}" data-type="{kind}"'
        if "preview" in p:
            preview = p["preview"]
            header = self.entry_header(mark, f'<h3>{link(p["url"], name)}</h3>')
            source = link(preview["source"], self.l("savedoutput" if "clause" in preview else "experiment"))
            case_link = self.go("case-" + p["id"], "case_detail") if "caseStudy" in p else ""
            return (
                f'<article class="project-card" {attrs}>{header}<p class="tech">{tech}</p>{self.project_preview(preview)}'
                f'<div class="preview-links"><details><summary>{self.l("projectdetails")}</summary>'
                f'<p>{self.v(p["summary"])}</p>{link(p["url"], self.l("repo"))} {case_link}</details>{source}</div></article>'
            )
        return (
            f'<details class="project-item" {attrs}><summary class="disclosure-row">'
            f'<span class="project-name">{mark}{name}</span><span class="row-meta">{domain}</span></summary>'
            f'<div class="item-detail"><p>{self.v(p["summary"])}</p><p class="tech">{tech}</p>'
            f'{link(p["url"], self.l("repo"))}</div></details>'
        )

    def role(self, r):
        when = self.v(r["dates"]) if "dates" in r else ""
        source = " " + link(r["url"], self.l("lablink")) if "url" in r else ""
        mark = self.logo(r["logo"]) if r.get("logo") else ""
        title = f'<h3>{self.v(r["title"])}</h3>'
        organization = f'<p class="org" lang="en">{escape(r["org"])}</p>'
        date = f'<p class="meta">{when}</p>' if when else ""
        return (
            f'<article class="item role-entry"><div class="role-line">'
            f'{self.entry_header(mark, title, organization)}{date}</div>'
            f'<p>{self.v(r["summary"])}{source}</p></article>'
        )

    def interests(self):
        cards = []
        for interest in self.profile["interests"]:
            cards.append(
                f'<article><h3>{self.v(interest["title"])}</h3><p>{self.v(interest["summary"])}</p></article>'
            )
        return '<div class="interests">' + "".join(cards) + "</div>"

    def degrees(self, compact=False):
        rows = []
        for degree in self.data["education"]:
            mark = self.logo(degree["logo"]) if degree.get("logo") else ""
            thesis = f'{self.l("thesis")} · <em lang="en">{escape(degree["thesis"])}</em>'
            if compact:
                award = f' · {self.v(degree["award"])}' if "award" in degree else ""
                rows.append(
                    f'<details class="degree-compact"><summary class="disclosure-row">{mark}'
                    f'<span><strong>{self.v(degree["degree"])}</strong> · {self.v(degree["institution"])}{award}</span></summary>'
                    f'<p class="item-detail">{thesis}</p></details>'
                )
                continue
            title = f'<h3>{self.v(degree["degree"])}</h3>'
            institution = f'<p class="org">{self.v(degree["institution"])}</p>'
            rows.append(
                f'<article class="item degree-entry">{self.entry_header(mark, title, institution)}'
                f'<p>{thesis}</p></article>'
            )
        return "".join(rows)

    def awards(self):
        items = [
            f"<li>{self.v(r['award'])} · {escape(r['org'])}</li>"
            for r in self.data["experience"]
            if "award" in r
        ]
        items.extend(
            f"<li>{self.v(d['award'])} · {self.v(d['institution'])}</li>"
            for d in self.data["education"]
            if "award" in d
        )
        return '<ul class="plain-list">' + "".join(items) + "</ul>"

    def service(self):
        record = self.profile["service"]
        return (
            f'<article class="item"><h3>{self.v(record["title"])}</h3>'
            f"<p>{self.v(record['summary'])}</p><p>{link(record['url'], self.l('datasetlink'))}</p></article>"
        )

    def skills(self):
        return "".join(
            f'<div class="skillrow"><h3>{self.v(s["title"])}</h3><p>{self.v(s["items"])}</p></div>'
            for s in self.data["skills"]
        )

    def talk(self, t, photo=False):
        pic = self.img(t["image"], self.v(t["photoAlt"])) if photo and t.get("image") else ""
        return (
            f'<article class="talk-row"><div><time class="meta" datetime="{t["date"]}">{self.day(t["date"])}</time>'
            f"<p>{self.v(t['kind'])}</p></div><div><h3>{self.v(t['title'])}</h3><p>{self.v(t['audience'])}</p></div>{pic}</article>"
        )
