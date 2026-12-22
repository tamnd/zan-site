# zan-site

The website for [zan](https://github.com/tamnd/zan), a Lean 4 toolchain and package manager written in Rust. It is live at <https://zan.tamnd.com>.

Every push to `main` deploys `site/` to Cloudflare as a Worker with static assets (`wrangler.jsonc`). The Worker code in `worker/index.js` runs only for the installer of one release: it sends `/0.0.3/install.sh` and `/0.0.3/install.ps1` to the files of that GitHub release, and answers 404 for a path that is not a version. The workflow is `.github/workflows/deploy.yml`. Cloudflare serves `why.html` at `/why`.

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

The server maps `/why` to `why.html` and serves `404.html` for unknown paths, as Cloudflare does. It does not use `site/_redirects`, `site/_headers` or the Worker. `wrangler dev` runs all of them on your computer.

## Writing docs

Write for someone who is new to Lean. Say what to do, show the command, and stop. Explain a Lean word the first time it appears, and leave out how zan works inside: that belongs in the zan repository. Use the Simple Technical English of zan's `STYLE.md`.

Show real commands and their real output from a build of zan's main branch. Do not document a flag or a behavior that the code does not have.

Each page starts with front matter that holds its title and description. `docs/nav.toml` sets the order of the pages. Only document what works today. Plans go on the roadmap page.

Write math as LaTeX between `$...$` for inline formulas and `$$...$$` for display formulas. The build turns it into MathML, so the pages have no math script.

## Fonts

Text uses [Source Sans 3](https://github.com/adobe-fonts/source-sans). Code uses [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono). Formulas use a subset of [STIX Two Math](https://github.com/stipub/stixfonts). All three are under the SIL Open Font License 1.1. The license texts are in `site/fonts/`.

## License

The site is licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT), at your option. The fonts keep their own license.
