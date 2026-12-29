---
name: technical-seo
description: "Checks and improves how search engines read a website - titles, descriptions, canonical, indexing, sitemaps, structured data, redirects and multi-language pages - with an HTML audit script. Use when pages are not found in search, before launching or moving a site, or for an SEO check."
license: MIT
compatibility: "Requires Python 3.9+."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python"
---

# Technical SEO

```
python scripts/audit_html.py https://example.com/page
```
It reads the HTML the server sends. If content is missing there, search engines may see it late or not at all: render it on the server.

## Order of work
1. **Can it be indexed?** Status 200, not blocked in `robots.txt`, no `noindex`, canonical points to itself. `robots.txt` blocks crawling, it does not remove a page from the index.
2. **One address per content.** One host, HTTPS, one slash style, 301 to the final target without chains. Parameters and filters do not create endless pages.
3. **Findable.** Every important page is linked from another page with a meaningful link text. The sitemap contains only indexable canonical pages with a true `lastmod`.
4. **Understandable.** Own title and description per page, one clear `h1`, content that answers the search intent in the first paragraph, `alt` texts.
5. **Structured data** as JSON-LD that matches the visible content; check with the Rich Results Test. No invented ratings.
6. **Languages.** `hreflang` in both directions with `x-default`, a separate address per language, no automatic redirect by IP address.
7. **Speed and phones**: `web-performance`.

## Moving a site
List all old addresses (sitemap, server log, Search Console), map each to its best new page, 301, keep them for at least a year, change internal links, watch 404 errors afterwards.

## Honesty
Search volume, ranking and traffic only from real sources. No hidden text, doorway pages, bought links, or pages made only for search engines. Nobody can promise a position. Changes need weeks to show an effect.

Report per finding: address, problem, evidence, fix, priority.
