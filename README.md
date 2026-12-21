# zan-site

The website for [zan](https://github.com/tamnd/zan), a Lean 4 toolchain and package manager written in Rust. It is live at <https://zan.tamnd.com>.

Every push to `main` deploys `site/` to Cloudflare as a Worker with static assets only (`wrangler.jsonc`). The workflow is `.github/workflows/deploy.yml`. Cloudflare serves `why.html` at `/why`.

## Layout

- `docs/`: the documentation in Markdown. `docs/nav.toml` sets the sidebar order.
- `pages/`: the home, why, roadmap and 404 pages, as HTML with a short front matter.
- `site/`: the published files. Most HTML here is generated. `style.css`, `math.css`, `docs.js`, `_headers`, `_redirects` and the fonts are sources.
- `site/docs/errors/`: one page per zan error code. The zan binary links to these pages, so keep the URLs.
- `tools/build.py`: builds `site/` from `docs/`, `pages/` and `tools/errors.json`. It uses the Python standard library only.
- `tools/tex2mathml.mjs`: converts LaTeX to MathML with [Temml](https://temml.org). `build.py` calls it for new formulas only.
- `tools/math-cache.json`: the MathML for each formula. With it, a build does not need Node.
- `tools/serve.py`: a local preview server.
- `tools/og.html`: the template for `site/og.png`.

## Build

```sh
python3 tools/build.py
```

The first time you add or change a formula, install Temml first:

```sh
cd tools && npm ci
```

To read the error codes again from zan, give the path to `crates/zan-errors/src/code.rs`:

```sh
python3 tools/build.py --codes ../zan/crates/zan-errors/src/code.rs
```

Commit the generated files in `site/` with the sources.

## Preview

```sh
python3 tools/serve.py 8000
```

The server maps `/why` to `why.html` and serves `404.html` for unknown paths, as Cloudflare does. Redirects in `site/_redirects` and headers in `site/_headers` only work on Cloudflare.

## Writing docs

Write in Simple Technical English, as in zan's `STYLE.md`. Show real commands and their real output from a build of zan's main branch. Do not document a flag or a behavior that the code does not have.

Each page starts with front matter. `status` is `available`, `library` or `planned`, with an optional release, for example `status: planned v0.1`. A heading can carry a badge, such as `[[available]]` or `[[planned v0.2]]`.

Write math as LaTeX between `$...$` for inline formulas and `$$...$$` for display formulas. The build turns it into MathML, so the pages have no math script.

## Fonts

Text uses the system font. Code uses [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono). Formulas use a subset of [STIX Two Math](https://github.com/stipub/stixfonts). Both fonts are under the SIL Open Font License 1.1. The license texts are in `site/fonts/`.

## License

The site is licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT), at your option. The fonts keep their own license.
