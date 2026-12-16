# StateHopper

Hop, don't jump. Free tools that help Americans choose a new state and town, try it before moving, and always keep a way home. Sister site to ExpatHopper.

**Status:** being built, before launch. Every page is `noindex` and `robots.txt` blocks crawlers while `PRELAUNCH = True` in `scripts/build.py`. statehopper.com still serves the old licensing site until launch day.

## How it's built

- Static site, no build step on Cloudflare. Cloudflare Pages: framework preset None, build command empty, output directory `/`.
- `python3 scripts/build.py` writes every page from the templates in that script. Commit the generated HTML.
- Look: the shared Hopper design system, plus StateHopper's license-plate look in `assets/plates.css` and `scripts/plates.py` (pending a design-system proposal). `assets/style.css`, `assets/airmail.css`, `assets/site.js`, the favicons and `logo-512.png` are copied from ExpatHopper. Don't add new colors, fonts or styles here; change the design system first so both sites stay matched.
- When a file in `assets/` changes, bump `ASSET_V` in `scripts/build.py` and rebuild (Cloudflare caches assets).
- Photos: real photos of the actual place, recorded in `data/photos.json` with photographer, source page, license and the place the photo is tagged with.
- Every figure must link to its source and show when we last checked it.

## Working rules

- Every change goes on a branch with a preview link first. Nothing is merged to `main` without Alistair's yes for that change.
- Decisions and the handover live in the StateHopper Claude project: `claude/decisions.md` and `claude/handover.md`.
