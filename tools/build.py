#!/usr/bin/env python3
"""Build the zan site from the sources in this repository.

Usage:
    python3 tools/build.py [--codes PATH/TO/code.rs]

Inputs:
    docs/*.md, docs/nav.toml    the documentation, in Markdown
    pages/*.html                the home, why, roadmap and 404 pages
    tools/errors.json           the error codes. --codes refreshes it from
                                crates/zan-errors/src/code.rs of zan
    tools/math-cache.json       LaTeX to MathML. New formulas go through
                                tools/tex2mathml.mjs (needs `npm ci` in tools/)

Output goes to site/. The script uses the Python standard library only.
"""

import html
import json
import pathlib
import re
import subprocess
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PAGES = ROOT / "pages"
SITE = ROOT / "site"
TOOLS = ROOT / "tools"
BASE = "https://zan.tamnd.com"
REPO = "https://github.com/tamnd/zan-site"

# Error codes ---------------------------------------------------------------

ENTRY = re.compile(
    r"((?:[ \t]*///[^\n]*\n)+)[ \t]*(\w+)\s*=\s*\(\"(\d{4})\",\s*(Error|Warning),\s*\"((?:[^\"\\]|\\.)*)\"\),"
)
FAMILIES = {
    1: ("Z01xx", "Network"),
    2: ("Z02xx", "Builds"),
    3: ("Z03xx", "Projects and manifests"),
    4: ("Z04xx", "Dependency resolution"),
    5: ("Z05xx", "Toolchains and the store"),
    6: ("Z06xx", "Editors and pools"),
    9: ("Z09xx", "Internal"),
}


def parse_codes(src):
    codes = []
    for m in ENTRY.finditer(src):
        doc = " ".join(l.strip()[3:].strip() for l in m.group(1).strip().splitlines())
        codes.append(
            {
                "code": "Z" + m.group(3),
                "level": m.group(4).lower(),
                "summary": m.group(5),
                "doc": doc,
            }
        )
    return codes


# Inline Markdown -----------------------------------------------------------

MATH: dict = {}  # key -> MathML, filled by load_math()
MATH_USED: set = set()


def math_key(tex, display):
    return ("D:" if display else "I:") + tex.strip()


def render_math(tex, display):
    key = math_key(tex, display)
    MATH_USED.add(key)
    if key in MATH:
        return MATH[key]
    return f'<code class="tex">{html.escape(tex)}</code>'


INLINE_MATH = re.compile(r"(?<![\\$\w])\$(?=[^\s$])(.+?)(?<=[^\s\\])\$(?![\w$])")
BADGE = re.compile(r"\[\[(available|planned|library)(?: ([^\]]+))?\]\]")


def badge(kind, when=None):
    if kind == "available":
        return '<span class="badge available">Available on main</span>'
    if kind == "library":
        return '<span class="badge library">Library only</span>'
    return f'<span class="badge planned">Planned for {html.escape(when or "later")}</span>'


def inline(text):
    """Render inline Markdown: code, math, links, bold, italic, badges."""
    slots = []

    def keep(s):
        slots.append(s)
        return f"\x00{len(slots) - 1}\x00"

    text = re.sub(r"(`+)(.+?)\1", lambda m: keep(f"<code>{html.escape(m.group(2).strip())}</code>"), text)
    text = INLINE_MATH.sub(lambda m: keep(render_math(m.group(1), False)), text)
    text = BADGE.sub(lambda m: keep(badge(m.group(1), m.group(2))), text)
    text = re.sub(r"<(https?://[^>\s]+)>", lambda m: keep(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'), text)
    text = html.escape(text, quote=False)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", text)
    text = text.replace("\\$", "$")
    while "\x00" in text:
        text = re.sub(r"\x00(\d+)\x00", lambda m: slots[int(m.group(1))], text)
    return text


def plain(text):
    """Inline Markdown as plain text, for titles and the search index."""
    text = re.sub(r"\[\[[^\]]+\]\]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[`*]", "", text)
    text = INLINE_MATH.sub(lambda m: m.group(1), text)
    return text.strip()


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", plain(text).lower()).strip("-")
    return s or "section"


# Block Markdown ------------------------------------------------------------

HIGHLIGHT_COMMENT = {"toml": "#", "sh": "#", "bash": "#", "yaml": "#", "lean": "--", "ps1": "#"}


def code_block(lang, title, lines):
    attrs = f' data-lang="{html.escape(lang)}"' if lang else ""
    head = f'<div class="code-title">{html.escape(title)}</div>' if title else ""
    out = []
    if lang == "console":
        for line in lines:
            if line.startswith("$ ") or line == "$":
                cmd = html.escape(line[2:])
                out.append(f'<span class="line cmd"><span class="prompt" aria-hidden="true">$ </span>{cmd}</span>')
            elif line.startswith("# "):
                out.append(f'<span class="line note">{html.escape(line)}</span>')
            else:
                out.append(f'<span class="line out">{html.escape(line)}</span>')
        body = "\n".join(out)
    else:
        mark = HIGHLIGHT_COMMENT.get(lang)
        for line in lines:
            esc = html.escape(line)
            if mark and line.lstrip().startswith(mark):
                esc = f'<span class="c">{esc}</span>'
            out.append(esc)
        body = "\n".join(out)
    cls = "code console" if lang == "console" else "code"
    return f'<div class="{cls}"{attrs}>{head}<pre><code>{body}</code></pre></div>'


BLOCK_HTML = re.compile(r"^<(div|p|table|figure|details|section|aside|ul|ol|svg|dl|!--)\b")
ADMONITIONS = {"NOTE": "Note", "TIP": "Tip", "WARNING": "Warning", "IMPORTANT": "Important"}


class Doc:
    """The rendered page: HTML and the headings for the outline."""

    def __init__(self):
        self.headings = []  # (level, id, text)
        self.ids = set()

    def heading_id(self, text, explicit=None):
        base = explicit or slug(text)
        hid, n = base, 2
        while hid in self.ids:
            hid, n = f"{base}-{n}", n + 1
        self.ids.add(hid)
        return hid


def blocks(lines, doc):
    out = []
    i = 0
    n = len(lines)

    def is_start(line):
        s = line.lstrip()
        return (
            s.startswith("```")
            or s.startswith("$$")
            or re.match(r"#{1,4} ", s)
            or s.startswith(">")
            or re.match(r"([-*]|\d+\.) ", s)
            or (s.startswith("|") and s.endswith("|"))
        )

    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^```(\w*)(?:\s+title=\"([^\"]*)\")?\s*$", s)
        if m:
            j = i + 1
            body = []
            while j < n and lines[j].strip() != "```":
                body.append(lines[j])
                j += 1
            out.append(code_block(m.group(1), m.group(2), body))
            i = j + 1
            continue
        if s.startswith("$$"):
            if s.endswith("$$") and len(s) > 4:
                tex = s[2:-2]
                i += 1
            else:
                j = i + 1
                body = []
                while j < n and lines[j].strip() != "$$":
                    body.append(lines[j])
                    j += 1
                tex = "\n".join(body)
                i = j + 1
            out.append(f'<div class="math-display">{render_math(tex, True)}</div>')
            continue
        m = re.match(r"^(#{1,4}) (.+?)(?:\s+\{#([\w-]+)\})?$", s)
        if m:
            level = len(m.group(1))
            text = m.group(2)
            hid = doc.heading_id(text, m.group(3))
            if level in (2, 3):
                doc.headings.append((level, hid, plain(text)))
            out.append(
                f'<h{level} id="{hid}">{inline(text)}'
                f'<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a></h{level}>'
            )
            i += 1
            continue
        if s.startswith(">"):
            body = []
            while i < n and lines[i].strip().startswith(">"):
                body.append(re.sub(r"^\s*> ?", "", lines[i]))
                i += 1
            am = re.match(r"^\[!(\w+)\]\s*$", body[0].strip()) if body else None
            if am and am.group(1) in ADMONITIONS:
                kind = am.group(1)
                inner = "\n".join(blocks(body[1:], doc))
                out.append(
                    f'<div class="callout {kind.lower()}"><p class="callout-title">{ADMONITIONS[kind]}</p>{inner}</div>'
                )
            else:
                out.append("<blockquote>" + "\n".join(blocks(body, doc)) + "</blockquote>")
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?[\s:|-]+\|?$", lines[i + 1].strip()):
            def cells(row):
                row = row.strip().strip("|")
                return [c.strip() for c in re.split(r"(?<!\\)\|", row)]

            head = cells(lines[i])
            aligns = []
            for c in cells(lines[i + 1]):
                aligns.append("right" if c.endswith(":") and not c.startswith(":") else "")
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1

            def td(tag, c, k):
                a = f' class="r"' if k < len(aligns) and aligns[k] == "right" else ""
                return f"<{tag}{a}>{inline(c.replace(chr(92) + '|', '|'))}</{tag}>"

            t = ["<div class=\"table-wrap\"><table><thead><tr>"]
            t += [td("th", c, k) for k, c in enumerate(head)]
            t.append("</tr></thead><tbody>")
            for r in rows:
                t.append("<tr>" + "".join(td("td", c, k) for k, c in enumerate(r)) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        m = re.match(r"^(\s*)([-*]|\d+\.) ", line)
        if m:
            ordered = m.group(2)[0].isdigit()
            indent = len(m.group(1))
            items = []
            while i < n:
                lm = re.match(r"^(\s*)([-*]|\d+\.) (.*)$", lines[i])
                if lm and len(lm.group(1)) == indent and (lm.group(2)[0].isdigit()) == ordered:
                    item = [lm.group(3)]
                    width = indent + len(lm.group(2)) + 1
                    i += 1
                    while i < n:
                        l = lines[i]
                        if not l.strip():
                            # a blank line ends the item unless the next line is indented
                            if i + 1 < n and lines[i + 1].startswith(" " * width) and lines[i + 1].strip():
                                item.append("")
                                i += 1
                                continue
                            break
                        if l.startswith(" " * width):
                            item.append(l[width:])
                            i += 1
                        elif not is_start(l) and not re.match(r"^\s*([-*]|\d+\.) ", l):
                            item.append(l.strip())
                            i += 1
                        else:
                            break
                    items.append(item)
                    if i < n and not lines[i].strip():
                        if i + 1 < n and re.match(r"^\s{%d}([-*]|\d+\.) " % indent, lines[i + 1]):
                            i += 1
                            continue
                    continue
                break
            tag = "ol" if ordered else "ul"
            parts = []
            for item in items:
                sub = blocks(item, doc)
                if len(sub) == 1 and sub[0].startswith("<p>"):
                    parts.append(f"<li>{sub[0][3:-4]}</li>")
                else:
                    parts.append("<li>" + "\n".join(sub) + "</li>")
            out.append(f"<{tag}>" + "".join(parts) + f"</{tag}>")
            continue
        if BLOCK_HTML.match(s):
            body = []
            while i < n and lines[i].strip():
                body.append(lines[i])
                i += 1
            out.append("\n".join(body))
            continue
        para = []
        while i < n and lines[i].strip() and (not para or not is_start(lines[i])):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return out


def front_matter(text):
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        for line in text[4:end].splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[end + 5 :]
    return meta, text


# Math ----------------------------------------------------------------------

CACHE = TOOLS / "math-cache.json"


def load_math():
    if CACHE.exists():
        MATH.update(json.loads(CACHE.read_text()))


def collect_math(texts):
    """Find formulas without a cached rendering and render them with temml."""
    found = set()
    for t in texts:
        t = re.sub(r"```.*?```", "", t, flags=re.S)
        t = re.sub(r"(`+).+?\1", "", t)
        for m in re.finditer(r"^\s*\$\$\n(.*?)\n\s*\$\$\s*$", t, flags=re.S | re.M):
            found.add(math_key(m.group(1), True))
        for m in re.finditer(r"^\s*\$\$(.+)\$\$\s*$", t, flags=re.M):
            found.add(math_key(m.group(1), True))
        t = re.sub(r"^\s*\$\$.*?\$\$\s*$", "", t, flags=re.S | re.M)
        for m in INLINE_MATH.finditer(t):
            found.add(math_key(m.group(1), False))
    missing = sorted(k for k in found if k not in MATH)
    if missing:
        req = [{"key": k, "tex": k[2:], "display": k.startswith("D:")} for k in missing]
        try:
            res = subprocess.run(
                ["node", str(TOOLS / "tex2mathml.mjs")],
                input=json.dumps(req),
                capture_output=True,
                text=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as e:
            sys.exit(f"tex2mathml failed. Run `npm ci` in tools/ first.\n{getattr(e, 'stderr', e)}")
        MATH.update(json.loads(res.stdout))


def save_math():
    used = {k: MATH[k] for k in sorted(MATH_USED) if k in MATH}
    CACHE.write_text(json.dumps(used, indent=1, ensure_ascii=False) + "\n")


# Templates -----------------------------------------------------------------

MARK = (
    '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><rect class="mark-bg" width="32" height="32" rx="5"/>'
    '<path class="mark-z" d="M7.5 9.5H21M11 22.5h13.5"/><path class="mark-d" d="M20.5 6.5H27L7.5 26.5H5z"/></svg>'
)

GITHUB = (
    '<svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 '
    "2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52"
    "-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15"
    "-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 "
    "2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 "
    '0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
)


def head(title, desc, path, extra=""):
    full = title if title == "zan" else f"{title} · zan"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#14161a" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="zan">
<meta property="og:title" content="{html.escape(full)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/jetbrains-mono-wght.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">{extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def math_link(content):
    return '\n<link rel="stylesheet" href="/math.css">' if "<math" in content else ""


def header(active, search=False):
    def link(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'

    box = ""
    if search:
        box = (
            '<div class="search" role="search"><input id="search" type="search" placeholder="Search the docs" '
            'aria-label="Search the docs" autocomplete="off" spellcheck="false"><kbd aria-hidden="true">/</kbd>'
            '<div id="search-results" class="search-results" hidden></div></div>'
        )
    return f"""<header class="site-header">
  <div class="bar">
    <a class="brand" href="/" aria-label="zan home">{MARK}<span>zan</span></a>
    {box}
    <nav class="top" aria-label="Site">
      {link("/docs/", "Docs", "docs")}
      {link("/why", "Why", "why")}
      {link("/roadmap", "Roadmap", "roadmap")}
      <a class="gh" href="https://github.com/tamnd/zan" aria-label="zan on GitHub">{GITHUB}</a>
    </nav>
  </div>
</header>
"""


FOOT = """<footer class="site-footer">
  <div class="bar">
    <p>zan is free software under the Apache 2.0 or MIT license. It is not an official Lean FRO project.</p>
    <p><a href="https://github.com/tamnd/zan">Source</a> · <a href="https://github.com/tamnd/zan/releases">Releases</a> · <a href="https://github.com/tamnd/zan/blob/main/CHANGELOG.md">Changelog</a> · <a href="/llms.txt">llms.txt</a></p>
  </div>
</footer>
</body>
</html>
"""


# Docs ----------------------------------------------------------------------


class Page:
    def __init__(self, src, url, out, meta, body):
        self.src = src
        self.url = url
        self.out = out
        self.meta = meta
        self.body = body
        self.title = meta.get("title", "")
        self.nav_title = meta.get("nav", self.title)
        self.section = ""


def url_for(rel):
    """docs/guides/pin.md -> /docs/guides/pin, docs/index.md -> /docs/."""
    stem = rel.with_suffix("").as_posix()
    if stem == "index":
        return "/docs/"
    if stem.endswith("/index"):
        return "/docs/" + stem[: -len("index")]
    return "/docs/" + stem


def out_for(url):
    if url.endswith("/"):
        return SITE / url.lstrip("/") / "index.html"
    return SITE / (url.lstrip("/") + ".html")


def status_line(meta):
    st = meta.get("status", "")
    if not st:
        return ""
    kind, _, when = st.partition(" ")
    tips = {
        "available": "This works in a build of the main branch. It is not in a release yet.",
        "planned": "This page describes work that is not done yet. The commands on it do not work yet.",
        "library": "The code is in a zan library. No command uses it yet.",
    }
    return f'<p class="status">{badge(kind, when)} <span class="status-note">{tips.get(kind, "")}</span></p>'


def sidebar(sections, current):
    parts = []
    for title, pages in sections:
        items = []
        for p in pages:
            cur = ' aria-current="page"' if p.url == current else ""
            tag = ' <span class="tag">planned</span>' if p.meta.get("status", "").startswith("planned") else ""
            items.append(f'<li><a href="{p.url}"{cur}>{html.escape(p.nav_title)}{tag}</a></li>')
        parts.append(f'<p class="nav-title">{html.escape(title)}</p><ul>{"".join(items)}</ul>')
    return "".join(parts)


def toc(headings):
    if len(headings) < 2:
        return ""
    items = "".join(
        f'<li class="l{level}"><a href="#{hid}">{html.escape(text)}</a></li>' for level, hid, text in headings
    )
    return f'<aside class="toc" aria-label="On this page"><p class="nav-title">On this page</p><ul>{items}</ul></aside>'


def docs_page(page, sections, prev, nxt, content, headings, edit=True):
    nav = sidebar(sections, page.url)
    pager = ""
    if prev or nxt:
        a = f'<a class="prev" href="{prev.url}"><span>Previous</span>{html.escape(prev.nav_title)}</a>' if prev else "<span></span>"
        b = f'<a class="next" href="{nxt.url}"><span>Next</span>{html.escape(nxt.nav_title)}</a>' if nxt else "<span></span>"
        pager = f'<nav class="pager" aria-label="Previous and next">{a}{b}</nav>'
    editlink = ""
    if edit and page.src:
        editlink = f'<p class="edit"><a href="{REPO}/blob/main/{page.src}">Edit this page on GitHub</a></p>'
    crumb = f'<p class="crumb">{html.escape(page.section)}</p>' if page.section else ""
    desc = page.meta.get("description", "")
    return (
        head(page.title, desc, page.url, math_link(content) + '\n<script src="/docs.js" defer></script>')
        + header("docs", search=True)
        + f"""<div class="docs">
  <nav class="sidebar" aria-label="Docs">{nav}</nav>
  <details class="docs-menu"><summary>Menu</summary><nav aria-label="Docs">{nav}</nav></details>
  <main id="main" class="doc">
    <article>
      {crumb}
      <h1>{inline(page.title)}</h1>
      {status_line(page.meta)}
      {content}
      {pager}
      {editlink}
    </article>
  </main>
  {toc(headings)}
</div>
"""
        + FOOT
    )


def load_docs():
    nav = tomllib.loads((DOCS / "nav.toml").read_text())
    sections = []
    order = []
    for sec in nav["section"]:
        pages = []
        for name in sec["pages"]:
            rel = pathlib.Path(name + ".md")
            text = (DOCS / rel).read_text()
            meta, body = front_matter(text)
            url = url_for(rel)
            p = Page(f"docs/{rel.as_posix()}", url, out_for(url), meta, body)
            p.section = sec["title"] if name != "index" else ""
            pages.append(p)
            order.append(p)
        sections.append((sec["title"], pages))
    # every Markdown file must be in the nav
    listed = {p.src for p in order}
    for f in DOCS.rglob("*.md"):
        rel = f"docs/{f.relative_to(DOCS).as_posix()}"
        if rel not in listed:
            sys.exit(f"{rel} is not in docs/nav.toml")
    return sections, order


# Error pages ---------------------------------------------------------------


def code_inline(text):
    parts = text.split("`")
    return "".join(f"<code>{html.escape(p)}</code>" if i % 2 else html.escape(p) for i, p in enumerate(parts))


def error_pages(codes, sections, errors_index):
    out = {}
    groups = {}
    for c in codes:
        groups.setdefault(int(c["code"][1:3]), []).append(c)
    rows = []
    headings = []
    for fam in sorted(groups):
        prefix, title = FAMILIES.get(fam, (f"Z{fam:02d}xx", "Other"))
        hid = f"z{fam:02d}xx"
        headings.append((2, hid, f"{prefix} {title}"))
        rows.append(f'<h2 id="{hid}">{prefix} · {title}<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a></h2>')
        rows.append('<div class="table-wrap"><table class="codes"><thead><tr><th>Code</th><th>Level</th><th>Summary</th></tr></thead><tbody>')
        for c in groups[fam]:
            rows.append(
                f'<tr><td><a href="/docs/errors/{c["code"]}"><code>{c["code"]}</code></a></td>'
                f'<td><span class="lvl {c["level"]}">{c["level"]}</span></td><td>{code_inline(c["summary"])}</td></tr>'
            )
        rows.append("</tbody></table></div>")
    intro = (
        "<p>Each error and warning that zan prints has a code. The first two digits give the family. "
        "zan never reuses or renumbers a code.</p>"
        "<p>To read the summary of a code in the terminal, run <code>zan help</code> with the code:</p>"
        + code_block(
            "console",
            None,
            [
                "$ zan help Z0501",
                "Z0501: The toolchain name is not known",
                "",
                "Level: error",
                "More information: https://zan.tamnd.com/docs/errors/Z0501",
            ],
        )
        + "<p>Short links also work: <code>/e/Z0501</code> goes to the page for Z0501. "
        "This list comes from the code registry in the zan source. Many codes belong to commands that are not done yet.</p>"
    )
    out[errors_index.out] = docs_page(
        errors_index, sections, errors_index.prev, errors_index.next, intro + "\n".join(rows), headings, edit=False
    )
    for c in codes:
        fam = int(c["code"][1:3])
        prefix, ftitle = FAMILIES.get(fam, (f"Z{fam:02d}xx", "Other"))
        p = Page(None, f"/docs/errors/{c['code']}", SITE / "docs" / "errors" / f"{c['code']}.html",
                 {"title": c["code"], "description": c["summary"]}, "")
        p.section = "Error codes"
        p.nav_title = c["code"]
        body = f"""<p class="lede">{code_inline(c["summary"])}</p>
<div class="table-wrap"><table class="facts"><tbody>
<tr><th scope="row">Level</th><td><span class="lvl {c["level"]}">{c["level"]}</span></td></tr>
<tr><th scope="row">Family</th><td><a href="/docs/errors/#z{fam:02d}xx">{prefix} · {ftitle}</a></td></tr>
<tr><th scope="row">Meaning</th><td>{code_inline(c["doc"])}</td></tr>
</tbody></table></div>
<p>To see this summary in the terminal, run <code>zan help {c["code"]}</code>.</p>
<p class="muted">This page has the summary from the code registry. A full page with causes and fixes is planned for 1.0. If you saw this code and need help, <a href="https://github.com/tamnd/zan/issues">open an issue</a>.</p>"""
        p.url_for_nav = errors_index.url
        page_html = docs_page(p, sections, None, None, body, [], edit=False)
        page_html = page_html.replace(f'<a href="{errors_index.url}">', f'<a href="{errors_index.url}" aria-current="page">', 1)
        out[p.out] = page_html
    return out


# Plain pages ---------------------------------------------------------------


def plain_page(path):
    meta, body = front_matter(path.read_text())
    body = re.sub(r"\{\{tex: (.+?)\}\}", lambda m: render_math(m.group(1), False), body)
    body = re.sub(r"\{\{texd: (.+?)\}\}", lambda m: f'<div class="math-display">{render_math(m.group(1), True)}</div>', body)
    url = meta["path"]
    return (
        head(meta["title"], meta.get("description", ""), url, math_link(body))
        + header(meta.get("active", ""))
        + f'<main id="main" class="{meta.get("class", "page")}">\n{body}\n</main>\n'
        + FOOT
    )


# Search, llms.txt, sitemap -------------------------------------------------


def search_entries(page, content):
    """One entry for each section of a page."""
    entries = []
    parts = re.split(r'(<h[23] id="[^"]+">.*?</h[23]>)', content)
    title, anchor = page.title, ""
    text = []

    def flush():
        t = re.sub(r"<[^>]+>", " ", " ".join(text))
        t = html.unescape(re.sub(r"\s+", " ", t)).strip()
        entries.append({"p": plain(page.title), "h": title if anchor else "", "u": page.url + (f"#{anchor}" if anchor else ""), "t": t[:400]})

    for part in parts:
        m = re.match(r'<h[23] id="([^"]+)">(.*?)<a class="anchor"', part)
        if m:
            flush()
            anchor = m.group(1)
            head = re.sub(r'<span class="badge[^"]*">.*?</span>', "", m.group(2))
            title = html.unescape(re.sub(r"<[^>]+>", "", head)).strip()
            text = []
        else:
            text.append(part)
    flush()
    return entries


def main():
    args = sys.argv[1:]
    errors_json = TOOLS / "errors.json"
    if args[:1] == ["--codes"] and len(args) == 2:
        codes = parse_codes(pathlib.Path(args[1]).read_text())
        if not codes:
            sys.exit("found no codes")
        errors_json.write_text(json.dumps(codes, indent=1) + "\n")
        print(f"Read {len(codes)} codes into {errors_json.relative_to(ROOT)}")
    elif args:
        sys.exit(__doc__)
    codes = json.loads(errors_json.read_text())

    sections, order = load_docs()
    load_math()
    collect_math([p.body for p in order] + [f.read_text() for f in PAGES.glob("*.html")])

    errors_index = next(p for p in order if p.url == "/docs/errors/")
    for k, p in enumerate(order):
        p.prev = order[k - 1] if k > 0 else None
        p.next = order[k + 1] if k + 1 < len(order) else None

    outputs = {}
    search = []
    for p in order:
        if p is errors_index:
            continue
        doc = Doc()
        content = "\n".join(blocks(p.body.splitlines(), doc))
        outputs[p.out] = docs_page(p, sections, p.prev, p.next, content, doc.headings)
        outputs[p.out.with_suffix(".md")] = f"# {plain(p.title)}\n\n" + p.body.lstrip()
        search += search_entries(p, content)
    outputs.update(error_pages(codes, sections, errors_index))
    for c in codes:
        search.append({"p": c["code"], "h": "", "u": f"/docs/errors/{c['code']}", "t": c["summary"]})

    plain_pages = []
    for f in sorted(PAGES.glob("*.html")):
        meta, _ = front_matter(f.read_text())
        name = "index.html" if meta["path"] == "/" else meta["path"].strip("/") + ".html"
        outputs[SITE / name] = plain_page(f)
        if meta.get("sitemap", "yes") != "no":
            plain_pages.append(meta)

    # remove generated docs that no longer have a source
    for old in (SITE / "docs").rglob("*"):
        if old.is_file() and old.suffix in (".html", ".md") and old not in outputs:
            old.unlink()
    for path, text in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    (SITE / "search.json").write_text(json.dumps(search, ensure_ascii=False, separators=(",", ":")) + "\n")

    urls = [m["path"] for m in plain_pages] + [p.url for p in order] + [f"/docs/errors/{c['code']}" for c in codes]
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls)
        + "</urlset>\n"
    )

    llms = [
        "# zan",
        "",
        "> zan is a Lean 4 toolchain manager and package manager, written in Rust. It replaces elan and, in time, Lake's",
        "> command line. It is in early development. The commands on the main branch install, pin and select toolchains,",
        "> proxy lean, lake, leanc and leanchecker, and answer the elan calls of editors. The latest release, v0.0.2, has",
        "> none of this yet. Each docs page says",
        "> if its content is available on main or planned. Each docs page also exists as Markdown: add .md to its URL.",
        "",
        "## Pages",
        "",
    ]
    for m in plain_pages:
        llms.append(f"- [{m['title']}]({BASE}{m['path']}): {m.get('description', '')}")
    for title, pages in sections:
        llms += ["", f"## {title}", ""]
        for p in pages:
            md = p.url + ("index.md" if p.url.endswith("/") else ".md")
            if p is errors_index:
                md = p.url
            st = p.meta.get("status", "")
            kind, _, when = st.partition(" ")
            label = {"available": "available on main", "planned": "planned", "library": "library only"}.get(kind, kind)
            tag = f" ({label}{' for ' + when if when else ''})" if st else ""
            llms.append(f"- [{plain(p.title)}]({BASE}{md}){tag}: {p.meta.get('description', '')}")
    llms += [
        "",
        "## Source",
        "",
        "- [Repository](https://github.com/tamnd/zan): source code, issues and milestones",
        "- [Plan for 0.1](https://github.com/tamnd/zan/issues/1)",
        "- [Changelog](https://github.com/tamnd/zan/blob/main/CHANGELOG.md)",
        "",
    ]
    (SITE / "llms.txt").write_text("\n".join(llms))

    save_math()
    missing = [k for k in MATH_USED if k not in MATH]
    if missing:
        sys.exit(f"no MathML for: {missing}")
    print(f"Wrote {len(outputs)} files, {len(search)} search entries, {len(MATH_USED)} formulas")


if __name__ == "__main__":
    main()
