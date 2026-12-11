"""Content layouts used by the static site builder."""

from html import escape
from render import Edition, TYPES, icon, link, template


class Portfolio(Edition):
    def home(self):
        p = self.profile
        social = "".join(link(url, name) for name, url in p["links"].items())
        hero = template(
            "hero.html",
            identity=self.v(p["identity"]),
            intro=self.v(p["intro"]),
            name=escape(p["name"]),
            email=link("mailto:" + p["email"], icon("mail") + self.l("email")),
            profiles=social,
            photo=self.img("portrait", escape(p["name"]), sizes="(max-width: 600px) 96px, 218px", priority=True),
            location=icon("pin") + self.v(p["location"]),
            role=self.v(self.current_role["title"]),
            employer=escape(self.current_role["org"]),
        )
        body = hero + (
            '<div class="research-summary"><div class="wrap research-columns">'
            f'<section id="vision"><h2>{self.l("vision")}</h2>'
            f'<p>{self.v(p["vision"])}</p>{self.go("research", "explore")}</section>'
            f'<section id="interests"><h2>{self.l("research_area")}</h2>{self.interests()}</section>'
            '</div></div>'
        )
        papers = "".join(self.paper_row(self.papers[key], thumb=True) for key in p["selectedPapers"])
        body += self.section(
            "publications", self.l("papers"), papers, "tinted", self.go("publications", "allpapers")
        )
        featured = "".join(self.project(proj) for proj in self.data["projects"] if proj["featured"])
        body += self.section(
            "projects",
            self.l("selected"),
            f'<div class="project-grid">{featured}</div>',
            more=self.go("projects", "allprojects"),
        )
        career = self.role(self.current_role)
        shortcuts = "".join(
            link(self.url("experience") + "#" + key, self.l(label), "text-link", f'id="{key}"')
            for key, label in [("education", "edu"), ("skills", "expertise")]
        )
        body += self.section(
            "experience",
            self.l("work"),
            career + f'<div class="contact-links">{shortcuts}</div>',
            "tinted",
            self.go("experience", "fullcareer"),
        )
        news = []
        for item in self.data["news"]:
            if "paper" in item:
                paper = self.papers[item["paper"]]
                url, when = self.url("paper-" + paper["id"]), paper["date"]
            elif "talk" in item:
                when = item["talk"]
                url = self.url("teaching") + "#talk-" + when
            else:
                when = item["date"]
                url = self.url(item["page"])
            news.append(
                f'<li><time class="meta" datetime="{when}">{self.day(when)}</time>{link(url, self.v(item["title"]))}</li>'
            )
        body += self.section("news", self.l("news"), '<ul class="news-list">' + "".join(news) + "</ul>")
        photos = []
        for talk in self.data["talks"]:
            if not talk.get("image"):
                continue
            photo = self.img(talk["image"], self.v(talk["photoAlt"]))
            detail = link(self.url("teaching") + "#talk-" + talk["date"], self.v(talk["title"]))
            photos.append(
                f'<article>{photo}<time class="meta" datetime="{talk["date"]}">{self.day(talk["date"])}</time>'
                f'<h3>{detail}</h3><p>{self.v(talk["audience"])}</p></article>'
            )
        body += self.section(
            "talks",
            self.l("talks"),
            '<div class="talk-photos">' + "".join(photos) + "</div>",
            "tinted",
            self.go("teaching", "alltalks"),
        )
        contact = link("mailto:" + p["email"], icon("mail") + p["email"], "btn")
        related = link(
            self.url("research") + "#collaborations", self.l("collab"), "text-link", 'id="collaborations"'
        )
        body += self.section(
            "contact",
            self.l("contact"),
            f'<p>{self.v(p["contact"])}</p><div class="contact-links">{contact}{related}</div>',
            "contact-area",
        )
        entity = {
            "@context": "https://schema.org",
            "@type": "ProfilePage",
            "url": self.canonical("home", self.lang),
            "inLanguage": self.lang,
            "mainEntity": {
                "@type": "Person",
                "@id": self.base + "#person",
                "name": p["name"],
                "url": self.base,
                "jobTitle": self.current_role["title"][self.lang],
                "image": self.base + self.images["portrait"]["fallback"],
                "sameAs": list(p["links"].values()),
                "knowsAbout": [i["title"][self.lang] for i in p["interests"]],
            },
        }
        return self.page(
            "home", escape(p["name"]) + " | " + self.l("home_title"), self.v(p["intro"]), body, entity
        )

    def research(self):
        p = self.profile
        body = self.top(self.l("research"), self.l("researchdesc"))
        body += self.section("interests", self.l("research_area"), self.interests())
        rows = "".join(
            self.paper_row(paper, thumb=True) for paper in self.papers.values() if "image" in paper
        )
        body += self.section("studies", self.l("case"), rows, "tinted", self.go("publications", "allpapers"))
        plant = link("https://github.com/shaficse/MMFN", self.l("repo_note"))
        body += self.section("plant-research", self.l("plant"), f"<p>{self.l('plantdesc')}</p><p>{plant}</p>")
        collaborations = []
        for key, title in (("mmf-gait", "MMF-Gait"), ("mam-app", "Mam-App")):
            institutions = "".join(
                f'<li>{self.logo(org["logo"])}<span>{self.v(org["name"])}</span></li>'
                for org in self.papers[key]["collaborators"]
            )
            paper = link(self.url("paper-" + key), title)
            collaborations.append(f'<article><h3>{paper}</h3><ul>{institutions}</ul></article>')
        body += self.section(
            "collaborations", self.l("collab"),
            f'<p>{self.l("coauth")}</p><div class="collaboration-marks">{"".join(collaborations)}</div>',
            "tinted",
        )
        body += self.section("future", self.l("future"), f"<p>{self.v(p['future'])}</p>")
        return self.standard("research", "researchdesc", body)

    def publications(self):
        allpapers = list(self.papers.values())
        years = sorted({p["year"] for p in allpapers}, reverse=True)
        domains = sorted({p["domain"][self.lang] for p in allpapers})
        types = [kind for kind in TYPES if any(p["type"] == kind for p in allpapers)]
        controls = self.filters(
            {
                "type": [(k, self.l(k)) for k in types],
                "year": [(y, str(y)) for y in years],
                "domain": [(d, escape(d)) for d in domains],
            }
        )
        groups = []
        for kind in types:
            rows = "".join(self.paper_row(p, thumb=True) for p in allpapers if p["type"] == kind)
            groups.append(f'<section data-group id="{kind}"><h2>{self.l(kind)}</h2>{rows}</section>')
        body = (
            self.top(self.l("publications"), self.l("pubdesc"))
            + '<div class="wrap catalogue">'
            + controls
            + "".join(groups)
            + "</div>"
        )
        return self.standard("publications", "pubdesc", body)

    def projects(self):
        entries = self.data["projects"]
        options = {}
        for field, data_key in [("domain", "domain"), ("type", "kind")]:
            values = sorted({p[data_key][self.lang] for p in entries})
            options[field] = [(v, escape(v)) for v in values]
        controls = self.filters(options, search=True)
        cards = "".join(self.project(p, "h2") for p in entries)
        body = self.top(self.l("projects"), self.l("projectdesc"))
        body += f'<div class="wrap catalogue">{controls}<div class="project-grid">{cards}</div></div>'
        return self.standard("projects", "projectdesc", body)

    def roles(self, group):
        return "".join(self.role(r) for r in self.data["experience"] if r["group"] == group)

    def industries(self):
        articles = []
        for record in self.data["industry"]:
            mark = self.logo(record["logo"]) if record.get("logo") else ""
            title = f'<h3>{self.v(record["title"])}</h3>'
            articles.append(
                f'<article class="item">{self.entry_header(mark, title)}'
                f'<p>{self.v(record["summary"])}</p><p class="tech">{escape(record["tech"])}</p></article>'
            )
        return '<div class="industry-grid">' + "".join(articles) + '</div>'

    def experience(self):
        body = self.top(self.l("experience"), self.l("experiencedesc"))
        body += self.section("employment", self.l("work"), self.roles("industry"))
        body += self.section("industry", self.l("industry"), self.industries(), "tinted")
        body += self.section("education", self.l("edu"), self.degrees())
        body += self.section("research-roles", self.l("lab"), self.roles("academic"), "tinted")
        body += self.section("service", self.l("service"), self.service())
        body += self.section("awards", self.l("awards"), self.awards())
        body += self.section("skills", self.l("expertise"), self.skills(), "tinted")
        return self.standard("experience", "experiencedesc", body)

    def teaching(self):
        body = self.top(self.l("talks"), self.l("teachingdesc"))
        body += self.section("course", self.l("course"), self.roles("teaching"))
        talks = "".join(
            f'<div id="talk-{t["date"]}">{self.talk(t, photo=True)}</div>' for t in self.data["talks"]
        )
        body += self.section("talks", self.l("lecture"), talks, "tinted")
        return self.standard("teaching", "teachingdesc", body)

    def cv(self, key):
        academic = key == "cv"
        desc = "cvsdesc" if academic else "resumedesc"
        p = self.profile
        body = self.top(self.l(key), self.l(desc)) + '<div class="wrap cv-body">'
        socials = " · ".join(
            link(p["links"][s], s) for s in ("ORCID", "Google Scholar", "GitHub", "LinkedIn")
        )
        contact = link("mailto:" + p["email"], p["email"])
        identity = self.v(self.current_role["title"]) + " · " + self.v(p["location"])
        body += (
            f'<div class="cv-identity"><strong>{escape(p["name"])}</strong><div>{identity}</div>'
            f"<div>{contact} · {link(p['baseUrl'], 'shaficse.github.io')}</div><div>{socials}</div></div>"
        )
        sections = {
            "education": self.section("education", self.l("edu"), self.degrees()),
            "employment": self.section("employment", self.l("work"), self.roles("industry")),
            "awards": self.section("awards", self.l("awards"), self.awards()),
        }
        if academic:
            sections.update(
                research=self.section("research", self.l("lab"), self.roles("academic")),
                publications=self.section(
                    "publications",
                    self.l("publications"),
                    "".join(self.paper_row(p) for p in self.papers.values()),
                ),
                service=self.section("service", self.l("service"), self.service()),
                teaching=self.section("teaching", self.l("course"), self.roles("teaching")),
                talks=self.section(
                    "talks", self.l("lecture"), "".join(self.talk(t) for t in self.data["talks"])
                ),
            )
        else:
            sections.update(
                industry=self.section("industry", self.l("industry"), self.industries()),
                skills=self.section("skills", self.l("expertise"), self.skills()),
            )
        filename = "academic-cv.html" if academic else "engineering-resume.html"
        body += template(filename, **sections).rstrip() + "</div>"
        return self.standard(key, desc, body)

    def paper(self, paper):
        key = "paper-" + paper["id"]
        name = escape(paper["title"])
        summary = self.v(paper["summary"])
        body = self.top(
            f'<span lang="en">{name}</span>',
            self.l(paper["type"]) + " · " + self.day(paper["date"]),
            "publications",
        )
        links = [link(paper["url"], self.l("paper"), "btn")]
        if "doi" in paper:
            links.append(link("https://doi.org/" + paper["doi"], "DOI " + escape(paper["doi"]), "text-link"))
        if "repository" in paper:
            links.append(link(paper["repository"], self.l("repo_note"), "text-link"))
        if "code" in paper:
            links.append(link(paper["code"], self.l("code"), "text-link"))
        publisher = self.logo(paper["publisherLogo"], paper["citation"].get("publisher", "")) if paper.get("publisherLogo") else ""
        body += (
            f'<div class="wrap reading"><p class="byline" lang="en">{self.authors(paper)}</p>'
            f'<p class="org with-logo" lang="en">{publisher}{escape(paper["venue"])}</p><p class="lede">{summary}</p>'
            f'<div class="contact-links">{"".join(links)}</div>'
        )
        if "image" in paper:
            img = self.artwork(paper, sizes="(max-width: 900px) 90vw, 790px")
            body += f'<figure class="study-figure">{img}<figcaption>{self.v(paper["alt"])} {link(paper["image"], self.l("illustration"))}</figcaption></figure>'
        for section, value in paper["sections"].items():
            body += f'<section id="{section}"><h2>{self.l(section)}</h2><p>{self.v(value)}</p></section>'
        if "code_availability" in paper:
            body += f'<section id="code"><h2>{self.l("availability")}</h2><p>{self.v(paper["code_availability"])}</p></section>'
        if paper.get("related"):
            related = "".join(
                "<li>" + link(self.url("paper-" + pid), escape(self.papers[pid]["title"])) + "</li>"
                for pid in paper["related"]
            )
            body += (
                f'<section id="related"><h2>{self.l("related")}</h2><ul lang="en">{related}</ul></section>'
            )
        body += (
            f'<section id="citation"><h2>{self.l("cite")}</h2><details><summary>BibTeX</summary>'
            f"<pre><code>{escape(bibtex(paper))}</code></pre></details></section>{self.go('publications', 'otherpapers')}</div>"
        )
        scholarly = {
            "@context": "https://schema.org",
            "@type": "ScholarlyArticle",
            "headline": paper["title"],
            "author": [{"@type": "Person", "name": n} for n in paper["authors"]],
            "inLanguage": "en",
            "datePublished": paper["date"],
            "url": paper["url"],
            "sameAs": paper["url"],
            "description": paper["summary"][self.lang],
            "genre": self.l(paper["type"]),
        }
        if "doi" in paper:
            scholarly["identifier"] = "https://doi.org/" + paper["doi"]
        if "image" in paper:
            scholarly["image"] = self.base + paper["image"]
        fields = [
            ("citation_title", paper["title"]),
            ("citation_publication_date", paper["date"].replace("-", "/")),
        ]
        fields += [("citation_author", n) for n in paper["authors"]]
        if paper["type"] == "journal":
            fields.append(("citation_journal_title", paper["venue"]))
        if paper["type"] in ("conference", "abstract", "conference-manuscript"):
            fields.append(("citation_conference_title", paper["venue"]))
        if "doi" in paper:
            fields.append(("citation_doi", paper["doi"]))
        for k, meta in [("volume", "volume"), ("number", "issue")]:
            if k in paper["citation"]:
                fields.append(("citation_" + meta, paper["citation"][k]))
        extra = "".join(f'<meta name="{field}" content="{escape(val)}">\n' for field, val in fields)
        return self.page(
            key,
            name + " | " + escape(self.profile["name"]),
            summary,
            body,
            scholarly,
            extra,
            share=paper.get("image"),
        )

    def standard(self, key, desc, body):
        return self.page(key, self.l(key) + " | " + escape(self.profile["name"]), self.l(desc), body)


def bibtex(p):
    kind = {"journal": "article", "conference": "inproceedings"}.get(p["type"], "misc")
    fields = {"title": "{" + p["title"] + "}", "author": " and ".join(p["authors"]), "year": str(p["year"])}
    if kind == "article":
        fields["journal"] = p["venue"]
    elif kind == "inproceedings":
        fields["booktitle"] = p["venue"]
    elif p["type"] in ("abstract", "conference-manuscript"):
        fields["howpublished"] = p["venue"]
    fields.update(p["citation"])
    if "doi" in p:
        fields["doi"] = p["doi"]
    fields["url"] = p["url"]
    entries = ",\n".join("  " + k + " = {" + v + "}" for k, v in fields.items())
    return "@" + kind + "{" + p["id"] + str(p["year"]) + ",\n" + entries + "\n}"
