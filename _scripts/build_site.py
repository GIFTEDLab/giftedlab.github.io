"""Build the static GIFTED Lab website with Python's standard library."""

from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
from string import Template
import json
import re


REPO = Path(__file__).resolve().parents[1]
ROOT = "{{root}}"
SITE_URL = "https://giftedlab.github.io/"
EMAIL = "jwang22@scu.edu"
SCU = "https://www.scu.edu/"
SCHOLAR = "https://scholar.google.com/citations?user=hnPB1o8AAAAJ&hl=en"
EXPANSION = "Geometric Informatics For Technology, Engineering, and Design"
ADDRESS = "500 El Camino Real, Santa Clara, CA 95053"
MAP = "https://www.google.com/maps/search/?api=1&query=500+El+Camino+Real+Santa+Clara+CA+95053"
SCU_LOGO = {
    "src": "assets/images/scu-horizontal-logo.jpg",
    "alt": "Santa Clara University",
    "width": 1801,
    "height": 646,
}

NAV = [
    ("research", "Research"),
    ("publications", "Publications"),
    ("team", "Team"),
    ("news", "News"),
    ("teaching", "Teaching"),
]
MORE = [
    ("talk", "Talks"),
    ("software-and-code", "Software & code"),
    ("others", "Resources"),
    ("awards", "Awards & grants"),
]


def read_data(filename):
    return json.loads((REPO / "_data" / filename).read_text(encoding="utf-8"))


LAB = read_data("lab.json")
PUBLICATIONS = read_data("publications.json")
SOFTWARE = read_data("software.json")
HOME = LAB["home"]
PAPER_BY_ID = {paper["id"]: paper for paper in PUBLICATIONS}
BASE = Template((REPO / "_templates" / "base.html").read_text(encoding="utf-8"))
STYLE_VERSION = sha256((REPO / "assets" / "site.css").read_text(encoding="utf-8").encode("utf-8")).hexdigest()[:12]


def url(route=""):
    return f"{ROOT}{route}/" if route else ROOT


def link(target, label, css=""):
    cls = f' class="{css}"' if css else ""
    return f'<a{cls} href="{escape(target)}">{escape(label)}</a>'


def button(target, label, primary=False):
    return link(target, label, "button button-primary" if primary else "button")


def nav_link(route, label, active, css="nav-link"):
    current = ' aria-current="page"' if route == active else ""
    return f'<a class="{css}" href="{url(route)}"{current}>{escape(label)}</a>'


def brand():
    return (
        f'<a class="brand" href="{url()}" aria-label="GIFTED Lab at Santa Clara University home">'
        f'{img(SCU_LOGO, eager=True)}<span class="brand-name">GIFTED Lab</span></a>'
    )


def header(active):
    nav = "".join(nav_link(route, label, active) for route, label in NAV)
    more = "".join(nav_link(route, label, active) for route, label in MORE)
    join = nav_link("join", "Join the lab", active, "button button-primary")
    return f"""<header class="site-header">
      <div class="wrap header-inner">
        {brand()}
        <button type="button" class="button nav-toggle" aria-expanded="false" aria-controls="site-nav" hidden>Menu</button>
        <nav id="site-nav" class="site-nav" aria-label="Main navigation">
          {nav}
          <details class="nav-more">
            <summary>More <span class="chevron" aria-hidden="true"></span></summary>
            <div class="more-links">{more}</div>
          </details>
          {join}
        </nav>
      </div>
      <noscript><nav class="wrap site-nav no-script-nav" aria-label="Site links">{nav}{more}{join}</nav></noscript>
    </header>"""


def profile_links(icons=False):
    links = []
    for profile in HOME["profiles"]:
        target, label = profile["href"], profile["label"]
        if not icons:
            links.append(link(target, label, "text-link"))
            continue
        links.append(
            f'<a class="text-link profile-link" href="{escape(target)}">'
            f'<img src="{ROOT}assets/images/{escape(profile["icon"])}" width="20" height="20" alt="">'
            f'{escape(label)}</a>'
        )
    return "".join(links)


def footer():
    blocks = []
    for heading, items in (("Explore", NAV), ("Lab resources", MORE + [("join", "Openings")])):
        navigation = "".join(link(url(route), label) for route, label in items)
        blocks.append(f'<nav class="footer-nav" aria-label="{heading}"><h2>{heading}</h2>{navigation}</nav>')
    return f"""<footer class="site-footer" id="contact">
      <div class="wrap footer-grid">
        <div>
          {brand()}
          <p>Department of Mechanical Engineering</p>
          <address>{link(MAP, ADDRESS)}<br>{link("mailto:" + EMAIL, EMAIL)}</address>
          <div class="action-set">{profile_links()}</div>
        </div>
        {"".join(blocks)}
      </div>
      <div class="wrap footer-bottom">
        <span>{EXPANSION}</span>
        {link(SCU, "Santa Clara University")}
      </div>
    </footer>"""


def img(asset, eager=False, css=""):
    cls = f' class="{css}"' if css else ""
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (
        f'<img{cls} src="{ROOT}{escape(asset["src"])}" alt="{escape(asset["alt"])}"'
        f' width="{asset["width"]}" height="{asset["height"]}" decoding="async" {loading}>'
    )


def figure(asset, css="", caption="", source="", eager=False):
    label = caption or asset["alt"]
    source_attr = f' data-source="{escape(source)}"' if source else ""
    return (
        f'<a class="figure-link {css}" href="{ROOT}{escape(asset["src"])}"'
        f' data-zoom data-caption="{escape(label)}"{source_attr}>{img(asset, eager=eager)}</a>'
    )


def body_paragraphs(items, css=""):
    class_attr = f' class="{css}"' if css else ""
    return "".join(f"<p{class_attr}>{item}</p>" for item in items)


def rich_body(blocks):
    parts = []
    open_list = False
    for block in blocks:
        is_item = block["kind"] == "item"
        if is_item and not open_list:
            parts.append("<ul>")
        elif open_list and not is_item:
            parts.append("</ul>")
        tag = "li" if is_item else "p"
        parts.append(f'<{tag}>{block["html"]}</{tag}>')
        open_list = is_item
    if open_list:
        parts.append("</ul>")
    return "".join(parts)


def page_heading(title, description=(), actions=""):
    return f"""<header class="page-heading"><div class="wrap">
      <h1>{escape(title)}</h1>
      {body_paragraphs(description, "lead")}
      {f'<div class="action-set">{actions}</div>' if actions else ''}
    </div></header>"""


def section_head(title, destination="", label=""):
    more = link(destination, label, "text-link") if destination else ""
    return f'<div class="section-head"><h2>{escape(title)}</h2>{more}</div>'


def drawer(label, body, css="drawer", summary_css=""):
    return (
        f'<details class="{css}"><summary class="{summary_css}">{escape(label)}'
        '<span class="chevron" aria-hidden="true"></span></summary>'
        f'{body}</details>'
    )


def paper_card(paper, element_id=True, eager=False):
    title = paper["title"]
    identifier = f' id="{paper["id"]}"' if element_id else ""
    year, group = paper["year"], paper["group"]
    controls = "".join(button(item["href"], item["label"]) for item in paper["actions"])
    abstract = escape(paper["abstract"])
    if paper.get("abstract_source"):
        source_link = link(paper["abstract_source"], "Full abstract")
        abstract += f'</p><p class="meta">Research summary. {source_link}'
    controls += drawer("Abstract", f'<div class="abstract-text"><p>{abstract}</p></div>', "paper-disclosure", "button")
    citation = drawer("Citation", f'<div class="abstract-text paper-citation"><p>{paper["citation"]}</p></div>', "paper-disclosure", "button")
    image_caption = paper["figure_label"] + " · " + title
    image = figure(paper["image"], "paper-figure", image_caption, paper.get("figure_source", ""), eager)
    return f"""<article class="paper"{identifier} data-year="{year}" data-type="{escape(group)}">
      {image}
      <div class="paper-content">
        <p class="paper-meta">{year} · {escape(paper["kind"])}</p>
        <h3>{link(paper["primary"], title)}</h3>
        <p class="paper-authors">{escape(paper["authors"])}</p>
        <p class="paper-venue">{escape(paper["venue"])}</p>
        <div class="paper-actions">{controls}{citation}</div>
      </div>
    </article>"""


def area_card(area):
    return f"""<a class="area-card" href="{url("research")}#{area["id"]}">
      {img(area["images"][0], True)}
      <div class="area-card-text"><h3>{escape(area["label"])}</h3><p>{escape(area["summary"])}</p></div>
    </a>"""


def home_page():
    featured = "".join(paper_card(PAPER_BY_ID[paper_id], False, True) for paper_id in ["llm-optimization", "style-ih-gan"])
    selected = "".join(area_card(area) for area in LAB["research"][:3])
    headline_news = [
        ("LLMs as optimization controllers", "Published in Advances in Engineering Software", "news-1"),
        ("Style-IH-GAN published", "Published in Engineering with Computers", "news-2"),
        ("CH-WGAN published", "Published in the Journal of Mechanical Design", "news-4"),
    ]
    news = "".join(
        f'<article class="news-card"><span class="eyebrow">2026</span><h3>{link(url("news") + "#" + anchor, title)}</h3><p>{venue}</p></article>'
        for title, venue, anchor in headline_news
    )
    return f"""<section class="hero">
      <div class="wrap hero-inner">
        <div class="hero-copy">
          <p class="eyebrow">Mechanical Engineering at Santa Clara University</p>
          <h1>Engineering design <span>with geometry and AI</span></h1>
          <p class="lead">The GIFTED Lab develops computational methods to design, simulate, and manufacture engineered systems.</p>
          <div class="action-set">{button(url("research"), "Explore research", True)}{button(url("publications"), "View publications")}</div>
        </div>
        <figure class="hero-figure">
          {img(HOME["hero"], True)}
          <figcaption>Architected cellular materials</figcaption>
        </figure>
      </div>
    </section>
    <section class="section" aria-labelledby="about">
      <div class="wrap about-layout">
        <div><h2 id="about">About the lab</h2>{link(SCU, "Santa Clara University", "scu-affiliation")}</div>
        <div class="about-text prose">
          {body_paragraphs(HOME["about"])}
          <div class="action-set">{profile_links(icons=True)}</div>
        </div>
      </div>
    </section>
    <section class="section section-tint">
      <div class="wrap">
        {section_head("Lab news", url("news"), "News archive")}
        <div class="news-grid">{news}</div>
      </div>
    </section>
    <section class="section">
      <div class="wrap">
        {section_head("Research", url("research"), "All research areas")}
        <div class="areas-grid">{selected}</div>
      </div>
    </section>
    <section class="section section-tint">
      <div class="wrap">
        {section_head("Selected publications", url("publications"), "All publications")}
        <div class="paper-list">{featured}</div>
      </div>
    </section>
    <section class="join-band">
      <div class="wrap"><div><h2>Join the GIFTED Lab</h2><p>Research opportunities for graduate and undergraduate students.</p></div>
      {button(url("join"), "View openings")}</div>
    </section>"""


def article_key(text):
    return "".join(ch.lower() for ch in text if ch.isalnum()).replace("twodimensional", "2d")


def find_paper(reference):
    links = set(reference["urls"])
    for paper in PUBLICATIONS:
        if any(action["href"] in links for action in paper["actions"]):
            return paper
    key = article_key(reference["title"])
    return next((paper for paper in PUBLICATIONS if article_key(paper["title"]) == key), None)


def research_page():
    areas = LAB["research"]
    related = ["llm-optimization", "style-ih-gan", "implicit-architected-materials", "sla-journal", "neural-topology"]
    nav = "".join(link("#" + area["id"], area["label"], "button") for area in areas)
    nav += link("#project-gallery", "Project gallery", "button")
    rows = []
    for area, paper_id in zip(areas, related):
        refs = []
        for reference in area["references"]:
            paper = find_paper(reference)
            record_link = link(url("publications") + "#" + paper["id"], "Publication details", "record-link") if paper else ""
            refs.append(f'<li>{reference["citation"]} {record_link}</li>')
        refs_list = f'<ul class="reference-list">{"".join(refs)}</ul>'
        figures = "".join(figure(asset) for asset in area["images"])
        description = body_paragraphs(area["body"]) if area["body"] else f'<p>{escape(area["summary"])}</p>'
        rows.append(f"""<section id="{area["id"]}">
          <h2>{escape(area["title"])}</h2>
          <div class="prose narrow">{description}</div>
          <div class="image-grid">{figures}</div>
          <div class="research-paper">{paper_card(PAPER_BY_ID[paper_id], False)}</div>
          {drawer(f"Related publications ({len(refs)})", refs_list)}
        </section>""")
    gallery = "".join(
        f'<figure class="gallery-figure">{figure(asset)}<figcaption>{link(ROOT + asset["link"], asset["title"])}</figcaption></figure>'
        for asset in HOME["gallery"]
    )
    return f"""{page_heading("Research", LAB["research_intro"])}
    <div class="subnav"><nav class="wrap pill-navigation" aria-label="Research areas">{nav}</nav></div>
    <div class="section wrap section-stack">{"".join(rows)}</div>
    <section class="section section-tint" id="project-gallery"><div class="wrap">
      <h2 class="gallery-heading">Project gallery</h2><div class="gallery-grid">{gallery}</div>
    </div></section>"""


def publications_page():
    by_year = defaultdict(list)
    for paper in PUBLICATIONS:
        by_year[paper["year"]].append(paper)
    years = sorted(by_year, reverse=True)
    groups = []
    for year in years:
        papers = sorted(by_year[year], key=lambda p: p.get("published", ""), reverse=True)
        articles = "".join(paper_card(paper) for paper in papers)
        groups.append(f'<section class="paper-group" id="year-{year}"><h2>{year}</h2><div class="paper-list">{articles}</div></section>')
    year_options = "".join(f'<option value="{year}">{year}</option>' for year in years)
    types = sorted({paper["group"] for paper in PUBLICATIONS})
    type_options = "".join(f'<option>{escape(group)}</option>' for group in types)
    heading = page_heading("Publications",
        ["Explore the GIFTED Lab’s research by year, with graphical abstracts, papers, and code."],
        button(SCHOLAR, "Google Scholar"))
    return f"""{heading}
    <div class="section wrap">
      <div class="paper-controls" hidden>
        <form class="filter-fields" role="search" aria-label="Filter publications">
          <label>Search publications<input name="query" type="search" placeholder="Title, author, or keyword"></label>
          <label>Year<select name="year"><option value="">All years</option>{year_options}</select></label>
          <label>Type<select name="type"><option value="">All types</option>{type_options}</select></label>
          <button class="button" type="reset">Clear</button>
        </form>
        <p class="meta filter-status" role="status"></p>
      </div>
      <p class="no-results" hidden>No publications match these filters.</p>
      {"".join(groups)}
    </div>"""


def team_page():
    rows = []
    for group in LAB["team"]:
        cards = []
        for person in group["people"]:
            title = escape(person["name"])
            photo = img(person["photo"])
            bio = f'<div class="prose">{rich_body(person["bio"])}</div>'
            role = f'<p class="meta">{escape(person["position"])}</p>' if person["position"] else ""
            featured = group["title"] == "Principal Investigator"
            css = "person person-feature" if featured else "person"
            heading = f'<h3>{title}</h3>{role}'
            if featured:
                degrees = "".join(f"<li>{degree}</li>" for degree in person["education"])
                content = f"""<div class="person-body">
                  {heading}<p class="meta">{person["affiliation"]}</p>
                  <h4>About Me</h4>{bio}
                  <h4>Education</h4><ul>{degrees}</ul>
                </div>"""
            else:
                content = f'<div class="person-body">{heading}</div>{drawer("Read biography", bio)}'
            cards.append(
                f'<article class="{css}" id="{person["id"]}">{photo}{content}</article>'
            )
        cards_html = cards[0] if len(cards) == 1 else f'<div class="people-grid">{"".join(cards)}</div>'
        rows.append(f'<section><h2>{escape(group["title"])}</h2>{cards_html}</section>')
    heading = page_heading("Team", actions=button(url("join"), "Join the lab"))
    return f'{heading}<div class="section wrap section-stack">{"".join(rows)}</div>'


def teaching_page():
    rows = []
    for school in LAB["teaching"]:
        roles = []
        for role in school["roles"]:
            courses = "".join(
                f'<div class="course"><dt>{escape(row["course"])}</dt><dd>{escape(row["terms"])}</dd></div>'
                for row in role["courses"]
            )
            roles.append(f'<h3>{escape(role["label"])}</h3><dl class="course-list">{courses}</dl>')
        rows.append(f'<section><h2>{escape(school["name"])}</h2>{"".join(roles)}</section>')
    return f'{page_heading("Teaching")}<div class="section wrap section-stack">{"".join(rows)}</div>'


def talks_page():
    buckets = defaultdict(list)
    for talk in LAB["talks"]:
        photos = "".join(figure(photo) for photo in talk["images"])
        photos_html = f'<div class="image-grid">{photos}</div>' if photos else ""
        abstract = f'<div class="abstract-text"><p>{escape(talk["abstract"])}</p></div>'
        details = drawer("Abstract", abstract) if talk["abstract"] else ""
        buckets[talk["group"]].append(f"""<article class="talk">
          <p class="meta">{escape(talk["type"])}</p>
          <h3>{escape(talk["event"])}</h3><p>{escape(talk["title"])}</p>
          {photos_html}{details}
        </article>""")
    sections = "".join(f'<section><h2>{group}</h2><div class="talks-grid">{"".join(cards)}</div></section>' for group, cards in buckets.items())
    return f'{page_heading("Talks")}<div class="section wrap section-stack">{sections}</div>'


def awards_page():
    rows = []
    awards = LAB["awards"]
    for grant in awards["grants"]:
        name, _, description = grant.partition("Title:")
        project, _, meta = description.partition("Awarded:")
        heading = name.strip(" .")
        if heading == "NSF-CDS&E-2245299":
            heading = link("https://www.nsf.gov/awardsearch/showAward?AWD_ID=2245299", heading)
        rows.append(f'<li class="grant"><h3>{heading}</h3><p>{project.strip()}</p><p class="meta">Awarded {meta.strip()}</p></li>')
    return f"""{page_heading("Awards & grants")}
    <div class="wrap section section-stack">
      <section><h2>Research grants</h2><ul class="grant-list">{"".join(rows)}</ul></section>
      <section><h2>Service awards</h2>{body_paragraphs(awards["service"])}
        {figure(awards["photo"], "award-photo")}
      </section>
    </div>"""


def resources_page():
    sections = []
    for resource in LAB["resources"]:
        links = "".join(f"<li>{item}</li>" for item in resource["links"])
        sections.append(f'<section class="link-card"><h2>{escape(resource["name"])}</h2><ul>{links}</ul></section>')
    return f'{page_heading("Resources")}<div class="section wrap"><div class="link-grid">{"".join(sections)}</div></div>'


def software_page():
    cards = []
    for software in SOFTWARE:
        links = button(software["url"], "Code")
        if software.get("paper"):
            links += button(url("publications") + "#" + software["paper"], "Publication")
        cards.append(f"""<article class="link-card">
          <h2>{escape(software["name"])}</h2>
          <p class="paper-venue">{escape(software["description"])}</p>
          <div class="action-set" style="margin-top:.65rem">{links}</div>
        </article>""")
    header_html = page_heading("Software & code", actions=button("https://github.com/GIFTEDLab", "GIFTED Lab on GitHub"))
    return f'{header_html}<div class="section wrap"><div class="link-grid">{"".join(cards)}</div></div>'


def news_page():
    rows = "".join(f'<li class="news-entry" id="news-{i}">{item}</li>' for i, item in enumerate(HOME["news"], 1))
    return f'{page_heading("Lab news")}<div class="section wrap"><ul class="news-list">{rows}</ul></div>'


def join_page():
    labels = {
        "About Lab.": "About the lab",
        "About Graduate Programs.": "Graduate programs",
        "About SCU.": "About Santa Clara University",
    }
    body = []
    for block in HOME["openings"]:
        html = block["html"]
        prefix = next((key for key in labels if html.startswith(key)), "")
        if prefix:
            body.append({"kind": "paragraph", "html": f'<strong>{labels[prefix]}</strong> {html.removeprefix(prefix).strip()}'})
        elif html == "Qualifications":
            body.append({"kind": "paragraph", "html": "<strong>Qualifications</strong>"})
        elif html.startswith("·"):
            body.append({"kind": "item", "html": html.lstrip("· ")})
        else:
            body.append(block)
    return f"""{page_heading("Join the GIFTED Lab")}
    <section class="section"><div class="wrap join-layout">
      <div class="prose"><h2>Openings</h2>{rich_body(body)}</div>
      <aside class="join-card">
        {img(HOME["campus"])}
        <div class="prose"><h3>Contact</h3><p>{link("mailto:" + EMAIL, EMAIL)}</p>
        <p>{link(MAP, ADDRESS)}</p>{button("mailto:" + EMAIL, "Email Dr. Wang", True)}</div>
      </aside>
    </div>
    <div class="wrap">
      <figure class="campus-banner">{img(HOME["banner"])}</figure>
      {img(SCU_LOGO, css="campus-mark")}
    </div>
    </section>"""


def write_page(slug, title, description, content):
    status_page = slug == "404"
    path = REPO / "404.html" if status_page else REPO / slug / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    rel = "/" if status_page else "../" if slug else "./"
    canonical = "" if status_page else f'<link rel="canonical" href="{SITE_URL}{slug + "/" if slug else ""}">'
    html = BASE.substitute(
        root=ROOT, title=escape(title), description=escape(description),
        style_version=STYLE_VERSION,
        page_class=slug or "home", canonical=canonical,
        header=header(slug), content=content, footer=footer(),
    ).replace(ROOT, rel)
    normalized = "\n".join(line.rstrip() for line in html.splitlines()) + "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def main():
    pages = [
        ("", "GIFTED Lab at Santa Clara University", "Engineering design with geometry and AI at Santa Clara University.", home_page),
        ("research", "Research", "Explore the GIFTED Lab’s five areas of engineering design research.", research_page),
        ("publications", "Publications", "Papers, graphical abstracts, and code from the GIFTED Lab.", publications_page),
        ("team", "Team", "Meet the GIFTED Lab’s researchers and alumni at Santa Clara University.", team_page),
        ("teaching", "Teaching", "Courses taught by Jun Wang at Santa Clara University, University of Maryland, and University at Buffalo.", teaching_page),
        ("news", "Lab news", "Research, awards, and milestones from the GIFTED Lab.", news_page),
        ("talk", "Talks", "Conference presentations, posters, and invited talks by the GIFTED Lab.", talks_page),
        ("software-and-code", "Software & code", "Open research code and software from the GIFTED Lab.", software_page),
        ("others", "Resources", "Engineering design, machine learning, and geometry resources from the GIFTED Lab.", resources_page),
        ("awards", "Awards & grants", "Research grants, student awards, and service recognition for the GIFTED Lab.", awards_page),
        ("join", "Join the GIFTED Lab", "Graduate and undergraduate research opportunities at the GIFTED Lab.", join_page),
    ]
    for slug, title, description, render in pages:
        write_page(slug, f"{title} | GIFTED Lab" if slug else title, description, render())
    write_page("404", "Page not found | GIFTED Lab", "Page not found.", page_heading("Page not found", actions=button(url(), "GIFTED Lab home", True)))
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for slug, *_ in pages:
        sitemap.append(f'  <url><loc>{SITE_URL}{slug + "/" if slug else ""}</loc></url>')
    sitemap.append("</urlset>")
    (REPO / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8", newline="\n")
    print(f"Built {len(pages)} pages and a 404 page.")


if __name__ == "__main__":
    main()
