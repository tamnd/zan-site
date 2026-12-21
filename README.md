# zan-site

The website for [zan](https://github.com/tamnd/zan), an extremely fast Lean toolchain and package manager, written in Rust. It is live at <https://zan.tamnd.com>.

The site is plain HTML and CSS in `site/`. There is no build step and no JavaScript. Every push to `main` deploys `site/` to Cloudflare as a Worker with static assets only (`wrangler.jsonc`), with the workflow in `.github/workflows/deploy.yml`.

## Layout

- `site/`: the published files. Cloudflare serves `why.html` at `/why`.
- `site/docs/errors/`: one page per zan error code. The zan binary links to these pages.
- `tools/gen_errors.py`: writes the error code pages and `sitemap.xml` from zan's code registry.
- `tools/og.html`: the template for `site/og.png`.

## Error code pages

The pages come from `crates/zan-errors/src/code.rs` in the zan repository. With both repositories side by side, run:

```sh
python3 tools/gen_errors.py ../zan/crates/zan-errors/src/code.rs
```

## Preview

```sh
cd site && python3 -m http.server 8000
```

`python3 -m http.server` does not map `/why` to `why.html`, so open `/why.html` instead. Redirects in `site/_redirects` and headers in `site/_headers` only work on Cloudflare.

## Fonts

The site uses [Newsreader](https://github.com/productiontype/Newsreader) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono). Both are under the SIL Open Font License 1.1. The license texts are in `site/fonts/`.

## License

The site is licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT), at your option. The fonts keep their own license.
