# Boda Li, personal website

A two-page static site: a business-facing home page and a full archive of
publications, patents, talks and service. It is built by a small Python script
and published to GitHub Pages by a GitHub Actions workflow on every push.

## How it is organised

```
content/            all text and data: edit these, nothing else, for routine updates
  profile.yml         home page: role, focus areas, experience, about, contact
  publications.yml    every publication (journal, chapter, conference, magazine)
  patents.yml         patents and published applications
  activities.yml      talks, memberships, reviewing, education, awards, earlier research
templates/          page layout (Jinja2): base, home, archive, 404, SLD symbols
static/             css, js, self-hosted fonts, images (copied to _site/assets/)
build.py            checks content, renders templates into _site/
.github/workflows/  builds and deploys to GitHub Pages
```

## Update the site

1. Edit a file in `content/`. Each file starts with a comment that lists the fields.
2. Check locally (optional):
   ```
   pip install -r requirements.txt
   python build.py --serve     # then open http://localhost:8000
   ```
   `build.py` stops with a clear message if an entry is missing a field,
   has a wrong type, is a duplicate, or does not list "B. Li" as an author.
3. Commit and push to `main`. The workflow rebuilds and redeploys in about a minute.

Typical changes:

| Change | Where |
|---|---|
| New paper | add an entry to `content/publications.yml` |
| Paper on the home page | add `selected: true` and a one-line `context` |
| New patent | add an entry to `content/patents.yml` (published numbers only) |
| New role | add to the top of `experience` in `content/profile.yml`, set `current: true`, remove it from the old one |
| New talk, membership, review venue | `content/activities.yml` |
| New photo | replace the files in `static/img/` (keep the names, or change `person.portrait` / `person.photo`) |

## First deployment

The site lives in the repository `BodaLI/BodaLI.github.io` and is served at https://bodali.github.io.
If it ever has to be set up again:

1. Create a public repository named `<github-username>.github.io` and push this folder to `main`.
2. In the repository: Settings > Pages > Build and deployment > Source: **GitHub Actions**.
3. Set `site.url` in `content/profile.yml` to `https://<github-username>.github.io`
   (used for canonical links, the sitemap and link previews).

Custom domain (optional): set `site.domain` in `content/profile.yml`, then add the domain under
Settings > Pages and create the DNS records GitHub shows there.

## Design notes

- The visual idea is a single-line diagram: the copper busbar on the home page feeds the four
  focus areas. It turns vertical on tablets and phones.
- Colours follow IEC conductor colours: copper for the bus, neutral blue for links, a light
  cabinet grey for the paper.
- Fonts: Barlow Condensed (headings, labels) and Literata (text), both SIL Open Font License,
  self-hosted in `static/fonts/`. Nothing loads from Google or other third-party servers, and
  the site sets no cookies, so no cookie banner is needed.
- The busbar animation runs once when it scrolls into view and is skipped for visitors who
  prefer reduced motion.
- The archive has a keyword filter and prints cleanly.

## What stays off this site

Only information that is already public goes here: the LinkedIn profile, Google Scholar,
ABB's own publications, and granted or published patents. Internal project names, customers,
unpublished patent applications, papers under review, internal metrics and contact details
(including any email address) stay out. There are no PDF or CV downloads: the pages themselves are
the up-to-date record, and the build stops if a PDF, CV or Google Drive link appears. See `CLAUDE.md`.
