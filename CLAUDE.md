# Instructions for AI agents maintaining this site

This is Boda Li's public, business-facing personal website. Read `README.md` for the structure.

## Rules

1. Routine updates change only `content/*.yml`. Touch `templates/`, `static/` or `build.py`
   only when the owner asks for a design or feature change.
2. Public information only. Allowed sources: his LinkedIn profile, Google Scholar
   (user=LKUmbO8AAAAJ), ABB's public pages and publications, granted or published patents,
   and anything he explicitly asks to add. Never add:
   - internal ABB project names or code names, customer names, business unit acronyms,
     internal metrics (number of invention disclosures, reports, budgets);
   - unpublished patent applications or papers that are submitted or under review;
   - phone number, home address, any email address (work or private), salary or HR details;
   - anything about other people beyond their name as a co-author or inventor.
   When unsure, leave it out and ask.
3. No PDFs, no CV or résumé links, no Google Drive files. The site itself is kept current
   instead; `build.py` refuses to build if any of these appear.
4. Never invent facts: no guessed DOIs, page numbers, dates, citation counts or co-authors.
   An entry without a DOI or URL automatically gets a "Find on Scholar" link.
5. Keep the copy plain and specific, in sentence case, with no hype words. Keep the existing
   spelling (modelling, optimization).
6. After any change run `python build.py`. It must finish with "Built _site/ …". Fix any
   content problem it reports instead of weakening the checks.
7. To preview: `python build.py --serve` and open http://localhost:8000.
8. Commit with a short message describing the content change, then push to `main`;
   GitHub Actions deploys automatically.

## Field reference

- publications.yml: `type` (journal | chapter | conference | magazine), `year` (number),
  `title`, `authors` (Boda as "B. Li", or 李博达 for Chinese entries), `venue`; optional
  `details`, `doi`, `url`, `arxiv`, `lang: zh` + `title_zh`, `selected: true` + `context`.
- patents.yml: `year`, `title`, `inventors`, `office`, `status` (granted | application),
  `number` (publication number, gets a Google Patents link) or `ref` (plain text);
  optional `title_zh`, `selected` + `context`.
- activities.yml and profile.yml: follow the existing entries.
