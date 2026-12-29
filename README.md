# zan-site

The website for [zan](https://github.com/tamnd/zan), a Lean 4 toolchain and package manager written in Rust. It is live at <https://zan.tamnd.com>.

Every push to `main` deploys `site/` to Cloudflare as a Worker with static assets only (`wrangler.jsonc`). `site/_redirects` sends `/install.sh` to the installer of the newest release on `releases.zan.tamnd.com`, and `/0.0.4/install.sh` to the installer of that release. Keep these links static: Worker code stops with an error 429 when the Cloudflare account has used its requests for the day. The workflow is `.github/workflows/deploy.yml`. Cloudflare serves `why.html` at `/why`.

## Layout

- `docs/`: the documentation in Markdown. `docs/nav.toml` sets the sidebar order.
- `pages/`: the home, why, roadmap and 404 pages, as HTML with a short front matter.
- `site/`: the published files. Most HTML here is generated. `style.css`, `math.css`, `docs.js`, `_headers`, `_redirects` and the fonts are sources.
- `site/docs/errors/`: one page per zan error code. The zan binary links to these pages, so keep the URLs.
- `tools/build.py`: builds `site/` from `docs/`, `pages/` and `tools/errors.json`. It uses the Python standard library only.
- `tests/examples.py`: runs the `console` blocks of `docs/` with the published zan and compares the output. `tests/scenes.py` makes the projects for them. A new block needs a scene, or a reason in `NOT_RUN`.
- `tools/tex2mathml.mjs`: converts LaTeX to MathML with [Temml](https://temml.org). `build.py` calls it for new formulas only.
- `tools/math-cache.json`: the MathML for each formula. With it, a build does not need Node.
- `tools/serve.py`: a local preview server.
- `tools/og.html`: the template for `site/og.png`.
- `releases/`: the job behind `releases.zan.tamnd.com`, a copy of the zan releases for the days on which GitHub does not answer. See below.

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

The server maps `/why` to `why.html` and serves `404.html` for unknown paths, as Cloudflare does. It does not use `site/_redirects` or `site/_headers`. `wrangler dev` runs both on your computer.

## The copy of the releases

A small Worker, `releases/worker.mjs`, looks for a new release of zan at minutes 7 and 37 of each hour. It copies the files to the R2 bucket `zan-releases`. The bucket itself answers on `releases.zan.tamnd.com`, with no Worker, for the same reason as above: an account can use up its Worker requests for the day.

The push to `main` does not deploy this Worker. After a change, test and deploy it by hand:

```sh
node --test releases/worker.test.mjs
cd releases && wrangler deploy
```

## Writing docs

Write for someone who is new to Lean. Say what to do, show the command, and stop. Explain a Lean word the first time it appears, and leave out how zan works inside: that belongs in the zan repository. Use the Simple Technical English of zan's `STYLE.md`.

Show real commands and their real output from a build of zan's main branch. Do not document a flag or a behavior that the code does not have.

Each page starts with front matter that holds its title and description. `docs/nav.toml` sets the order of the pages. Only document what works today. Plans go on the roadmap page.

Write math as LaTeX between `$...$` for inline formulas and `$$...$$` for display formulas. The build turns it into MathML, so the pages have no math script.

## Fonts

Text uses [Source Sans 3](https://github.com/adobe-fonts/source-sans). Code uses [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono). Formulas use a subset of [STIX Two Math](https://github.com/stipub/stixfonts). All three are under the SIL Open Font License 1.1. The license texts are in `site/fonts/`.

## License

The site is licensed under the [Apache License, Version 2.0](LICENSE). The fonts keep their own license.
