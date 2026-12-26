from html import escape
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist"
URL = os.getenv("PORTFOLIO_URL", "https://chiqichen.github.io").rstrip("/")

def read(name):
    return json.loads((ROOT / "content" / (name + ".json")).read_text())

profile = read("profile")
projects = read("projects")
papers = read("publications")

def e(value):
    return escape(str(value), quote=True)

def link(label, href, classes=""):
    download = " download" if href.endswith("/qi-chen-cv.pdf") else ""
    return f'<a class="{e(classes)}" href="{e(href)}"{download}>{e(label)}</a>'

def links(items):
    if not items:
        return ""
    return '<div class="links">' + "".join(link(label, url) for label, url in items.items()) + "</div>"

def write(path, body, title, description, active="", depth=0):
    prefix = "../" * depth
    relative = path.removesuffix("index.html")
    canonical = URL + "/" + relative
    navigation = [
        ("Home", "index.html"), ("Research & Projects", "projects/index.html"),
        ("Publications", "publications/index.html"), ("About", "index.html#about"),
        ("Contact", "index.html#contact")
    ]
    nav = "".join(
        f'<a href="{prefix}{target}"' + (' aria-current="page"' if label == active else '')
        + f'>{e(label)}</a>' for label, target in navigation
    )
    full_title = f"{title} | Qi Chen"
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(full_title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="theme-color" content="#f7f9f8">
  <link rel="canonical" href="{e(canonical)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{e(full_title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{e(canonical)}">
  <meta property="og:image" content="{e(URL)}/assets/social.jpg">
  <meta property="og:image:alt" content="Qi Chen’s research portfolio with a published nasopharyngeal MRI figure">
  <link rel="icon" href="{prefix}assets/favicon.png" type="image/png">
  <link rel="stylesheet" href="{prefix}assets/site.css">
  <script src="{prefix}assets/site.js" defer></script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="top"><div class="wrap mast"><a class="brand" href="{prefix}index.html"><span aria-hidden="true">QC</span> Qi Chen</a><nav aria-label="Main navigation">{nav}</nav></div></header>
  <main id="main">{body}</main>
  <footer class="foot"><div class="wrap foot-row"><span>Qi Chen · Chicago, IL</span>{link("GitHub",profile["github"])}{link("LinkedIn",profile["linkedin"])}</div></footer>
</body>
</html>
"""
    output = OUTPUT / path
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html)

def research_figure(project, prefix):
    if not project.get("image"):
        return ""
    return f'<figure class="project-figure"><a href="{prefix}assets/{e(project["image"])}" class="figure-link"><img src="{prefix}assets/{e(project["image"])}" alt="{e(project["alt"])}"></a><figcaption>{e(project["caption"])} · Select image to enlarge</figcaption></figure>'

def cards(items, path, asset_prefix):
    rendered = []
    for project in items:
        href = path + project["id"] + "/index.html"
        thumb = ""
        if project.get("image"):
            thumb = f'<a class="card-figure" href="{href}" tabindex="-1" aria-hidden="true"><img src="{asset_prefix}assets/{e(project["image"])}" alt="" loading="lazy"></a>'
        tags = " · ".join(project["tags"])
        references = {
            label: url for label, url in project["links"].items()
            if label in {"Author team’s GitHub", "Author team’s GitHub toolkit", "My GitHub repository", "Paper", "Publication record"}
        }
        rendered.append(f"""<article class="work-card" data-categories="{e('|'.join(project['categories']))}">
          {thumb}<div class="card-copy"><p class="small-label">{e(project['status'])}</p>
          <h3>{link(project["title"], href)}</h3><p>{e(project["summary"])}</p>
          <p class="finding">{e(project["finding"])}</p><p class="tags">{e(tags)}</p>{links(references)}</div>
        </article>""")
    return "".join(rendered)

def definition_groups(groups):
    return '<dl class="definition-grid">' + "".join(f'<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>' for a,b in groups) + "</dl>"

def build():
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    shutil.copytree(ROOT / "assets", OUTPUT / "assets", dirs_exist_ok=True)
    (OUTPUT / ".nojekyll").touch()
    featured = [p for p in projects if p.get("featured")]
    timeline = "".join(f'<li><p class="small-label">{e(year)}</p><h3>{e(role)}</h3><p class="institution">{e(org)}</p><p>{e(detail)}</p></li>'
                       for role,org,year,detail in profile["timeline"])
    education = "".join(f'<li><h3>{e(role)}</h3><p class="institution">{e(org)}</p><p>{e(year)}</p></li>'
                        for role,org,year in profile["education"])
    contact = links({"LinkedIn":profile["linkedin"],"GitHub":profile["github"]})
    body = f"""
<section class="hero"><div class="wrap hero-grid">
  <div class="intro"><p class="small-label">Chicago, Illinois</p><h1>Qi Chen</h1>
  <p class="role">Clinical Researcher<br><span>Medical Imaging &amp; Healthcare AI</span></p>
  <p class="lead">{e(profile['intro'])}</p>
  <div class="actions">{link("View research", "#research", "button primary")}{link("Explore projects","projects/index.html","button")}{link("Download CV","assets/qi-chen-cv.pdf","button")}</div>
  {links({"GitHub":profile["github"],"LinkedIn":profile["linkedin"],"Contact":"#contact"})}
  </div>
  <figure class="hero-figure"><a href="assets/npc-published.webp" class="figure-link"><img src="assets/npc-published.webp" alt="{e(next(p for p in projects if p['id'] == 'npc-mri-dataset')['alt'])}" width="1350" height="722"></a>
  <figcaption><span>Multimodal MRI and tumor annotation</span>{link("Scientific Data · Figure 1","https://doi.org/10.1038/s41597-025-05815-x")}</figcaption></figure>
</div></section>
<section id="research" class="wrap section"><div class="section-head"><h2>Selected Research</h2>{link("All research & projects","projects/index.html")}</div><div class="work-grid">{cards(featured,"projects/","")}</div></section>
<section id="about" class="band section"><div class="wrap"><h2>About</h2><p class="lead about-lead">Clinical radiology taught me to start with how an image, a measurement, or a report will be used. I bring that perspective to interdisciplinary research in imaging and cognitive health, and to graduate work in health informatics.</p><div class="two"><div><h3 class="subhead">Professional experience</h3><ol class="timeline">{timeline}</ol></div><div><h3 class="subhead">Education</h3><ol class="timeline">{education}</ol></div></div></div></section>
<section id="clinical" class="section wrap"><h2>Clinical Expertise</h2><p class="section-note">Clinical radiology training and practice in China.</p>{definition_groups(profile["clinical"])}</section>
<section id="skills" class="section band"><div class="wrap"><h2>Technical &amp; Research Skills</h2>{definition_groups(profile["skills"])}</div></section>
<section id="contact" class="section wrap"><h2>CV &amp; Contact</h2><p class="section-note">Chicago, IL · Connect with me on LinkedIn.</p><div class="actions">{link("Download academic CV","assets/qi-chen-cv.pdf","button primary")}</div>{contact}</section>"""
    write("index.html", body, "Clinical Researcher in Medical Imaging & Healthcare AI", profile["intro"], "Home")

    categories = ["Medical Imaging","Machine Learning & Deep Learning","Clinical AI","Healthcare Analytics","Digital Health & Informatics"]
    buttons = "".join(f'<button type="button" data-filter="{e(category)}" aria-pressed="{str(category == "All").lower()}">{e(category)}</button>' for category in ["All",*categories])
    main_projects = [p for p in projects if not p.get("secondary")]
    other_projects = [p for p in projects if p.get("secondary")]
    body = f"""<div class="wrap section"><div class="page-heading"><h1>Research &amp; Projects</h1><p class="lead">Medical imaging research, clinical AI evaluation, and health data analysis.</p></div>
    <div class="filters" role="group" aria-label="Filter projects by topic" hidden>{buttons}</div>
    <p class="sr-only" role="status" id="project-count"></p>
    <section class="project-group"><h2>Selected Projects</h2><div class="work-grid">{cards(main_projects,"","../")}</div></section>
    <section class="project-group"><h2>Additional Work</h2><div class="work-grid">{cards(other_projects,"","../")}</div></section>
    <p id="empty-state" hidden>No projects in this category.</p></div>"""
    write("projects/index.html", body, "Research & Projects", "Selected research projects in medical imaging, clinical AI, and healthcare analytics.", "Research & Projects", 1)

    for project in projects:
        details = [
            ("Research question","question"),("Data and methods","data"),("Technical workflow","workflow"),
            ("Results","results"),("Clinical or research significance","significance"),
            ("Limitations","limitations"),("My contributions","contribution"),("Reproducibility","reproduce")
        ]
        sections = "".join(f'<section><h2>{e(label)}</h2><p>{e(project[key])}</p></section>' for label,key in details)
        body = f"""<article class="wrap section detail">
        <p class="back">{link("All research & projects","../index.html")}</p>
        <div class="page-heading"><p class="small-label">{e(project['status'])}</p><h1>{e(project['title'])}</h1><p class="lead">{e(project['summary'])}</p><p class="tags">{e(' · '.join(project['tags']))}</p>{links(project['links'])}</div>
        {research_figure(project,"../../")}
        <p class="result-strip">{e(project['finding'])}</p>
        <div class="detail-grid">{sections}</div></article>"""
        write(f"projects/{project['id']}/index.html", body, project["title"], project["summary"], depth=2)

    entries = []
    for pub in papers:
        authors = ", ".join("<strong>Qi Chen</strong>" if name == "Qi Chen" else e(name) for name in pub["authors"])
        doi = pub["doi"]
        references = dict(pub["links"])
        if doi and pub.get("doi_link",True):
            references["DOI"] = "https://doi.org/" + doi
        doi_line = f'<p class="tags">DOI {e(doi)}</p>' if doi else ""
        entries.append(f"""<article class="paper"><p class="small-label">{e(pub['year'])} · {e(pub['role'])}</p>
        <div><h3>{e(pub['title'])}</h3><p>{authors}</p><p class="institution">{e(pub['venue'])}</p>{doi_line}{links(references)}</div></article>""")
    body = f"""<div class="wrap section"><div class="page-heading"><h1>Publications</h1></div><section><h2>Published Work</h2><div class="papers">{"".join(entries)}</div></section>
      <section class="ongoing"><h2>Ongoing Research</h2><p>Multilingual acoustic feature evaluation for dementia research.</p>{link("View research overview","../projects/multilingual-dementia/index.html")}</section></div>"""
    write("publications/index.html", body, "Publications", "Peer-reviewed medical imaging and cognitive health research by Qi Chen.", "Publications", 1)
    pages = ["", "projects/", "publications/", *(f"projects/{p['id']}/" for p in projects)]
    sitemap = "".join(f"<url><loc>{e(URL)}/{e(path)}</loc></url>" for path in pages)
    (OUTPUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sitemap}</urlset>')
    (OUTPUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")

if __name__ == "__main__":
    build()
