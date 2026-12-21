#!/usr/bin/env python3
"""Write the error code pages from the zan code registry.

The zan binary links each error to https://zan.tamnd.com/docs/errors/<code>.
This script reads crates/zan-errors/src/code.rs from a zan checkout and
writes site/docs/errors/index.html, one page for each code and
site/sitemap.xml.

Usage: python3 tools/gen_errors.py ../zan/crates/zan-errors/src/code.rs
"""

import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "docs" / "errors"

FAMILIES = {
    1: ("Network", "Network, offline mode and transport"),
    2: ("Build", "Builds"),
    3: ("Project", "Projects and configuration"),
    4: ("Resolution", "Resolution and upgrades"),
    5: ("Toolchain", "Toolchains and the store"),
    6: ("Editor", "Editor, server and pool"),
    9: ("Internal", "Internal errors"),
}

ENTRY = re.compile(
    r"((?:[ \t]*///[^\n]*\n)+)[ \t]*(\w+)\s*=\s*\(\"(\d{4})\",\s*(Error|Warning),\s*\"((?:[^\"\\]|\\.)*)\"\),"
)


def code_html(text):
    """Escape text and turn `x` into <code>x</code>."""
    parts = text.split("`")
    out = []
    for i, part in enumerate(parts):
        part = html.escape(part)
        out.append(f"<code>{part}</code>" if i % 2 else part)
    return "".join(out)


def parse(src):
    codes = []
    for m in ENTRY.finditer(src):
        doc = " ".join(
            line.strip()[3:].strip() for line in m.group(1).strip().splitlines()
        )
        codes.append(
            {
                "ident": m.group(2),
                "code": "Z" + m.group(3),
                "num": int(m.group(3)),
                "level": m.group(4).lower(),
                "summary": m.group(5),
                "doc": doc,
            }
        )
    return codes


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="https://zan.tamnd.com{path}">
<meta name="theme-color" content="#f7f5f0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#111116" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="article">
<meta property="og:site_name" content="zan">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://zan.tamnd.com{path}">
<meta property="og:image" content="https://zan.tamnd.com/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/newsreader-opsz.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="wordmark" href="/" aria-label="zan home">
      <svg viewBox="0 0 32 32" aria-hidden="true"><rect class="mark-bg" width="32" height="32" rx="5"/><path class="mark-z" d="M7.5 9.5H21M11 22.5h13.5"/><path class="mark-d" d="M20.5 6.5H27L7.5 26.5H5z"/></svg>
      zan
    </a>
    <nav aria-label="Main">
      <ul class="nav">
        <li><a href="/why">Why zan</a></li>
        <li><a href="/roadmap">Roadmap</a></li>
        <li><a href="/start">Get started</a></li>
        <li><a href="/docs/errors/"{current}>Error codes</a></li>
        <li><a href="https://github.com/tamnd/zan">GitHub</a></li>
      </ul>
    </nav>
  </div>
</header>
"""

FOOT = """
<footer class="site-footer">
  <div class="wrap">
    <span>zan is free software under MIT or Apache-2.0. This site sets no cookies and runs no analytics.</span>
    <ul>
      <li><a href="https://github.com/tamnd/zan">Source</a></li>
      <li><a href="https://github.com/tamnd/zan/releases">Releases</a></li>
      <li><a href="https://github.com/tamnd/zan/blob/main/CHANGELOG.md">Changelog</a></li>
      <li><a href="https://github.com/tamnd/zan/issues">Issues</a></li>
      <li><a href="https://github.com/tamnd/zan-site">Site source</a></li>
    </ul>
  </div>
</footer>
</body>
</html>
"""


def index_page(codes):
    rows = []
    for fam_num, (_, fam_title) in FAMILIES.items():
        members = [c for c in codes if c["num"] // 100 == fam_num]
        if not members:
            continue
        body = "\n".join(
            f'            <tr><th scope="row"><a href="/docs/errors/{c["code"]}"><code>{c["code"]}</code></a></th>'
            f'<td>{c["level"]}</td><td>{code_html(c["summary"])}</td></tr>'
            for c in members
        )
        rows.append(
            f"""      <div class="table-wrap">
        <table class="codes">
          <colgroup><col style="width:7rem"><col style="width:7rem"><col></colgroup>
          <caption>Z{fam_num:02d}xx · {fam_title}</caption>
          <thead><tr><th scope="col">Code</th><th scope="col">Level</th><th scope="col">Summary</th></tr></thead>
          <tbody>
{body}
          </tbody>
        </table>
      </div>"""
        )
    head = HEAD.format(
        title="Error codes · zan",
        desc="The error and warning codes that zan prints, with a summary of each code.",
        path="/docs/errors/",
        current=' aria-current="page"',
    )
    return (
        head
        + f"""
<main id="main">
  <div class="wrap page-head">
    <p class="label"><span class="n">Error codes</span></p>
    <h1>Error and warning codes.</h1>
    <p class="lede">Each zan error has a code. The first two digits give the family. A code is never reused or renumbered. Run <code>zan help</code> with a code to read its summary in the terminal.</p>
    <p class="muted small">This list comes from the code registry in the zan source. Most codes belong to commands that are not available yet. A page with a fix for each code is planned for 1.0.</p>
  </div>
  <div class="wrap">
{chr(10).join(rows)}
  </div>
</main>
"""
        + FOOT
    )


def code_page(c):
    fam_num = c["num"] // 100
    fam_title = FAMILIES.get(fam_num, ("", "Other"))[1]
    head = HEAD.format(
        title=f"{c['code']} · zan",
        desc=html.escape(c["summary"], quote=True),
        path=f"/docs/errors/{c['code']}",
        current="",
    )
    return (
        head
        + f"""
<main id="main">
  <div class="wrap page-head">
    <p class="label"><a href="/docs/errors/">Error codes</a> <span aria-hidden="true">/</span> <span class="n">Z{fam_num:02d}xx · {fam_title}</span></p>
    <h1><code style="font-size:0.8em;background:none;border:0;padding:0">{c['code']}</code></h1>
    <p class="lede">{code_html(c['summary'])}</p>
  </div>
  <section class="block">
    <div class="wrap split">
      <div class="prose">
        <p class="label">About this code</p>
      </div>
      <div class="prose">
        <div class="table-wrap" style="margin-top:0">
          <table>
            <tbody>
              <tr><th scope="row">Level</th><td>{c['level']}</td></tr>
              <tr><th scope="row">Family</th><td>{fam_title}</td></tr>
              <tr><th scope="row">Meaning</th><td>{code_html(c['doc'])}</td></tr>
            </tbody>
          </table>
        </div>
        <p>Run <code>zan help {c['code']}</code> to see this summary in your terminal.</p>
        <p class="muted small">zan is in early development. This page has the summary from the code registry. A full page with causes and fixes is planned for 1.0. If you saw this code and need help, <a href="https://github.com/tamnd/zan/issues">open an issue</a>.</p>
      </div>
    </div>
  </section>
</main>
"""
        + FOOT
    )


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    codes = parse(pathlib.Path(sys.argv[1]).read_text())
    if not codes:
        sys.exit("found no codes")
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("Z*.html"):
        old.unlink()
    (OUT / "index.html").write_text(index_page(codes))
    for c in codes:
        (OUT / f"{c['code']}.html").write_text(code_page(c))
    pages = ["/", "/why", "/roadmap", "/start", "/docs/errors/"]
    pages += [f"/docs/errors/{c['code']}" for c in codes]
    (ROOT / "site" / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>https://zan.tamnd.com{u}</loc></url>\n" for u in pages)
        + "</urlset>\n"
    )
    print(f"Wrote {len(codes)} code pages to {OUT.relative_to(ROOT)} and the sitemap")


if __name__ == "__main__":
    main()
