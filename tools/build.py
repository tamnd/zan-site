#!/usr/bin/env python3
"""Build the zan site from the sources in this repository.

Usage:
    python3 tools/build.py [--codes PATH/TO/code.rs]

Inputs:
    docs/*.md, docs/nav.toml    the documentation, in Markdown
    pages/*.html                the home, why, roadmap and 404 pages
    tools/reference.json        the commands and options of zan. Write it with
                                `zan-dev reference --out FILE` of zan
    tools/errors.json           the error codes. --codes refreshes it from
                                crates/zan-errors/src/code.rs of zan
    tools/math-cache.json       LaTeX to MathML. New formulas go through
                                tools/tex2mathml.mjs (needs `npm ci` in tools/)

Output goes to site/. The script uses the Python standard library only.
"""

import html
import json
import math
import os
import pathlib
import re
import statistics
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
# The release of zan that the docs describe. Docs and pages write {{version}}
# for it, so a new release changes only this line.
VERSION = "0.6.0"


def with_version(text):
    return text.replace("{{version}}", VERSION)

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
def inline(text):
    """Render inline Markdown: code, math, links, bold, italic."""
    slots = []

    def keep(s):
        slots.append(s)
        return f"\x00{len(slots) - 1}\x00"

    text = re.sub(r"(`+)(.+?)\1", lambda m: keep(f"<code>{html.escape(m.group(2).strip())}</code>"), text)
    text = INLINE_MATH.sub(lambda m: keep(render_math(m.group(1), False)), text)
    text = re.sub(r"<(https?://[^>\s]+)>", lambda m: keep(f'<a href="{html.escape(m.group(1))}">{html.escape(m.group(1))}</a>'), text)
    text = html.escape(text, quote=False).replace("&lt;br&gt;", "<br>")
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

# The wordmark: the letters Z, a turned A and N, in one colour and one stroke.
MARK = (
    '<svg class="wordmark" viewBox="0 0 70 24" aria-hidden="true">'
    '<path d="M2 3.2H17L3 20.8H18M24 3L34 20.5L44 3M28 10H40M51 21.5V4L67 20V2.5"/></svg>'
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
<meta name="theme-color" content="#ffffff">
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
<link rel="preload" href="/fonts/source-sans-3-roman.woff2" as="font" type="font/woff2" crossorigin>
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
    <a class="brand" href="/" aria-label="zan home">{MARK}</a>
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


FOOT = f"""<footer class="site-footer">
  <div class="bar">
    <p>zan is free and open source. It is not an official Lean project.</p>
    <p><a href="https://github.com/tamnd/zan">Source</a> · <a href="https://github.com/tamnd/zan/releases/tag/v{VERSION}">Release {VERSION}</a> · <a href="https://github.com/tamnd/zan/issues">Report a problem</a></p>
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


def sidebar(sections, current):
    parts = []
    for title, pages in sections:
        items = []
        for p in pages:
            cur = ' aria-current="page"' if p.url == current else ""
            items.append(f'<li><a href="{p.url}"{cur}>{html.escape(p.nav_title)}</a></li>')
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
    desc = page.meta.get("description", "")
    return (
        head(page.title, desc, page.url, math_link(content) + '\n<script src="/docs.js" defer></script>')
        + header("docs", search=True)
        + f"""<div class="docs">
  <nav class="sidebar" aria-label="Docs">{nav}</nav>
  <details class="docs-menu"><summary>Menu</summary><nav aria-label="Docs">{nav}</nav></details>
  <main id="main" class="doc">
    <article>
      <h1>{inline(page.title)}</h1>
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


def cell(text):
    """Text for a cell of a Markdown table."""
    return re.sub(r"\s+", " ", text or "").strip().replace("|", "\\|")


def option_rows(options):
    rows = ["", "| Option | What it does |", "| --- | --- |"]
    for o in options:
        values = " ".join(f"<{v}>" for v in o["values"])
        if values and o["value_optional"]:
            values = f"[{values}]"
        name = ", ".join(o["names"]) + (f" {values}" if values else "") if o["names"] else values
        text = cell(o["help"])
        text += "" if text.endswith((".", ":", "?")) else "."
        if any(c["help"] for c in o["choices"]):
            text += "".join(f"<br>`{c['name']}`: {cell(c['help']).rstrip('.')}." for c in o["choices"])
        elif o["choices"]:
            text += " Choices: " + ", ".join(f"`{c['name']}`" for c in o["choices"]) + "."
        more = []
        if o["default"]:
            more.append(f"Default: `{cell(o['default'])}`.")
        if o["env"]:
            more.append(f"You can also set `{o['env']}`.")
        if more:
            text += ("<br>" if "<br>" in text else " ") + " ".join(more)
        rows.append(f"| `{cell(name)}` | {text} |")
    return rows + [""]


def reference():
    """tools/reference.json, which must be from the release in the docs."""
    data = json.loads((TOOLS / "reference.json").read_text())
    if data["version"] != VERSION:
        sys.exit(f"tools/reference.json is from zan {data['version']}, and the docs are for {VERSION}")
    return data


# The guide that tells more about a variable.
VARIABLE_GUIDES = {
    "ZAN_ALLOW_BUILD": ("below", "#allow-build"),
    "ZAN_BUILD_ENGINE": ("The build engine", "/docs/guides/build-engine"),
    "ZAN_BUILD_GATE": ("below", "#allow-build"),
    "ZAN_FROZEN": ("Sync a project", "/docs/guides/sync#in-ci"),
    "ZAN_LINK_MODE": ("Free disk space", "/docs/guides/disk-space#share-mathlib-between-projects"),
    "ZAN_LOCKED": ("Sync a project", "/docs/guides/sync#in-ci"),
    "ZAN_MEM": ("The build engine", "/docs/guides/build-engine"),
    "ZAN_MIRROR": ("Use a mirror", "/docs/guides/mirror"),
    "ZAN_NO_SYNC": ("below", "#zan-no-sync"),
    "ZAN_OFFLINE": ("A computer with no network", "/docs/guides/offline"),
    "ZAN_SHARED_PACKAGES": ("Containers and shared computers", "/docs/guides/containers"),
}


def sentence(text):
    return text + ("" if text.endswith((".", ":", "?")) else ".")


def variables_table():
    """The Markdown for `{{variables}}`, from tools/reference.json."""
    variables = reference()["variables"]
    if unknown := set(VARIABLE_GUIDES) - {v["name"] for v in variables}:
        sys.exit(f"VARIABLE_GUIDES has variables that zan does not have: {', '.join(sorted(unknown))}")
    rows = ["| Variable | What it does |", "| --- | --- |"]
    for v in variables:
        text = sentence(cell(v["help"]))
        if v["option"]:
            text += f" The option `{v['option']}` does the same for one command."
        if guide := VARIABLE_GUIDES.get(v["name"]):
            text += f" See [{guide[0]}]({guide[1]})."
        value = v["value"] if v["value"].isdigit() or v["value"].islower() else f"<{v['value']}>"
        rows.append(f"| `{v['name']}={cell(value)}` | {text} |")
    return "\n".join(rows)


def settings_table():
    """The Markdown for `{{settings}}`, from tools/reference.json."""
    rows = ["| Key | Where | What it does |", "| --- | --- | --- |"]
    for s in reference()["settings"]:
        where = {(True, True): "Both", (True, False): "Project", (False, True): "Your own"}[s["project"], s["user"]]
        rows.append(f"| `{s['name']}` | {where} | {sentence(cell(s['help']))} |")
    return "\n".join(rows)


def options_page():
    """The Markdown for `{{options}}`, from tools/reference.json."""
    data = reference()
    out = ["## Options of all commands", *option_rows(data["global"])]
    for c in data["commands"]:
        out += [f"## zan {c['name']}", "", *(c["help"] or "").splitlines(), "", "```console", *c["usage"].splitlines(), "```"]
        if c["aliases"]:
            out += ["", "Other names: " + ", ".join(f"`{a}`" for a in c["aliases"]) + "."]
        if own := c["arguments"] + c["options"]:
            out += option_rows(own)
        out.append("")
    return "\n".join(out)


def field_rows(fields, at=""):
    """The rows of the fields of `data`, with those of the objects in it."""
    rows = []
    for f in fields:
        name = at + f["name"]
        text = sentence(cell(f["help"]))
        if f["choices"]:
            text += " Values: " + ", ".join(f"`{c}`" for c in f["choices"]) + "."
        if f["when"]:
            text += f" Only there if {cell(f['when'])}." if not f["when"].startswith("`--") else f" Only there with {f['when']}."
        rows.append(f"| `{name}` | {f['type']} | {text} |")
        rows += field_rows(f["fields"], name + ("[]." if f["type"].startswith("list") else "."))
    return rows


def json_page():
    """The Markdown for `{{json}}`, from tools/reference.json."""
    head = ["", "| Field | Type | What it says |", "| --- | --- | --- |"]
    out = []
    for c in reference()["commands"]:
        if not c["answers"]:
            continue
        out.append(f"## zan {c['name']}")
        for a in c["answers"]:
            if a["with"]:
                out += ["", f"With {a['with']}:" if a["with"].startswith("`") else f"For {a['with']}:"]
            if a["data"]["type"].startswith("list"):
                out += ["", "`data` is a list. Each entry has these fields:"]
            out += head + field_rows(a["data"]["fields"])
            if a["beside"]:
                out += ["", "Next to `data`, the line has:", *head, *field_rows(a["beside"])]
            if a["null"]:
                out += ["", f"`data` is `null` if {a['null']}."]
        out.append("")
    return "\n".join(out)


# The JSON Schema of the output of `--json`. The number is that of the field
# `zan` in each line.
SCHEMA = "schemas/json-events-v1.json"
SCHEMA_TYPES = {"true or false": "boolean", "number": "number", "text": "string", "object": "object"}


def schema_of(kind):
    """The schema of a type in tools/reference.json. New fields and new
    values can come in each version, so the schema permits them."""
    name = kind["type"]
    if name.startswith("list of "):
        one = name.removeprefix("list of ")
        one = one if one.startswith("list of ") else one.removesuffix("s")
        return {"type": "array", "items": schema_of(kind | {"type": one})}
    found = {"type": SCHEMA_TYPES[name]}
    if kind["choices"]:
        found["examples"] = kind["choices"]
    if name == "object":
        found |= schema_fields(kind["fields"])
    return found


def schema_fields(fields):
    properties = {}
    for f in fields:
        one = schema_of(f)
        if f["null"]:
            one["type"] = [one["type"], "null"]
        about = sentence(f["help"])
        if f["when"]:
            about += f" Only there with {f['when']}." if f["when"].startswith("`--") else f" Only there if {f['when']}."
        properties[f["name"]] = {"description": about} | one
    return {"properties": properties, "required": [f["name"] for f in fields if not f["when"]]}


def json_schema():
    text, texts, number = {"type": "string"}, {"type": "array", "items": {"type": "string"}}, {"type": "integer", "minimum": 0}

    def line(kind, about, properties, required):
        return {
            "description": about,
            "type": "object",
            "properties": {"zan": {"const": 1}, "type": {"const": kind}, "t": number} | properties,
            "required": ["zan", "type", "t", *required],
        }

    problem = {"message": text, "code": text, "details": texts, "causes": texts, "hints": texts, "url": text}
    result = {"ok": {"type": "boolean"}, "exit_code": number, "elapsed_ms": number, "data": {}}
    defs = {
        "result": line("result", "The last line of a command.", result, list(result)),
        "error": line("error", "An error.", problem | {"exit_code": number}, ["message", "exit_code"]),
        "warning": line("warning", "A warning.", problem, ["message"]),
    }
    for c in reference()["commands"]:
        # `null` stands for a command with no result line.
        if c["answers"] is None:
            continue
        forms = [{"properties": {"ok": {"const": False}, "data": {"type": "null"}}}]
        if not c["answers"]:
            forms = [{"properties": {"data": {"type": "null"}}}]
        for a in c["answers"]:
            beside = schema_fields(a["beside"])
            form = {"properties": {"data": schema_of(a["data"])} | beside["properties"], "required": beside["required"]}
            if a["with"]:
                form = {"description": f"With {a['with']}" if a["with"].startswith("`") else f"For {a['with']}"} | form
            forms.append(form)
            if a["null"]:
                forms.append({"description": f"If {a['null']}", "properties": {"data": {"type": "null"}}})
        defs[c["name"].replace(" ", "-")] = {
            "description": f"The result line of `zan {c['name']}`.",
            "$ref": "#/$defs/result",
            "anyOf": forms,
        }
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": f"{BASE}/{SCHEMA}",
        "title": "A line of the output of zan with --json",
        "description": "New versions of zan can add lines, fields and values. The definition with the name of a command, "
        "for example `#/$defs/toolchain-list`, is the result line of that command.",
        "type": "object",
        "properties": {"zan": {"const": 1}, "type": text, "t": number},
        "required": ["zan", "type", "t"],
        "allOf": [
            {"if": {"properties": {"type": {"const": kind}}}, "then": {"$ref": f"#/$defs/{kind}"}}
            for kind in ("result", "error", "warning")
        ],
        "$defs": defs,
    }


def load_docs():
    nav = tomllib.loads((DOCS / "nav.toml").read_text())
    sections = []
    order = []
    for sec in nav["section"]:
        pages = []
        for name in sec["pages"]:
            rel = pathlib.Path(name + ".md")
            text = with_version((DOCS / rel).read_text())
            meta, body = front_matter(text)
            for name, make in (("options", options_page), ("variables", variables_table), ("settings", settings_table), ("json", json_page)):
                if "{{" + name + "}}" in body:
                    body = body.replace("{{" + name + "}}", make())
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


# The run of bench.yml that made tools/bench.json and tools/cold.json.
BENCH_RUN = "https://github.com/tamnd/zan/actions/runs/51351489795"


def show_ms(v):
    return f"{v:.1f} ms" if v < 10 else f"{v:,.0f} ms"


def show_cpu(machine):
    """The name of the processor without its extras: Intel Xeon Platinum 8573C."""
    name = re.sub(r"\(R\)|\(TM\)| (Processor|CPU|[0-9]+-Core).*", "", machine["cpu"])
    for shout, word in [("INTEL", "Intel"), ("XEON", "Xeon"), ("PLATINUM", "Platinum")]:
        name = name.replace(shout, word)
    return html.escape(name)


def show_mb(v):
    return f"{v / 1e6:.0f} MB"


def at_least(lake, zan, show):
    """How many times more Lake uses, rounded down to one digit: 678 is 600.

    Also right for the rounded numbers on the page, so that a reader who
    divides them never gets less than the page says."""
    shown = [float(show(v).split()[0].replace(",", "")) for v in (lake, zan)]
    ratio = min(lake / zan, shown[0] / shown[1])
    step = 10 ** (len(str(int(ratio))) - 1)
    return int(ratio) // step * step


def bar_table(label, rows, fmt):
    """One group of bars. A row is the name, the CSS class and the value."""
    top = max(v for _, _, v in rows)
    bars = "".join(
        f'<tr class="{cls}"><th scope="row">{name}</th>'
        f'<td><span class="bar-track"><span class="bar-fill" style="width:{v / top * 100:.2f}%"></span></span></td>'
        f"<td class=\"r\">{fmt(v)}</td></tr>"
        for name, cls, v in rows
    )
    return f'<table class="bars"><caption>{label}</caption><tbody>{bars}</tbody></table>'


def chart(title, command, gain, note, tables):
    return (
        f'<figure class="chart"><figcaption><strong>{title}</strong> <code>{command}</code><span class="gain">{gain}</span><span class="note">{note}</span></figcaption>'
        f'<div class="chart-pair">{"".join(tables)}</div></figure>'
    )


def cold_chart():
    """The first download of Mathlib. Gives the chart and how it was measured."""
    data = json.loads((ROOT / "tools/cold.json").read_text())
    # Only the downloads from the cache server; a run from a mirror on the
    # runner is a different case.
    network = [r for r in data["runs"] if r["kind"] == "network"]
    runs = {
        "zan": [r for r in network if r["tool"] == "zan"],
        # Lake with its cache program already built, the faster case for Lake.
        "lake": [r for r in network if r["cache_program"] == "built before"],
    }
    first = [r for r in network if r["cache_program"] == "in the run"]
    if any(r["exit"] != 0 for r in data["runs"]) or len(runs["zan"]) != len(runs["lake"]):
        raise SystemExit("tools/cold.json: a run failed, or the tools have different numbers of runs")
    median = lambda tool, key: statistics.median(r[key] for r in runs[tool])
    seconds = lambda v: f"{v:.1f} s"
    megabytes = lambda v: f"{v:.0f} MB"
    zan_s, lake_s = median("zan", "wall_s"), median("lake", "wall_s")
    zan_mb, lake_mb = median("zan", "peak_single_rss_mb"), median("lake", "peak_single_rss_mb")
    faster = math.floor(min(lake_s / zan_s, round(lake_s, 1) / round(zan_s, 1)) * 10) / 10
    note = (
        "Both tools download the same files and unpack them with the same program, and most of the time goes into unpacking. "
        f"The chart leaves out the time that Lake needs to build its download program. One run with it took {first[0]['wall_s']:.0f} seconds."
    )
    return chart(
        "Download Mathlib for the first time", "lake exe cache get",
        f"{faster} times faster, with {at_least(lake_mb, zan_mb, megabytes)} times less memory", note,
        [
            bar_table("Time", [("zan", "zan", zan_s), ("Lake", "lake", lake_s)], seconds),
            bar_table("Memory", [("zan", "zan", zan_mb), ("Lake", "lake", lake_mb)], megabytes),
        ],
    ), data["machine"], data["network"]["mbit_per_s"], len(runs["zan"]), max(r["wall_s"] for r in runs["zan"])


def bench_charts():
    """The charts of the home page, from the JSON file of `zan-dev bench`.

    Times from a busy machine are not fair to anyone, so the build refuses
    them. BENCH_DRAFT=1 lets them through for a local preview."""
    data = json.loads((ROOT / "tools/bench.json").read_text())
    scenarios = {s["id"]: s for s in data["scenarios"]}
    # The scenario of the first run is drawn when the data has it.
    shown = [
        (
            "cache-get", "cache-get-first", "Get Mathlib when you already have it", "lake exe cache get",
            "zan checks that nothing changed since the last full download. Lake checks every file.",
        ),
        (
            "lake-env", "lake-env-first", "Start a program in the project", "lake env",
            "This is the wait before the program starts. The program itself runs as fast as before.",
        ),
        (
            "setup-file-repeat", "setup-file-first", "Prepare a file for the editor", "lake setup-file",
            "Your editor does this each time you open a file. Lean then loads the file, and that takes as long as before.",
        ),
    ]
    out = []
    for key, first_key, title, command, note in shown:
        for k in (key, first_key):
            if k in scenarios and scenarios[k]["loaded"] and not os.environ.get("BENCH_DRAFT"):
                raise SystemExit(f"tools/bench.json: {k} was measured on a busy machine")
        tools = {r["tool"]: r for r in scenarios[key]["results"]}
        zan, lake = tools["zan"], tools["elan"]
        rows = [("zan", "zan", zan)]
        if first_key in scenarios:
            first = {r["tool"]: r for r in scenarios[first_key]["results"]}["zan"]
            rows.append(("zan, first time", "first", first))
        rows.append(("Lake", "lake", lake))
        gain = (
            f"Over {at_least(lake['wall_ms']['median'], zan['wall_ms']['median'], show_ms)} times faster, "
            f"with {at_least(lake['max_rss_bytes'], zan['max_rss_bytes'], show_mb)} times less memory"
        )
        tables = [
            bar_table(label, [(name, cls, get(r)) for name, cls, r in rows], fmt)
            for label, get, fmt in [
                ("Time", lambda r: r["wall_ms"]["median"], show_ms),
                ("Memory", lambda r: r["max_rss_bytes"], show_mb),
            ]
        ]
        out.append(chart(title, command, gain, note, tables))
    cold, cold_machine, mbit, cold_runs, slowest = cold_chart()
    out.append(cold)
    m, runs = data["machine"], data["method"]["runs"]
    lean = re.search(r"version ([0-9.]+)", data["versions"]["lean"]).group(1)
    zan_version = data["versions"]["zan"].split()[1]
    elan_version = data["versions"]["elan"].split()[1]
    out.append(
        "<h3>What takes as long as before</h3>"
        "<p class=\"intro\">In a project that zan hasn't seen before, starting a program takes about as long as with Lake. Preparing a file takes a little longer, because zan asks Lake first. Checking a proof, building a project and loading Mathlib also take as long as before, because Lean does that work."
        "</p>"
    )
    out.append(
        f'<p class="muted small">Shorter bars are better. The Lake bars show the same command, started through elan {elan_version}. We used a project with Mathlib, zan {zan_version} and Lean {lean} on {m["cores"]} cores of an '
        f'{show_cpu(m)} with Linux. Times are the median of {runs} runs, '
        "and memory is the most that one process used. We round the gains down. "
        f"We ran the first download {cold_runs} times with each tool"
        + ("" if (cold_machine["cores"], cold_machine["cpu"]) == (m["cores"], m["cpu"]) else f", on {cold_machine['cores']} cores of an {show_cpu(cold_machine)}")
        + f", at about {round(mbit, -1):.0f} Mbit/s. The slowest zan run took {slowest:.0f} seconds. "
        f'See <a href="{BENCH_RUN}">every result</a>.</p>'
    )
    return "\n".join(out)



def load_error_help(codes):
    """The help for each code that zan prints today, from docs/errors/help.toml."""
    help_ = tomllib.loads((DOCS / "errors" / "help.toml").read_text())
    known = {c["code"] for c in codes}
    for code, entry in help_.items():
        if code not in known:
            sys.exit(f"docs/errors/help.toml: {code} is not in tools/errors.json")
        if set(entry) != {"what", "fix"}:
            sys.exit(f"docs/errors/help.toml: {code} needs `what` and `fix`, and nothing else")
    return help_


def error_pages(codes, sections, errors_index, error_help):
    out = {}
    groups = {}
    # The index lists only the codes that zan prints today. The other codes
    # keep their page, because their URLs must not change.
    for c in codes:
        if c["code"] in error_help:
            groups.setdefault(int(c["code"][1:3]), []).append(c)
    rows = []
    headings = []
    for fam in sorted(groups):
        prefix, title = FAMILIES.get(fam, (f"Z{fam:02d}xx", "Other"))
        hid = f"z{fam:02d}xx"
        headings.append((2, hid, title))
        rows.append(f'<h2 id="{hid}">{title}<a class="anchor" href="#{hid}" aria-label="Link to this section">#</a></h2>')
        rows.append('<div class="table-wrap"><table class="codes"><thead><tr><th>Code</th><th>Meaning</th></tr></thead><tbody>')
        for c in groups[fam]:
            rows.append(
                f'<tr><td><a href="/docs/errors/{c["code"]}"><code>{c["code"]}</code></a></td>'
                f'<td>{code_inline(c["summary"])}</td></tr>'
            )
        rows.append("</tbody></table></div>")
    intro = (
        "<p>When something goes wrong, zan prints a code next to the message. Find it here, or ask zan:</p>"
        + code_block("console", None, ["$ zan help Z0501", "Z0501: The toolchain name is not known"])
        + "<p>If the message has a line that starts with <code>hint:</code>, try that first. "
        'If you are stuck, see <a href="/docs/guides/troubleshooting">Fix a problem</a>.</p>'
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
        lede = f'<p class="lede">{code_inline(c["summary"])}.</p>'
        entry = error_help.get(c["code"])
        if entry:
            doc = Doc()
            what = "\n".join(blocks(entry["what"].splitlines(), doc))
            fix = "\n".join(blocks(entry["fix"].splitlines(), doc))
            body = f"""{lede}
{what}
<h2>How to fix it</h2>
{fix}
<p>If this doesn't help, <a href="https://github.com/tamnd/zan/issues">open an issue</a> with the full message and the output of <code>zan doctor --report</code>.</p>
<p><a href="/docs/errors/">All error codes</a></p>"""
        else:
            detail = "" if c["doc"].rstrip(".") == c["summary"].rstrip(".") else f"<p>{code_inline(c['doc'])}</p>"
            body = f"""{lede}
{detail}
<h2>What to do</h2>
<ol>
<li>Read the lines below the message. A line that starts with <code>hint:</code> tells you what to try.</li>
<li>Run <code>zan doctor</code> to check your setup.</li>
<li>If that doesn't help, <a href="https://github.com/tamnd/zan/issues">open an issue</a> with the full message and the output of <code>zan doctor --report</code>.</li>
</ol>
<p><a href="/docs/errors/">All error codes</a></p>"""
        p.url_for_nav = errors_index.url
        page_html = docs_page(p, sections, None, None, body, [], edit=False)
        page_html = page_html.replace(f'<a href="{errors_index.url}">', f'<a href="{errors_index.url}" aria-current="page">', 1)
        out[p.out] = page_html
    return out


# Plain pages ---------------------------------------------------------------


def plain_page(path):
    meta, body = front_matter(with_version(path.read_text()))
    body = re.sub(r"\{\{tex: (.+?)\}\}", lambda m: render_math(m.group(1), False), body)
    if "{{bench}}" in body:
        body = body.replace("{{bench}}", bench_charts())
    body = re.sub(r"\{\{texd: (.+?)\}\}", lambda m: f'<div class="math-display">{render_math(m.group(1), True)}</div>', body)
    url = meta["path"]
    return (
        head(meta["title"], meta.get("description", ""), url, math_link(body) + ('\n<script src="/docs.js" defer></script>' if url == "/" else ""))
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
        entries.append({"p": plain(page.title), "h": title if anchor else "", "u": page.url + (f"#{anchor}" if anchor else ""), "t": t if len(t) <= 400 else t[:400].rsplit(" ", 1)[0]})

    for part in parts:
        m = re.match(r'<h[23] id="([^"]+)">(.*?)<a class="anchor"', part)
        if m:
            flush()
            anchor = m.group(1)
            title = html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip()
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
    error_help = load_error_help(codes)
    outputs.update(error_pages(codes, sections, errors_index, error_help))
    for c in codes:
        text = c["summary"]
        if c["code"] in error_help:
            what = re.sub(r"<[^>]+>", "", " ".join(blocks(error_help[c["code"]]["what"].splitlines(), Doc())))
            text += ". " + html.unescape(re.sub(r"\s+", " ", what)).strip()
        search.append({"p": c["code"], "h": "", "u": f"/docs/errors/{c['code']}", "t": text if len(text) <= 400 else text[:400].rsplit(" ", 1)[0]})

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

    schema = SITE / SCHEMA
    schema.parent.mkdir(exist_ok=True)
    schema.write_text(json.dumps(json_schema(), indent=1, ensure_ascii=False) + "\n")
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
        "> zan installs Lean 4, picks the right version for each project and downloads Mathlib already built. It works",
        "> with elan and Lake. It is in early development. Each docs page also exists as Markdown: add .md to its URL.",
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
            llms.append(f"- [{plain(p.title)}]({BASE}{md}): {p.meta.get('description', '')}")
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
