# EuroPython 2027 landing page

Jinja2 templates and TOML data rendered to `build/` with `uv`.

```sh
make build        # render build/
make dev          # serve on :2027, rebuild on change (reload the browser yourself)
make server       # build once and serve on :2027
make test         # pytest
make lint         # prek, plus lint-size: fails on any file over 1 MB
make type-check   # mypy
make preview      # publish to https://ep27-landing-<branch>.ep-preview.click
make version      # print GIT_VERSION and TIMESTAMP (footer, preview dir, PR comment)
FORCE_DEPLOY=true make deploy   # publish to production (ep2027)
```

## CI

- **Preview:** every PR from a branch in this repo runs lint, type-check and tests, then publishes to `https://ep27-landing-<branch>.ep-preview.click` if all pass. One PR comment shows each check and the URL (`.github/workflows/preview.yml`).
- **Deploy:** manual only (Actions → deploy → Run workflow) runs `make deploy FORCE_DEPLOY=true` (`.github/workflows/deploy.yml`); no deploy on push to `main` for now.
- **Secrets:** `DEPLOY_SSH_KEY` (SSH key for `static.europython.eu`). The PR comment uses the built-in `GITHUB_TOKEN`.

## Layout

- `src/build.py`: copies `public/` to `build/` and renders `pages/index.html`.
- `src/templates/base.html`: head, nav, hero and footer.
- `src/templates/pages/index.html`: one `{% include %}` per section, in page order.
- `src/templates/_partials/<name>.html`: one page part each; each renders standalone.
- `src/content/config.toml`: site settings, such as the trailer's YouTube ID; loaded by `src/config.py`.
- `src/content/*.toml`: data for `partners`, `reels` and `testimonials`, loaded and validated with pydantic by `src/partners.py`, `src/reels.py` and `src/testimonials.py`.
- `public/`: `style.css`, `script.js` and `img/`, copied as-is.

## Edit data

Edit the TOML files in `src/content/`. To add a partner, put its logo in `public/img/partners/` and append:

```toml
[[partners]]
name = "PyCon Example"
url = "https://example.org/"
logo = "pycon-example.svg"
```

To change the trailer, set `trailer_youtube_id` in `config.toml`.

To change Plausible analytics, set `plausible_domain` in `config.toml`; set it to `""` to turn analytics off.

In `reels.toml`, omit `width` when it is 799 and `position` when it is empty; those are the defaults.

## Add, reorder or remove a section

1. Move or delete its include line in `pages/index.html`. The hero and footer live in `base.html`.
2. To add one, create `_partials/<name>.html` with `id="<name>"` and include it. Images go in `public/img/`; tests fail on missing or unused ones.
3. Update `_SECTION_IDS` in `tests/test_build.py`, then run `make build test`.

Code conventions: see `AGENTS.md`.
