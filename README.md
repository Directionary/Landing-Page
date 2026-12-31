# Directionary — Website

Public website for [Directionary](https://github.com/Directionary), a community-driven
route-learning and wayfinding app for people with visual impairments. Developed in
collaboration with Guide Dogs Singapore.

**Live:** https://directionary.app/

## What this is

A static site: plain HTML and CSS with one small JavaScript file for the light/dark
theme toggle. There is no build step and there are no dependencies.

| Path | Purpose |
|---|---|
| `index.html` | Home: hero, key features, how it works, approach, about |
| `features/index.html` | Features |
| `about/index.html` | About, collaboration, principles |
| `support/index.html` | Support, accessibility feedback, account deletion |
| `privacy/index.html`, `terms/index.html` | Draft legal pages (footer links) |
| `privacy/play-store.html` | Same privacy policy at the Google Play URL |
| `agreement/index.html` | In-app onboarding safety acknowledgement |
| `docs/developer-handoff.md` | Checklist for the app developer (terms acceptance, reporting, deletion, data inventory) |
| `styles.css` | Shared styles and design tokens (light and dark) |
| `assets/theme.js` | Theme toggle + `prefers-color-scheme` auto-detect (stored choice wins, else system; follows system live); stores the choice in `localStorage` |
| `assets/fonts/` | Self-hosted Inter and a Material Symbols icon subset (see its README) |
| `assets/` | Logo, header mark and favicons |
| `CNAME` | Custom domain (`directionary.app`). Do not edit. |
| `_config.yml` | Keeps internal files (`docs/`, `README.md`, scripts) off the website |
| `prelaunch/remove-notice.py` | Removes the temporary pre-launch notice |

Links and assets use root-relative paths (`/styles.css`), which work on the custom
domain and with the local preview below.

## Preview locally

```bash
python3 -m http.server 20000
```

then open http://localhost:20000/. Serve from the repository root so root-relative
paths resolve.

## Checks

```bash
node --check assets/theme.js
python3 scripts/validate.py .
npx --yes htmlhint@1.9.2 "**/*.html"
```

`scripts/validate.py` needs only the Python standard library. It discovers every HTML
page and verifies required files, the `CNAME` hostname, per-page `lang` / `title` /
`viewport` / `theme-color` / `theme.js`, internal links and assets (including
`#fragment` ids), HTTPS and trailing-slash rules for internal page links, and that
paired legal pages carry the same policy prose. `.htmlhintrc` holds the HTML lint rules.

CI (`.github/workflows/ci.yml`) runs validate + HTML lint on pushes and pull
requests to `main`. Heavier scans live in `.github/workflows/scan.yml`: gitleaks
secret scan (pinned in `GITLEAKS_VERSION`) and lychee link check (pinned in
`LYCHEE_VERSION`), on push/PR plus weekly. All workflows are shell-steps only so
they run under `act` locally; `.actrc` pins the `ubuntu-latest` image to
`catthehacker/ubuntu:act-24.04` to match GitHub (lychee needs its newer glibc).

## Deploy

GitHub Pages serves this repo directly (legacy build, `main` / root). Every push to
`main` redeploys automatically. Work on a feature branch and merge through a pull request.

The domain is proxied through Cloudflare. GitHub Pages cannot issue its own certificate
while the proxy is on, so its "Enforce HTTPS" setting cannot be enabled. Cloudflare must
redirect HTTP to HTTPS and keep redirects on HTTPS. Internal page links must use trailing
slashes (`/terms/`, not `/terms`) so they do not hit the origin redirect; `scripts/validate.py`
checks this.

## Launch requirements

- Store buttons: none yet. The hero shows "Coming soon" until verified Google Play and
  App Store links exist.
- Account deletion: requests are by email (see `/support/#account-deletion`). In-app deletion is not
  implemented yet; build and test it before release, including routes, reports and FAQ questions. The
  current app has no photo upload UI. If photo uploads are added, test deletion of uploaded files too.
- About page acknowledgements: confirm each person is happy to be named. To link a name to
  LinkedIn later, follow the comment above the `.people` list in `about/index.html`.
- Pre-launch notice: temporary. Remove it before launch with `python3 prelaunch/remove-notice.py`.
- Legal pages (Terms, Privacy, `/agreement/`): wording follows the team's Google Doc.
  `/privacy/play-store.html` carries the same policy text as `/privacy/`; change both together.
- `/agreement/` is not linked from the navigation or footer.
- Contact: directionary@guidedogs.org.sg
