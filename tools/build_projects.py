"""Build the static portfolio project index and detail pages from the catalog."""

from html import escape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"
SITE = "https://theakshaydev.space"
GROUPS = ("Websites", "Applications", "Networking & labs")


def link(label, href, classes="", external=False):
    relation = ' target="_blank" rel="noopener noreferrer"' if external else ""
    css = f' class="{classes}"' if classes else ""
    return f'<a href="{escape(href)}"{css}{relation}>{escape(label)}</a>'


def chips(values):
    return '<ul class="chips" aria-label="Technologies">' + "".join(
        f"<li>{escape(value)}</li>" for value in values
    ) + "</ul>"


def shell(title, description, url, main, image=None, detail=False):
    image = SITE + (image or "/assets/akshay-profile-portrait.jpg")
    page_type = "article" if detail else "website"
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#081320">
  <title>{escape(title)} | Akshay Kumar</title>
  <meta name="description" content="{escape(description)}">
  <link rel="canonical" href="{SITE}{url}">
  <meta property="og:type" content="{page_type}">
  <meta property="og:title" content="{escape(title)} | Akshay Kumar">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:url" content="{SITE}{url}">
  <meta property="og:image" content="{escape(image)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="/assets/projects.css">
  <script src="/assets/projects.js" defer></script>
</head>
<body>
  <a class="skip" href="#main-content">Skip to content</a>
  <header class="site-header">
    <div class="wrap topbar">
      <a href="/" class="brand">Akshay Kumar</a>
      <nav aria-label="Main navigation">
        <a href="/#about">About</a>
        <a href="/projects/" aria-current="{'location' if detail else 'page'}">Projects</a>
        <a href="/#contact">Contact</a>
      </nav>
    </div>
  </header>
  <main id="main-content" class="wrap">
{main}
  </main>
  <footer class="site-footer"><div class="wrap footer-inner">
    <a href="/">Akshay Kumar · Portfolio</a>
    <a href="/#contact">Contact</a>
  </div></footer>
</body>
</html>
"""
    return "\n".join(line.rstrip() for line in html.splitlines()) + "\n"


def cover(project):
    gallery = project["gallery"]
    return next((frame for frame in gallery if frame.get("cover")), gallery[0] if gallery else None)


def project_card(project):
    url = f"/projects/{project['slug']}/"
    frame = cover(project)
    img = (
        f'<img src="{escape(frame["src"])}" alt="" loading="lazy" decoding="async">'
        if frame else ""
    )
    text = " ".join([project["title"], project["category"], project["summary"], *project["stack"]])
    return f"""      <article class="project-card" data-project-card data-group="{escape(project["group"])}" data-search="{escape(text)}">
        <a class="card-link" href="{url}">
          {f'<div class="card-image">{img}</div>' if img else ''}
          <div class="card-content">
            <p class="eyebrow">{escape(project["category"])}</p>
            <h2>{escape(project["title"])}</h2>
            <p>{escape(project["summary"])}</p>
            <span class="card-action" aria-hidden="true">View project <span>↗</span></span>
          </div>
        </a>
      </article>"""


def index_page(projects):
    buttons = '\n'.join(
        f'<button type="button" data-filter="{escape(group)}" aria-pressed="{str(group == "All").lower()}">{escape(group)}</button>'
        for group in ("All", *GROUPS)
    )
    cards = '\n'.join(project_card(project) for project in projects)
    return f"""    <section class="catalog-heading">
      <h1>Projects</h1>
      <p class="lead">Client websites, business applications and networking projects. Explore what I built, how it works and what I tested.</p>
    </section>
    <div class="catalog-tools" data-catalog-tools hidden>
      <div class="filters" aria-label="Filter by project category">{buttons}</div>
      <label class="search">Search projects <input aria-label="Search projects" type="search" autocomplete="off" data-search-input></label>
    </div>
    <p class="results" aria-live="polite" data-results>{len(projects)} projects</p>
    <p class="no-results" data-no-results hidden>No projects match. Try a different search or category.</p>
    <div class="catalog-grid">
{cards}
    </div>"""


def gallery(project):
    figures = []
    for frame in project["gallery"]:
        alt = escape(frame["alt"])
        src = escape(frame["src"])
        caption = escape(frame["caption"])
        figures.append(f"""        <figure class="shot">
          <a href="{src}" data-gallery-image data-caption="{caption}">
            <img src="{src}" alt="{alt}" loading="lazy" decoding="async">
          </a>
          <figcaption>{caption}</figcaption>
        </figure>""")
    if not figures:
        return ""
    joined_figures = "\n".join(figures)
    return f"""    <section class="detail-section" id="screenshots">
      <h2>Project gallery</h2>
      <div class="gallery-grid">
{joined_figures}
      </div>
    </section>
    <dialog class="photo-dialog" data-gallery-dialog aria-labelledby="photo-title">
      <div class="photo-toolbar">
        <h2 id="photo-title">Project image</h2>
        <button type="button" data-gallery-close aria-label="Close image">Close</button>
      </div>
      <img alt="">
      <div class="photo-footer">
        <button type="button" data-gallery-prev aria-label="Previous image">←</button>
        <p data-gallery-caption aria-live="polite"></p>
        <button type="button" data-gallery-next aria-label="Next image">→</button>
      </div>
    </dialog>"""


def detail_page(project, others):
    frame = cover(project)
    cover_img = (
        f'<figure class="product-shot"><img src="{escape(frame["src"])}" '
        f'alt="{escape(frame["alt"])}" fetchpriority="high" decoding="async"></figure>'
        if frame else ""
    )
    actions = " ".join(
        link(action["label"] + (" ↗" if action["url"].startswith("https:") else " →"),
             action["url"], "button primary" if action.get("primary") else "button",
             external=action["url"].startswith("https:"))
        for action in project["links"]
    )
    stats = "".join(f'<div><dt>{escape(label)}</dt><dd>{escape(value)}</dd></div>'
                    for value, label in project.get("stats", []))
    stats_markup = f'<dl class="stats">{stats}</dl>' if stats else ""
    extra = []
    for section in project.get("sections", []):
        items = "".join(f"<div><h3>{escape(title)}</h3><p>{escape(body)}</p></div>"
                        for title, body in section["items"])
        extra.append(f'<section class="detail-section"><h2>{escape(section["title"])}</h2>'
                     f'<div class="feature-grid">{items}</div></section>')
    if project.get("verification"):
        extra.append(f'<section class="detail-section"><h2>What I tested</h2>'
                     f'<p>{escape(project["verification"])}</p></section>')
    extra_markup = "\n    ".join(extra)
    related = " ".join(link(record["title"] + " ↗", f"/projects/{record['slug']}/", "button")
                       for record in others)
    return f"""    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/projects/">← All projects</a></nav>
    <section class="project-hero{' has-cover' if frame else ''}">
      <div class="hero-content">
        <p class="eyebrow">{escape(project["category"])}</p>
        <h1>{escape(project["title"])}</h1>
        <p class="lead">{escape(project["summary"])}</p>
        {chips(project["stack"])}
        {'<div class="actions">' + actions + '</div>' if actions else ''}
      </div>
      {cover_img}
    </section>
    {stats_markup}
    <section class="detail-section">
      <h2>Overview</h2>
      <div class="feature-grid">
        <div><h3>The problem</h3><p>{escape(project["problem"])}</p></div>
        <div><h3>My contribution</h3><p>{escape(project["contribution"])}</p></div>
      </div>
    </section>
{gallery(project)}
    {extra_markup}
    <section class="detail-section related">
      <h2>Related projects</h2>
      <div class="actions">{related}</div>
    </section>"""


def main():
    projects = json.loads((PROJECTS / "catalog.json").read_text(encoding="utf-8"))
    slugs = [p["slug"] for p in projects]
    if len(slugs) != len(set(slugs)) or any(not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) for slug in slugs):
        raise ValueError("Project slugs must be unique and URL safe.")
    for project in projects:
        if project["group"] not in GROUPS:
            raise ValueError(f"Unknown category for {project['slug']}.")
        for frame in project["gallery"]:
            if not frame["src"].startswith("/assets/") or not (ROOT / frame["src"].lstrip("/")).is_file():
                raise ValueError(f"Missing gallery image {frame['src']}")
    index = shell("Projects", "Explore Akshay Kumar's business applications, client websites and networking projects.", "/projects/", index_page(projects))
    (PROJECTS / "index.html").write_text(index, encoding="utf-8", newline="\n")
    for project in projects:
        directory = PROJECTS / project["slug"]
        directory.mkdir(exist_ok=True)
        related = [p for p in projects if p["group"] == project["group"] and p != project][:3]
        frame = cover(project)
        html = shell(project["title"], project["summary"], f"/projects/{project['slug']}/",
                     detail_page(project, related), frame.get("src") if frame else None, detail=True)
        (directory / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"Built the project listing and {len(projects)} detail pages.")


if __name__ == "__main__":
    main()
