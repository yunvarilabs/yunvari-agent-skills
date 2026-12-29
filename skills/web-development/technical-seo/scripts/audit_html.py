#!/usr/bin/env python3
"""Check the HTML of a page for search and accessibility basics. Standard library only.

  python audit_html.py page.html | https://your-site.example/page

Reads the HTML the server sends; content added later by JavaScript is not seen.
"""
import json
import re
import sys
import urllib.request
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tags, self.stack, self.ids, self.labels = [], [], [], set()

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        node = {"tag": tag, "a": a, "text": "", "in": [n["tag"] for n in self.stack]}
        self.tags.append(node)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        name = a.get("alt") if tag == "img" else a.get("aria-label")
        for n in self.stack if name else []:
            n["text"] += name
        if tag not in VOID:
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        for n in self.stack:
            n["text"] += data


def audit(html):
    p = Page()
    p.feed(html)
    E, W = [], []

    def all_(t):
        return [n for n in p.tags if n["tag"] == t]

    def meta(k, v):
        return [n["a"].get("content", "").strip() for n in all_("meta") if n["a"].get(k, "").lower() == v]
    title = [" ".join(n["text"].split()) for n in all_("title") if "svg" not in n["in"]]
    if not title or not title[0]:
        E.append("no <title>")
    elif not 15 <= len(title[0]) <= 65:
        W.append(f"title has {len(title[0])} characters (about 15-60 is shown in full)")
    d = meta("name", "description")
    if not d or not d[0]:
        W.append("no meta description")
    elif not 50 <= len(d[0]) <= 165:
        W.append(f"meta description has {len(d[0])} characters (about 50-160)")
    html_tag = all_("html")
    if not html_tag or not html_tag[0]["a"].get("lang"):
        E.append("<html> has no lang attribute")
    view = meta("name", "viewport")
    if not view:
        E.append("no viewport meta tag: the page will not adapt to phones")
    elif re.search(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(\.0)?\b", view[0]):
        E.append("the viewport tag blocks zooming")
    if any("noindex" in x.lower() for x in meta("name", "robots")):
        W.append("robots says noindex: the page will not appear in search")
    can = [n["a"].get("href", "") for n in all_("link") if "canonical" in n["a"].get("rel", "").lower().split()]
    if len(can) != 1:
        W.append(f"{len(can)} canonical links (one is expected)")
    elif not can[0].startswith("http"):
        W.append("the canonical link is not absolute")
    heads = [(int(n["tag"][1]), " ".join(n["text"].split())) for n in p.tags if re.fullmatch("h[1-6]", n["tag"])]
    h1 = sum(x[0] == 1 for x in heads)
    if h1 != 1:
        W.append(f"{h1} h1 headings (one is expected)")
    for a, b in zip(heads, heads[1:]):
        if b[0] > a[0] + 1:
            W.append(f"heading level jumps from h{a[0]} to h{b[0]}: '{b[1][:40]}'")
    no_alt = [n["a"].get("src", "")[:60] for n in all_("img") if "alt" not in n["a"]]
    if no_alt:
        E.append(f"{len(no_alt)} image(s) without alt: {no_alt[:3]}")
    no_size = [n for n in all_("img") if not (n["a"].get("width") and n["a"].get("height")) and "aspect-ratio" not in n["a"].get("style", "")]
    if no_size:
        W.append(f"{len(no_size)} image(s) without width and height: the layout may jump")
    for n in p.tags:
        a = n["a"]
        if n["tag"] in ("input", "select", "textarea") and a.get("type") not in ("hidden", "submit", "button", "reset", "image"):
            if not (a.get("id") in p.labels or "label" in n["in"] or a.get("aria-label") or a.get("aria-labelledby") or a.get("title")):
                E.append(f"form field without a label: {a.get('name') or a.get('id') or n['tag']}")
        if n["tag"] in ("a", "button") and (n["tag"] == "button" or a.get("href")) and not (n["text"].strip() or a.get("aria-label") or a.get("aria-labelledby") or a.get("title")):
            E.append(f"<{n['tag']}> without a readable name: {a.get('href', a.get('class', ''))[:60]}")
    dup = sorted({i for i in p.ids if p.ids.count(i) > 1})
    if dup:
        E.append(f"duplicate id: {', '.join(dup[:5])}")
    for n in all_("script"):
        if n["a"].get("type") == "application/ld+json":
            try:
                json.loads(n["text"])
            except ValueError as e:
                E.append(f"structured data is not valid JSON: {e}")
    if not meta("property", "og:title"):
        W.append("no og:title: shared links get a plain preview")
    return E, W


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0 if len(sys.argv) == 2 else 2
    src = sys.argv[1]
    try:
        if src.startswith(("http://", "https://")):
            r = urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "audit-html/1.0"}), timeout=20)
            html = r.read(10_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
        else:
            html = open(src, encoding="utf-8-sig", errors="replace").read()
    except OSError as e:
        sys.exit(f"ERROR: {src} could not be read: {e}")
    E, W = audit(html)
    for x in E:
        print("ERROR  ", x)
    for x in W:
        print("WARNING", x)
    print(f"{len(E)} error(s), {len(W)} warning(s)")
    return 1 if E else 0


if __name__ == "__main__":
    sys.exit(main())
