"""Content layouts used by the static site builder."""

from html import escape
from urllib.parse import urlsplit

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
            email=link("mailto:" + p["email"], self.l("email")),
            profiles=social,
            photo=self.img("portrait", escape(p["name"]), sizes="(max-width: 600px) 132px, (max-width: 900px) 24vw, 272px", priority=True),
            portrait_url=escape(self.images["portrait"]["fallback"]),
            location=icon("pin") + self.v(p["location"]),
            role=self.v(self.current_role["title"]),
            employer=escape(self.current_role["org"]),
        )
        entity = {
            "@context": "https://schema.org",
            "@type": "ProfilePage",
            "url": self.canonical("home", self.lang),
            "inLanguage": self.lang,
            "headline": p["identity"][self.lang],
            "description": p["intro"][self.lang],
            "mainEntity": {
                "@type": "Person",
                "@id": self.base + "#person",
                "name": p["name"],
                "url": self.base,
                "jobTitle": self.current_role["title"][self.lang],
                "worksFor": {"@type": "Organization", "name": self.current_role["org"]},
                "image": self.base + self.images["portrait"]["fallback"],
                "sameAs": list(p["links"].values()),
                "knowsAbout": [i["title"][self.lang] for i in p["interests"]],
            },
        }
        return self.page(
            "home", escape(p["name"]) + " | " + self.v(p["identity"]), self.v(p["intro"]), hero, entity
        )

    def research_studies(self):
        lead = self.papers["floating-debris"]
        title = link(self.url("paper-" + lead["id"]), self.v(lead["studyTitle"]))
        source = link(lead["image"], self.l("illustration"))
        graphic = template("debris-figure.html", caption=self.l("vision_fusion"), detector=self.l("detector_branch"),
                           language=self.l("language_branch"), fusion=self.l("combine_scores"),
                           result=self.l("fusion_result"), source=source)
        articles = [
            f'<article class="lead-study"><div><p class="meta">{self.l(lead["type"])} · {lead["year"]}</p>'
            f'<h3>{title}</h3><p>{self.v(lead["sections"]["approach"])}</p>'
            f'{self.go("paper-" + lead["id"], "fullrecord")}</div>{graphic}</article>'
        ]
        supporting = []
        for paper in self.papers.values():
            if paper is lead or "image" not in paper:
                continue
            art = self.artwork(paper, sizes="(max-width: 720px) 90vw, 335px")
            image_link = link(paper["image"], art, "study-art")
            label = self.v(paper["studyTitle"]) if "studyTitle" in paper else escape(paper["title"])
            record = link(self.url("paper-" + paper["id"]), label)
            supporting.append(
                f'<article>{image_link}<p class="meta">{self.l(paper["type"])} · {paper["year"]}</p>'
                f'<h3>{record}</h3><p>{self.v(paper["summary"])}</p></article>'
            )
        articles.append('<div class="study-grid">' + "".join(supporting) + '</div>')
        return self.section("studies", self.l("case"), "".join(articles), more=self.go("publications", "allpapers"))

    def research(self):
        p = self.profile
        body = self.top(self.l("research"), self.v(p["vision"]))
        body += self.research_studies()
        body += self.section("interests", self.l("research_area"), self.interests(p["interests"]))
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
        email = link("mailto:" + p["email"], p["email"])
        body += self.section(
            "collaborations", self.l("collab"),
            f'<p>{self.l("coauth")}</p><div class="collaboration-marks">{"".join(collaborations)}</div>'
            f'<p class="collaboration-contact">{self.v(p["contact"])} {email}</p>',
            "tinted",
        )
        body += self.section("future", self.l("future"), f"<p>{self.v(p['future'])}</p>")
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
            rows = "".join(self.paper_row(p, compact=True) for p in allpapers if p["type"] == kind)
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
        selected = "".join(self.project(p) for p in entries if "preview" in p)
        remaining = "".join(self.project(p) for p in entries if "preview" not in p)
        body = self.top(self.l("projects"), self.l("projectdesc"))
        body += (
            f'<div class="wrap catalogue">{controls}'
            f'<section data-group id="selected"><h2>{self.l("selected")}</h2><div class="project-grid">{selected}</div></section>'
            f'<section data-group id="more-projects"><h2>{self.l("moreprojects")}</h2>{remaining}</section></div>'
        )
        return self.standard("projects", "projectdesc", body)

    def roles(self, group):
        return "".join(self.role(r) for r in self.data["experience"] if r["group"] == group)

    def employment_timeline(self):
        companies = {}
        for role in self.data["experience"]:
            if role["group"] == "industry":
                companies.setdefault(role.get("employerGroup", role["org"]), []).append(role)
        timelines = []
        for company, roles in companies.items():
            mark = self.logo(roles[0]["logo"]) if roles[0].get("logo") else ""
            heading = self.entry_header(mark, f'<h3 lang="en">{escape(company)}</h3>')
            rows = []
            for r in roles:
                rows.append(
                    f'<li><details><summary class="disclosure-row"><strong>{self.v(r["title"])}</strong>'
                    f'<span class="row-meta">{self.v(r["dates"])}</span></summary>'
                    f'<div class="item-detail"><p class="org" lang="en">{escape(r["org"])}</p>'
                    f'<p>{self.v(r["summary"])}</p></div></details></li>'
                )
            timelines.append(f'{heading}<ol class="timeline">{"".join(rows)}</ol>')
        return "".join(timelines)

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
        jump = link("#engineering-cases", self.l("engineering_cases"), "section-jump")
        body = self.top(self.l("experience"), self.l("experiencedesc"), more=jump)
        body += self.section("employment", self.l("work"), self.employment_timeline())
        body += self.section("education", self.l("edu"), self.degrees(compact=True))
        cases = []
        for project in self.data["projects"]:
            if "caseStudy" in project:
                title = link(self.url("case-" + project["id"]), self.v(project["title"]))
                cases.append(
                    f'<li><p class="meta">{self.v(project["kind"])}</p><h3>{title}</h3>'
                    f'<p class="tech">{escape(" · ".join(project["technologies"]))}</p></li>'
                )
        body += self.section("engineering-cases", self.l("engineering_cases"),
                             '<ul class="case-index">' + "".join(cases) + '</ul>')
        body += self.section("industry", self.l("industry"), self.industries(), "tinted")
        body += self.section("research-roles", self.l("lab"), self.roles("academic"), "tinted")
        body += self.section("service", self.l("service"), self.service())
        body += self.section("awards", self.l("awards"), self.awards())
        body += self.section("skills", self.l("expertise"), self.skills(), "tinted")
        return self.standard("experience", "experiencedesc", body)

    def engineering_case(self, project):
        study = project["caseStudy"]
        preview = project["preview"]
        title = self.v(project["title"])
        intro = self.v(study["intro"])
        body = self.top(title, intro, "experience")
        result_link = link(preview["source"], self.l("savedoutput" if "clause" in preview else "experiment"))
        source = link(project["url"], self.l("repo"))
        body += template(
            "engineering-case.html", method_heading=self.l("implementation"), method=self.v(study["method"]),
            finding_heading=self.l("finding"), finding=self.v(study["finding"]), scope_heading=self.l("scope"),
            scope=self.v(study["scope"]), tools=escape(" · ".join(project["technologies"])),
            evidence=self.project_preview(preview), source=source, result_link=result_link,
            back=link(self.url("experience") + "#engineering-cases", self.l("engineering_cases")),
        )
        return self.page("case-" + project["id"], title + " | " + escape(self.profile["name"]), intro, body)

    def teaching(self):
        body = self.top(self.l("talks"), self.l("teaching_interests"))
        inquiries = link("mailto:" + self.profile["email"], self.l("workshop_contact"), "text-link")
        workshops = []
        for workshop in self.data["workshops"]:
            image = self.img(workshop["image"], self.v(workshop["alt"]), sizes="(max-width: 720px) 90vw, 342px")
            workshops.append(f'<article>{image}<h3>{self.v(workshop["title"])}</h3></article>')
        body += self.section(
            "workshops", self.l("workshops"), '<div class="interests">' + "".join(workshops) + "</div>", more=inquiries
        )
        body += self.section("course", self.l("course"), self.roles("teaching"))
        talks = "".join(
            f'<div id="talk-{t["date"]}">{self.talk(t, photo=True)}</div>' for t in self.data["talks"]
        )
        body += self.section("talks", self.l("lecture"), talks, "tinted")
        title = self.l("teaching_title") + " | " + escape(self.profile["name"])
        return self.page("teaching", title, self.l("teachingdesc"), body)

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
            f"<div>{contact} · {link(self.base, urlsplit(self.base).hostname)}</div><div>{socials}</div></div>"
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
