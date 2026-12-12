#!/usr/bin/env python3
"""Build the static site into _site/.

    python build.py            build once
    python build.py --serve    build, then serve _site/ on http://localhost:8000

All content lives in content/*.yml. Templates are in templates/, CSS/JS/fonts/
images in static/. The build checks the data first and stops with a clear
message if something is missing, so a broken entry never reaches the live site.
"""

from __future__ import annotations

import datetime as dt
import html
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote_plus

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"

PUB_TYPES = {
    "journal": "Journal articles",
    "chapter": "Book chapters",
    "conference": "Conference papers",
    "magazine": "Magazine articles",
}
SELF_NAMES = ("B. Li", "李博达")


# ----------------------------------------------------------------- data
def load(name: str):
    path = CONTENT / f"{name}.yml"
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


class DataError(Exception):
    pass


def check(data: dict) -> None:
    """Fail early on entries that would render badly."""
    problems: list[str] = []
    seen: set[str] = set()

    for i, p in enumerate(data["publications"], 1):
        where = f"publications.yml entry {i} ({p.get('title', '?')[:50]})"
        for key in ("type", "year", "title", "authors", "venue"):
            if not p.get(key):
                problems.append(f"{where}: missing '{key}'")
        if p.get("type") not in PUB_TYPES:
            problems.append(f"{where}: type must be one of {', '.join(PUB_TYPES)}")
        if not isinstance(p.get("year"), int):
            problems.append(f"{where}: year must be a number like 2025")
        if p.get("selected") and not p.get("context"):
            problems.append(f"{where}: selected items need a one-line 'context'")
        key = re.sub(r"\W+", "", str(p.get("title", "")).lower())
        if key in seen:
            problems.append(f"{where}: duplicate title")
        seen.add(key)
        if not any(n in str(p.get("authors", "")) for n in SELF_NAMES):
            problems.append(f"{where}: authors do not include 'B. Li' or '李博达'")

    for i, p in enumerate(data["patents"], 1):
        where = f"patents.yml entry {i} ({p.get('title', '?')[:50]})"
        for key in ("year", "title", "inventors", "office", "status"):
            if not p.get(key):
                problems.append(f"{where}: missing '{key}'")
        if p.get("status") not in ("granted", "application"):
            problems.append(f"{where}: status must be 'granted' or 'application'")
        if not (p.get("number") or p.get("ref")):
            problems.append(f"{where}: needs 'number' or 'ref'")
        if p.get("selected") and not p.get("context"):
            problems.append(f"{where}: selected items need a one-line 'context'")

    if problems:
        raise DataError("\n  - " + "\n  - ".join(problems))


# ----------------------------------------------------------------- filters
def mark_self(text: str) -> Markup:
    """Escape an author list and set Boda's name in bold."""
    out = html.escape(text)
    for name in SELF_NAMES:
        out = re.sub(rf"(?<![\w.]){re.escape(html.escape(name))}(?!\w)", f"<strong>{html.escape(name)}</strong>", out)
    return Markup(out)


def pub_links(p: dict) -> list[dict]:
    links = []
    if p.get("doi"):
        links.append({"label": "DOI", "url": f"https://doi.org/{p['doi']}"})
    if p.get("url"):
        links.append({"label": "Read", "url": p["url"]})
    if p.get("arxiv"):
        links.append({"label": "arXiv", "url": f"https://arxiv.org/abs/{p['arxiv']}"})
    if not links:
        query = p.get("title_zh") or p["title"]
        links.append({"label": "Find on Scholar", "url": f"https://scholar.google.com/scholar?q=%22{quote_plus(query)}%22"})
    return links


def patent_link(p: dict) -> str | None:
    if p.get("number"):
        return f"https://patents.google.com/patent/{p['number']}/en"
    return None


def search_text(*parts) -> str:
    return " ".join(str(x) for x in parts if x).lower()


# ----------------------------------------------------------------- build
def build() -> None:
    data = {name: load(name) for name in ("profile", "publications", "patents", "activities")}
    check(data)

    pubs = sorted(data["publications"], key=lambda p: (-p["year"], p["title"]))
    pub_groups = [
        {"key": key, "label": label, "items": [p for p in pubs if p["type"] == key]}
        for key, label in PUB_TYPES.items()
    ]
    pub_groups = [g for g in pub_groups if g["items"]]
    patents = sorted(data["patents"], key=lambda p: (-p["year"], p["title"]))

    selected = [
        {"kind": "Article" if p["type"] == "magazine" else "Book chapter" if p["type"] == "chapter" else "Paper",
         "year": p["year"], "title": p["title"], "venue": p["venue"], "context": p["context"],
         "url": pub_links(p)[0]["url"]}
        for p in pubs if p.get("selected")
    ] + [
        {"kind": "Patent application" if p["status"] == "application" else "Patent",
         "year": p["year"], "title": p["title"], "venue": p.get("number") or p.get("ref"),
         "context": p["context"], "url": patent_link(p)}
        for p in patents if p.get("selected")
    ]
    selected.sort(key=lambda s: -s["year"])

    profile = data["profile"]
    site_url = profile["site"]["url"].rstrip("/")
    today = dt.date.today()
    ctx = {
        "p": profile,
        "a": data["activities"],
        "pub_groups": pub_groups,
        "patents": patents,
        "selected": selected,
        "counts": {
            "publications": len(pubs),
            "patents": len(patents),
            "granted": sum(1 for x in patents if x["status"] == "granted"),
            "first_author": sum(1 for x in pubs if any(x["authors"].startswith(n) for n in SELF_NAMES)),
        },
        "updated": today.strftime("%B %Y"),
        "year": today.year,
        "site_url": site_url,
    }

    env = Environment(
        loader=FileSystemLoader(ROOT / "templates"),
        autoescape=select_autoescape(["html", "xml"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["self"] = mark_self
    env.globals.update(pub_links=pub_links, patent_link=patent_link, search_text=search_text)

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT / "assets")

    pages = [
        # (output path, template, relative root, canonical path)
        ("index.html", "index.html", "", "/"),
        ("archive/index.html", "archive.html", "../", "/archive/"),
        ("404.html", "404.html", "/", "/404.html"),
    ]
    for out_path, template, root, path in pages:
        target = OUT / out_path
        target.parent.mkdir(parents=True, exist_ok=True)
        rendered = env.get_template(template).render(**ctx, root=root, canonical=site_url + path, page=template)
        target.write_text(rendered, encoding="utf-8")

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{site_url}{p}</loc><lastmod>{today.isoformat()}</lastmod></url>\n" for p in ("/", "/archive/"))
        + "</urlset>\n",
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if profile["site"].get("domain"):
        (OUT / "CNAME").write_text(profile["site"]["domain"] + "\n", encoding="utf-8")

    check_output()

    c = ctx["counts"]
    print(f"Built _site/ — {c['publications']} publications, {c['patents']} patents, {len(selected)} selected items.")


BANNED_LINK = re.compile(r'href="[^"]*(\.pdf\b|drive\.google\.com|docs\.google\.com)[^"]*"', re.I)
BANNED_TEXT = re.compile(r">[^<]*\b(CV|curriculum vitae|r[ée]sum[ée])\b[^<]*<", re.I)


def check_output() -> None:
    """The site itself is the CV: no PDFs, no CV/résumé downloads, no Google Drive files."""
    problems = []
    for f in OUT.rglob("*"):
        if f.suffix.lower() in (".pdf", ".doc", ".docx"):
            problems.append(f"{f.relative_to(OUT)}: document files are not published on this site")
        if f.suffix == ".html":
            text = f.read_text(encoding="utf-8")
            for m in BANNED_LINK.finditer(text):
                problems.append(f"{f.relative_to(OUT)}: link to a PDF or Drive file ({m.group(0)[:80]})")
            for m in BANNED_TEXT.finditer(text):
                problems.append(f"{f.relative_to(OUT)}: mentions a CV/résumé ({m.group(0)[:80]})")
    if problems:
        shutil.rmtree(OUT)
        raise DataError("\n  - " + "\n  - ".join(problems))


def serve() -> None:
    import functools
    import http.server

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler) as httpd:
        print("Serving on http://localhost:8000  (Ctrl+C to stop)")
        httpd.serve_forever()


if __name__ == "__main__":
    try:
        build()
    except DataError as err:
        sys.exit(f"Content problem, nothing was built:{err}")
    if "--serve" in sys.argv:
        serve()
