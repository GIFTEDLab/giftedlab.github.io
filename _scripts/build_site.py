"""Build the static GIFTED Lab website with Python's standard library."""

from collections import defaultdict
from hashlib import sha256
from html import escape
from pathlib import Path
from string import Template
import json


REPO = Path(__file__).resolve().parents[1]
ROOT = "{{root}}"
SITE_URL = "https://giftedlab.scu.edu/"
EMAIL = "jwang22@scu.edu"
SCU = "https://www.scu.edu/"
SCHOLAR = "https://scholar.google.com/citations?user=hnPB1o8AAAAJ&hl=en"
EXPANSION = "Geometric Informatics for Technology, Engineering, and Design"
ADDRESS = "500 El Camino Real, Santa Clara, CA 95053"
MAP = "https://www.google.com/maps/search/?api=1&query=500+El+Camino+Real+Santa+Clara+CA+95053"
SCU_LOGO = {
    "src": "assets/images/scu-horizontal-logo.jpg",
    "alt": "Santa Clara University",
    "width": 1801,
    "height": 646,
}
LAB_LOGO = {
    "src": "assets/images/gifted-lab-logo.png",
    "alt": "GIFTED Lab",
    "width": 1112,
    "height": 393,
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
PUBLICATIONS = sorted(
    read_data("publications.json"),
    key=lambda paper: (paper["year"], paper.get("published", "")),
    reverse=True,
)
SOFTWARE = read_data("software.json")
HOME = LAB["home"]
BY_AREA = {area["id"]: [] for area in LAB["research"]}
for paper in PUBLICATIONS:
    BY_AREA[paper["area"]].append(paper)
PAPERS_BY_ID = {paper["id"]: paper for paper in PUBLICATIONS}
PEOPLE_BY_ID = {person["id"]: person for group in LAB["team"] for person in group["people"]}
if len(PAPERS_BY_ID) != len(PUBLICATIONS):
    raise ValueError("Publication IDs must be unique.")
if len({item["id"] for item in HOME["news"]}) != len(HOME["news"]):
    raise ValueError("News IDs must be unique.")
BASE = Template((REPO / "_templates" / "base.html").read_text(encoding="utf-8"))


def asset_version(filename):
    source = (REPO / "assets" / filename).read_text(encoding="utf-8")
    return sha256(source.encode("utf-8")).hexdigest()[:12]


STYLE_VERSION = asset_version("site.css")
LAYOUT_VERSION = asset_version("layout.css")
SCRIPT_VERSION = asset_version("site.js")
VISITOR_STYLES = asset_version("visitors.css")
VISITOR_SCRIPT = asset_version("visitors.js")
VISITOR_MAP = (REPO / "_templates" / "visitors.html").read_text(encoding="utf-8")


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


def brand(*, show_logo=False):
    lab = img(LAB_LOGO, eager=True) if show_logo else '<span class="brand-name">GIFTED Lab</span>'
    return (
        f'<a class="brand" href="{url()}" aria-label="GIFTED Lab at Santa Clara University home">'
        f'{img(SCU_LOGO, eager=True)}{lab}</a>'
    )


def header(active):
    nav = "".join(nav_link(route, label, active) for route, label in NAV)
    more = "".join(nav_link(route, label, active) for route, label in MORE)
    join = nav_link("join", "Join the lab", active, "button button-primary")
    return f"""<header class="site-header">
      <div class="wrap header-inner">
        {brand(show_logo=True)}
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
        if heading == "Explore":
            navigation += f'<a href="{url()}#visitors" data-visitor-link hidden>Visitor map</a>'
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
        <details class="visit-privacy">
          <summary><span aria-hidden="true">i</span>Visitor privacy</summary>
          <p>The GIFTED Lab uses Cloudflare to count visits. The lab keeps the page, time, approximate country and IP address in a private log for up to 30 days. Only totals appear on the map. We keep daily country totals for 90 days.</p>
          <p>A random identifier in this tab helps count visits. A new visit starts after 30 minutes of inactivity. To opt out of the counter, enable Global Privacy Control or Do Not Track in your browser.</p>
        </details>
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
    if not (REPO / asset["src"]).is_file() or not asset["alt"].strip():
        raise ValueError(f'Missing figure or alternative text: {asset["src"]}')
    label = caption or asset["alt"]
    if asset.get("credit"):
        label += " · " + asset["credit"]
    source = source or asset.get("source", "")
    source_attr = f' data-source="{escape(source)}"' if source else ""
    if asset.get("source_label"):
        source_attr += f' data-source-label="{escape(asset["source_label"])}"'
    return (
        f'<a class="figure-link {css}" href="{ROOT}{escape(asset["src"])}"'
        f' data-zoom data-caption="{escape(label)}"{source_attr}{license_attributes(asset)}>'
        f'{img(asset, eager=eager)}</a>'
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


def paper_card(paper):
    title = paper["title"]
    year, group = paper["year"], paper["group"]
    controls = "".join(button(item["href"], item["label"]) for item in paper["actions"])
    abstract = escape(paper["abstract"])
    if paper.get("abstract_source"):
        source_link = link(paper["abstract_source"], "Full abstract")
        abstract += f'</p><p class="meta">Research summary. {source_link}'
    controls += drawer("Abstract", f'<div class="abstract-text"><p>{abstract}</p></div>', "paper-disclosure", "button")
    citation = drawer("Citation", f'<div class="abstract-text paper-citation"><p>{paper["citation"]}</p></div>', "paper-disclosure", "button")
    if paper.get("related_figures"):
        figures = "".join(
            f'<p><a href="{ROOT}{escape(item["src"])}" data-zoom data-caption="{escape(item["title"])}">'
            f'{escape(item["title"])}</a></p>' for item in paper["related_figures"]
        )
        controls += drawer("More figures", f'<div class="abstract-text">{figures}</div>', "paper-disclosure", "button")
    image_caption = paper["figure_label"] + " · " + paper.get("project_title", title)
    image = figure(paper["image"], "paper-figure", image_caption, paper.get("figure_source", ""))
    return f"""<article class="paper" id="{paper["id"]}" data-year="{year}" data-type="{escape(group)}">
      {image}
      <div class="paper-content">
        <p class="paper-meta">{year} · {escape(paper["kind"])}</p>
        <h3>{link(paper["primary"], title)}</h3>
        <p class="paper-authors">{escape(paper["authors"])}</p>
        <p class="paper-venue">{escape(paper["venue"])}</p>
        <div class="paper-actions">{controls}{citation}</div>
      </div>
    </article>"""


def zoom_icon():
    return """<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">
          <circle cx="10" cy="10" r="6.8"/><path d="m15 15 6 6M7 10h6M10 7v6"/>
        </svg>"""


def license_attributes(asset):
    if not asset.get("license"):
        return ""
    return f' data-license="{escape(asset["license"])}" data-license-url="{escape(asset["license_url"])}"'


def topic_card(area, count):
    key = area["id"]
    paper = next((p for p in BY_AREA[key] if p["id"] == area["cover_paper"]), None)
    if paper is None:
        raise ValueError(f'The cover paper for {key} must be a publication in that topic.')
    asset = area.get("cover_image", paper["image"])
    label = escape(area["label"])
    caption = f'{paper["authors"]} ({paper["year"]}). {paper["title"]}'
    if asset.get("credit"):
        caption += " · " + asset["credit"]
    source = asset.get("figure_url", paper["primary"])
    return f"""<div class="topic-card">
      <a class="topic-link" href="{url("research")}#{key}" aria-label="{label}, {count} publications">
        {img(asset)}
        <span class="topic-name">{label}</span>
        <span class="topic-count">{count} publications <span aria-hidden="true">→</span></span>
      </a>
      <a class="topic-zoom" href="{ROOT}{escape(asset["src"])}" data-zoom
        aria-label="Enlarge figure for {label}" title="Enlarge figure"
        data-caption="{escape(caption)}" data-source="{escape(source)}" data-source-label="View publication"{license_attributes(asset)}>
        {zoom_icon()}
      </a>
    </div>"""


def area_index(on_research_page=False):
    links = []
    for area in LAB["research"]:
        key = area["id"]
        count = len(BY_AREA[key])
        if not on_research_page:
            links.append(topic_card(area, count))
            continue
        links.append(
            f'<a href="#{key}"><span>{escape(area["label"])}</span>'
            f'<span class="topic-count"><span class="count-value">{count}</span><span class="sr-only"> publications</span></span></a>'
        )
    return f'<nav class="topic-index" id="topics" aria-label="Research topics">{"".join(links)}</nav>'


def selected_publications():
    selection = HOME["selection"]
    result = []
    for paper in PUBLICATIONS:
        citations = selection["scholar_citations"].get(paper["id"], 0)
        in_focus = (
            paper["year"] == selection["focus_year"]
            and paper["area"] in selection["focus_areas"]
            and (paper["kind"] == "Journal article" or paper["primary"].startswith("https://arxiv.org/abs/"))
        )
        if citations > selection["citation_threshold"] or in_focus:
            result.append(paper)
    return result


def publication_banner(papers):
    first_paper = HOME["selection"]["first_slide"]
    ordered = sorted(papers, key=lambda paper: paper["id"] != first_paper)
    items = []
    overview = HOME.get("research_overview")
    if overview:
        items.append((url("research"), overview, overview["caption"]))
    areas_figure = HOME.get("research_areas_figure")
    if areas_figure:
        items.append((url("research") + "#topics", areas_figure, areas_figure["caption"]))
    for paper in ordered:
        items.append((f'#{paper["id"]}', paper["image"], paper.get("short_title", paper["title"])))

    slides = []
    for index, (href, image, caption) in enumerate(items):
        hidden = " hidden" if index else ""
        action = "→"
        zoom_attrs = ""
        if image.get("full_size"):
            zoom_attrs = (
                f' data-zoom aria-haspopup="dialog" aria-label="{escape(caption)}. Enlarge illustration."'
                f' data-caption="{escape(caption)}" data-source="{escape(href)}"'
                f' data-source-label="{escape(image["source_label"])}"'
            )
            href = ROOT + image["full_size"]
            action = zoom_icon()
        slides.append(f"""<a class="banner-slide" href="{escape(href)}"{zoom_attrs}{hidden}>
          {img(image, eager=index == 0)}
          <span class="banner-caption">{escape(caption)} <span aria-hidden="true">{action}</span></span>
        </a>""")
    return f"""<section class="publication-banner" aria-roledescription="carousel" aria-label="Featured research">
      <div class="banner-bar">
        <span class="eyebrow">Featured research</span>
        <div class="banner-controls" hidden>
          <span class="banner-counter">1 / {len(slides)}</span>
          <button type="button" data-step="-1" aria-label="Previous slide"><span class="chevron"></span></button>
          <button type="button" class="banner-toggle" aria-label="Pause slideshow"><span></span></button>
          <button type="button" data-step="1" aria-label="Next slide"><span class="chevron"></span></button>
        </div>
      </div>
      <div class="banner-slides" aria-live="off">{"".join(slides)}</div>
    </section>"""


def news_figure(item, eager=False):
    if len({"paper", "person", "image"}.intersection(item)) != 1:
        raise ValueError(f'News item {item["id"]} must specify one paper, person or image.')
    if "paper" in item:
        paper = PAPERS_BY_ID[item["paper"]]
        asset = paper["image"]
        caption = paper["figure_label"] + " · " + asset["alt"]
        return figure(asset, "news-figure", caption, paper.get("figure_source", ""), eager)
    if "person" in item:
        return figure(PEOPLE_BY_ID[item["person"]]["photo"], "news-figure news-portrait", eager=eager)
    return figure(item["image"], "news-figure", eager=eager)


def headline_card(item):
    headline = item["featured"]
    return f"""<article class="news-card">
      {news_figure(item)}
      <span class="eyebrow">{headline["year"]}</span>
      <h3>{link(url("news") + "#" + item["id"], headline["title"])}</h3>
      <p>{escape(headline["venue"])}</p>
    </article>"""


def home_page():
    selected = selected_publications()
    featured = "".join(paper_card(paper) for paper in selected)
    news = "".join(headline_card(item) for item in HOME["news"] if item.get("featured"))
    return f"""<section class="hero">
      <div class="wrap hero-inner">
        <div class="hero-copy">
          <p class="eyebrow">Mechanical Engineering at Santa Clara University</p>
          <h1>Engineering design <span>with geometry and AI</span></h1>
          <p class="lead">The GIFTED Lab develops computational methods to design, simulate, and manufacture engineered systems.</p>
          <div class="action-set">{button(url("research"), "Explore research", True)}{button(url("publications"), "View publications")}</div>
        </div>
        {publication_banner(selected)}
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
    <section class="section section-tint" id="lab-news">
      <div class="wrap">
        {section_head("Lab news", url("news"), "News archive")}
        <div class="news-grid">{news}</div>
      </div>
    </section>
    <section class="section" id="research">
      <div class="wrap">
        {section_head("Research", url("research"), "Browse by topic")}
        {area_index()}
      </div>
    </section>
    <section class="section section-tint" id="selected-publications">
      <div class="wrap">
        {section_head("Selected publications", url("publications"), "All publications")}
        <div class="paper-list">{featured}</div>
      </div>
    </section>
    <section class="join-band">
      <div class="wrap"><div><h2>Join the GIFTED Lab</h2><p>Research opportunities for graduate and undergraduate students.</p></div>
      {button(url("join"), "View openings")}</div>
    </section>"""


def research_page():
    sections = []
    for area in LAB["research"]:
        key = area["id"]
        articles = "".join(paper_card(paper) for paper in BY_AREA[key])
        sections.append(f"""<section class="research-topic" id="{key}" aria-labelledby="{key}-heading">
          <div class="topic-heading">
            <h2 id="{key}-heading">{escape(area["title"])}</h2>
            <a class="text-link" href="#topics">All topics <span aria-hidden="true">↑</span></a>
          </div>
          <p class="topic-summary">{escape(area["summary"])}</p>
          <div class="paper-list">{articles}</div>
        </section>""")
    return f"""{page_heading("Research", LAB["research_intro"])}
    <div class="wrap section" id="project-gallery">
      <div class="research-sidebar">
        <div class="research-controls" hidden>
          <form class="filter-fields" role="search" aria-label="Filter research">
            <label>Search research<input name="query" type="search" placeholder="Topic, author, or keyword"></label>
            <div class="research-status" hidden>
              <span class="meta filter-status" role="status"></span>
              <button class="text-link" type="reset">Clear</button>
            </div>
          </form>
        </div>
        {area_index(on_research_page=True)}
      </div>
      <div class="research-sections">
        <p class="no-results" hidden>No research matches this search.</p>
        {"".join(sections)}
      </div>
    </div>"""


def publications_page():
    by_year = defaultdict(list)
    for paper in PUBLICATIONS:
        by_year[paper["year"]].append(paper)
    years = sorted(by_year, reverse=True)
    groups = []
    for year in years:
        articles = "".join(paper_card(paper) for paper in by_year[year])
        groups.append(f'<section class="paper-group" id="year-{year}"><h2>{year}</h2><div class="paper-list">{articles}</div></section>')
    year_options = "".join(f'<option value="{year}">{year}</option>' for year in years)
    types = sorted({paper["group"] for paper in PUBLICATIONS})
    type_options = "".join(f'<option>{escape(group)}</option>' for group in types)
    heading = page_heading("Publications",
        ["Explore the GIFTED Lab’s research by year, with graphical abstracts, papers, and code."],
        button(SCHOLAR, "Google Scholar"))
    return f"""{heading}
    <div class="section wrap publication-layout">
      <div class="paper-controls" hidden>
        <form class="filter-fields" role="search" aria-label="Filter publications">
          <label>Search publications<input name="query" type="search" placeholder="Title, author, or keyword"></label>
          <label>Year<select name="year"><option value="">All years</option>{year_options}</select></label>
          <label>Type<select name="type"><option value="">All types</option>{type_options}</select></label>
          <button class="button" type="reset">Clear</button>
        </form>
        <p class="meta filter-status" role="status"></p>
      </div>
      <div class="publication-results">
        <p class="no-results" hidden>No publications match these filters.</p>
        {"".join(groups)}
      </div>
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


def software_demo(project, eager=False):
    demo = project["demo"]
    if not (REPO / demo["src"]).is_file() or not demo["alt"].strip():
        raise ValueError(f'Missing demonstration image or description for {project["name"]}')
    caption = " · ".join(filter(None, (project["name"], demo["alt"], demo.get("credit"))))
    return f"""<a class="software-demo" href="{ROOT}{escape(demo["src"])}" data-zoom
            aria-label="Enlarge demonstration for {escape(project["name"])}"
            data-caption="{escape(caption)}" data-source="{escape(demo["source"])}"
            data-source-label="{escape(demo["source_label"])}"{license_attributes(demo)}>
            {img(demo, eager=eager)}
            {zoom_icon()}
          </a>"""


def software_page():
    github = "https://github.com/GIFTEDLab"
    icon = f'<img src="{ROOT}assets/images/github.svg" width="16" height="16" alt="">'
    topics = defaultdict(list)
    seen = set()
    for project in SOFTWARE:
        repo = project["url"]
        slug = repo.removeprefix(github + "/")
        if not slug or "/" in slug or slug.lower() in seen:
            raise ValueError(f"Invalid or duplicate GIFTEDLab repository: {repo}")
        seen.add(slug.lower())
        name = escape(project["name"])
        topic = project["topic"]
        kind = escape(project["type"])
        links = (f'<a class="button" href="{escape(repo)}">{icon}GitHub'
                 f'<span class="sr-only"> repository for {name}</span></a>')
        keywords = [slug, topic]
        if project.get("paper"):
            paper = PAPERS_BY_ID[project["paper"]]
            keywords.extend([paper["title"], paper["authors"]])
            links += button(url("publications") + "#" + paper["id"], "Publication")
        elif project.get("arxiv"):
            keywords.extend([project["arxiv"], project["arxiv_title"]])
            links += button("https://arxiv.org/abs/" + project["arxiv"], "arXiv")
        if project.get("archive"):
            links += button(project["archive"], "Zenodo")
        topics[topic].append(f"""<article class="link-card software-card" id="{escape(slug)}"
            data-topic="{escape(topic)}" data-type="{kind}" data-keywords="{escape(" ".join(keywords))}">
          {software_demo(project, eager=len(seen) <= 3)}
          <p class="eyebrow">{kind}</p>
          <h3>{name}</h3>
          <p class="paper-venue">{escape(project["description"])}</p>
          <div class="paper-actions">{links}</div>
        </article>""")

    groups = "".join(
        f'<section class="software-group"><h2>{escape(topic)}</h2><div class="link-grid">{"".join(cards)}</div></section>'
        for topic, cards in topics.items()
    )
    topic_options = "".join(f"<option>{escape(topic)}</option>" for topic in topics)
    types = dict.fromkeys(project["type"] for project in SOFTWARE)
    type_options = "".join(f"<option>{escape(kind)}</option>" for kind in types)
    header_html = page_heading(
        "Software & code",
        ["Explore the lab’s software, benchmarks and data. Select an image for a closer look and its source."],
        actions=f'<a class="button" href="{github}">{icon}GIFTED Lab on GitHub</a>',
    )
    return f"""{header_html}<div class="section wrap">
      <div class="software-controls" hidden>
        <form class="filter-fields" role="search" aria-label="Filter projects">
          <label>Search projects<input name="query" type="search" placeholder="Project, paper or keyword"></label>
          <label>Research topic<select name="topic"><option value="">All topics</option>{topic_options}</select></label>
          <label>Resource type<select name="type"><option value="">All types</option>{type_options}</select></label>
          <button class="button" type="reset">Clear</button>
          <p class="meta filter-status" role="status"></p>
        </form>
      </div>
      <p class="no-results" hidden>No projects match your search. Try a different keyword or clear the filters.</p>
      {groups}
      <p class="software-source meta">{link(github + "/giftedlab.github.io", "Website source on GitHub")}</p>
    </div>"""


def news_page():
    rows = "".join(
        f"""<li class="news-entry" id="{escape(item["id"])}">
          {news_figure(item, eager=i < 3)}
          <div class="news-text">
            <span class="eyebrow">{escape(item["kind"])}</span>
            <p>{item["html"]}</p>
          </div>
        </li>"""
        for i, item in enumerate(HOME["news"])
    )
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
        root=ROOT, site_url=SITE_URL, title=escape(title), description=escape(description),
        style_version=STYLE_VERSION, layout_version=LAYOUT_VERSION, script_version=SCRIPT_VERSION,
        visitor_script=VISITOR_SCRIPT, visitor_styles=VISITOR_STYLES,
        page_class=slug or "home", canonical=canonical,
        header=header(slug), content=content, footer=footer(),
        visitor_map=VISITOR_MAP if not slug else "",
    ).replace(ROOT, rel)
    normalized = "\n".join(line.rstrip() for line in html.splitlines()) + "\n"
    path.write_text(normalized, encoding="utf-8", newline="\n")


def main():
    pages = [
        ("", "GIFTED Lab at Santa Clara University", "Engineering design with geometry and AI at Santa Clara University.", home_page),
        ("research", "Research", "Browse GIFTED Lab publications by research topic, from language agents and GPU solvers to materials and manufacturing.", research_page),
        ("publications", "Publications", "Papers, graphical abstracts, and code from the GIFTED Lab.", publications_page),
        ("team", "Team", "Meet the GIFTED Lab’s researchers and alumni at Santa Clara University.", team_page),
        ("teaching", "Teaching", "Courses taught by Jun Wang at Santa Clara University, University of Maryland, and University at Buffalo.", teaching_page),
        ("news", "Lab news", "Research, awards, and milestones from the GIFTED Lab.", news_page),
        ("talk", "Talks", "Conference presentations, posters, and invited talks by the GIFTED Lab.", talks_page),
        ("software-and-code", "Software & code", "Find GIFTED Lab software, benchmarks, data and papers on AI in engineering design, GPU solvers, materials and manufacturing.", software_page),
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
