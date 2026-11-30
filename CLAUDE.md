# art-site — Robin Peutlschmid's personal site

## What this is
A Hugo static site using the Blowfish theme, deployed to GitHub Pages via GitHub Actions.
Live at: https://www.robinpeutlschmid.cz

## Project structure
- `config/_default/` — all site configuration (hugo.toml, languages.en.toml, menus.en.toml, params.toml, markup.toml)
- `content/journal/` — art journal entries as page bundles (symlinked from Obsidian vault on E: drive, synced via sync-journal.sh)
- `content/portfolio/` — portfolio entries divided into films/, vfx/, blender/, gamedev/ (symlinked from Obsidian vault on E: drive, synced via sync-portfolio.sh)
- `content/about.md` — about page
- `assets/img/` — site-level images (profile photo etc.)
- `layouts/` — custom template overrides and shortcodes
- `static/` — favicon and other verbatim-copied files
- `themes/blowfish/` — git submodule, never edit directly
- `.github/workflows/hugo.yaml` — GitHub Actions deploy workflow

## Hugo version
Extended edition, currently 0.163.3. Must be Extended for WebP image processing.

## Theme
Blowfish (https://blowfish.page). Installed as git submodule at themes/blowfish.
- Never edit files inside themes/blowfish/ — changes get wiped on theme updates
- Override theme behavior via config/_default/ or layouts/ only
- Theme config docs: https://blowfish.page/docs/configuration/

## Key config facts
- baseURL: https://www.robinpeutlschmid.cz/
- defaultContentLanguage: en
- colorScheme: film (custom warm sepia scheme in `assets/css/schemes/film.css`), defaultAppearance: dark
- Homepage layout: profile
- Taxonomies: tags, categories, series, worlds (custom, for Onen Svět worldbuilding)
- JSON output on home required for Blowfish search to work

## Film strip styling
- The whole site is styled as an aged sepia film strip down the middle of a black page; it all lives in `assets/css/custom.css` (CSS-only: sprocket holes are SVG masks; grain, dust, dirt and scratches are SVG feTurbulence data URIs in `--film-*` custom properties, no image files). The page background is a random portfolio image, lens-blurred (bokeh) and swaying like a handheld camera (`body::before`: separate `film-bg-sway`/`-tilt`/`-breath` animations on translate/rotate/scale with non-matching cycle lengths so the motion never visibly loops; off under reduced motion; vignette + grain in `body::after`). The background images are built by `layouts/partials/film-bg-images.html` (partialCached), LANDSCAPE portfolio images only (>1.2:1; currently 9): each portfolio entry's image is LENS-BLURRED AT BUILD TIME with Hugo image filters at 640px (gamma down, average 18 PNG copies offset over a disc via Overlay+Opacity running average, small Gaussian, gamma up), then Lanczos-upscaled to 1280px — no CSS blur at all. Keep all overlays in ONE `.Filter $filters` call: chaining 18 separate Filter calls encodes every intermediate and made fresh builds take minutes (now ~30s fresh; the deploy workflow has no resources cache, so CI pays that on every push). Don't shrink the output: browser-stretching a small image full-screen looks blocky. The overlay layers must be PNG: Opacity on a JPEG flattens onto white and washes the result out; `layouts/partials/extend-head-uncached.html` embeds it and an inline head script picks one per page load into `--page-art` (first image as no-JS fallback). Body is transparent; the strip base is translucent (alpha ~0.18 base, 0.15–0.7 across the gradient) so the background glows through, while holes and grime stay opaque. An earlier "light table" glow background is in git history (commit 453b14f). Light mode is not styled separately — the site is dark-only for now
- The strip mimics a PROJECTION PRINT (positive), not a negative: everything is near-black EXCEPT clear windows where posts sit. The film material (dark base, dirt, grime, sheen, waviness) lives on the strip's `::before` (z-index -1); `extend-footer.html` measures every `.film-frame` and cuts an exact rounded-rect window for it out of that layer via `--film-frame-mask`. That same `::before` mask also cuts the sprocket holes. NEVER put a mask (or filter/blend) on the strip wrapper itself: it contains all page content, and Firefox (Android) then re-renders the whole page offscreen and masks it on the CPU on every scroll repaint — very laggy, strip stays unpainted until scrolling stops (diagnosed with a temporary ?fx= toggle switch). Pages without frames (single posts) are dark throughout; without JS the whole strip is dark. Frame lines are solid 10px black bars again — the frame-line cut-out code in extend-footer.html is kept but disabled (`CUT_FRAME_LINES = false`). The uniform `--film-dirt` blotch layer was removed from the strip and its grain overlay lowered so the window stays clear. Frames/photos have no dark outline lines (user rejected them). An orange-mask (colour negative) version was tried and rejected
- Scale is set by `--film-width` (strip width; 100% = exactly the header bar content width, since header and body share the same max-w-7xl + padding container) and `--film-edge` (perforated edge, 90px desktop / 40px mobile); frame separation is the `.film-stack` gap
- The strip is the wrapper `div` around `<main>` + footer (`body > div:has(> #main-content)`), starting at the very top of the page. There is NO top bar: `layouts/_default/baseof.html` (override of the theme's; only change) drops the header and instead renders `header/basic.html` (title, menu, search) inside the strip's first frame — on home inside `.film-intro` (`home/profile.html`), elsewhere in its own short frame `.film-frame.film-intro.film-nav`.
- REAL HOLES: the sprocket perforations (and optional frame-line gaps) are cut out of the strip's film-material layer (`::before`) with a CSS mask (layers XOR/`exclude`d from a full layer), so the moving background shows through. Sprocket holes are static CSS (`--film-perf` left, mirrored `--film-perf-r` right). Frame-line slits are measured by the script in `layouts/partials/extend-footer.html`: it puts each `.film-line`'s exact rectangle (same size as the old dark line) into `--film-gap-mask` (re-measured via ResizeObserver) and adds `html.film-gaps`, which hides the line. The same script creates and positions two cast-shadow layers behind the strip (the strip's own mask clips any shadow it draws itself): `.film-shadow` (broad, soft, offset) and `.film-shadow--contact` (tight, dark, right edge only). The broad one is masked (`--film-shadow-mask`) out of the picture area — under the translucent film it only darkened the cards. Faint light/dark bands down the strip (repeating every 1450px) suggest gentle surface undulation. Keep background zoom low: `body::before` overscan is 60px and sway scale ≤1.035 — more read as "too zoomed in". Depth also comes from `--film-sheen`, a faint diagonal gloss with `background-attachment: fixed` on the strip and frames, so they slide under it while scrolling. (A bevel/emboss-rim version was tried and rejected.) Without JS only the sprocket holes are cut and the lines show
- The top frame (`.film-intro`) runs off the top of the page (square top corners). Cast-shadow layers are cut 60px short of the strip's end — their downward transform otherwise extends the page's scroll height past the film (empty gap at the bottom). Post pages: `.article-content` (text + embeds) and `#single_header` span the full picture area of the strip (max-width removed; iframes/lite-youtube/video forced to 100% width); portrait images are centered in it. EVERY raster post image gets `class="film-frame film-post-frame"` on its figure (render-image.html); portrait/square ones (not >1.2:1) also get `film-post-frame--tall` = image centered in the frame, max 80vh tall. Frames break out to the full picture-area width (`#main-content` is a size container; `width: 100cqw`) and, being `.film-frame`s, get their own clear window
- Every card is preceded by a `.film-line` (dark frame-line bar spanning the picture area), emitted by `featured-card.html` itself — so the first one also separates the cards from the page intro. On the home page the profile + portfolio intro text are wrapped as their own frame (`.film-frame.film-intro` in `home/profile.html`)
- Cards are full-width "frames" (`.film-frame`) stacked in one column (`.film-stack`); the journal list also renders entries with `portfolio/featured-card.html` (dated posts show their date)
- `.film-grain` adds grain + vignette concentrated in the corners: card images, markdown images (render-image.html wraps each img in a span), and article hero images (via `:has` CSS)
- Frame effects: rounded "gate" corners (frame 16px, image 11px), frame vignette (`.film-frame::after`), and a warm sepia/contrast `filter` on frame + post images
- Photo overlays on every `.film-grain` (and hero figure): `::before` = dirt layer (normal blend: `--film-chips-photo` angular flakes, `--film-grit`/`--film-grit-dark` fine specks, `--film-scratches` bundles of vertical streaks); `::after` = grain layer (overlay blend: grain, light leak `--film-leak`, corner vignette, gate edge; flickers, disabled under `prefers-reduced-motion`). Leak and debris position (`--film-debris-pos`) vary per frame via `article.film-frame:nth-of-type(3n+…)`. The strip background carries `--film-chips`, grit, scratches and `--film-grime` (edge-weighted ragged dark grime)
- The chip/grit/scratch/grime textures are GENERATED, not hand-edited: `python3 scripts/film-textures.py assets/css/custom.css` rewrites those `--film-*` variables in place (seeded, so re-running is a no-op; change seeds/counts in the script to reshuffle or tune density). Dirt was deliberately made angular, clustered and heavy-tailed in size to match an aged-film reference — round evenly-spread noise dots read as "stars"
- Headless Chrome screenshots of this site need `--run-all-compositor-stages-before-draw --virtual-time-budget=10000`, otherwise lazy card images often render blank
- Prefer plain CSS in custom.css over new Tailwind classes in layouts — the theme ships precompiled Tailwind, so classes it doesn't use itself (e.g. `gap-8`) silently do nothing

## Image pipeline (performance)
- ALL raster images go through `layouts/partials/img/responsive.html`: WebP q75 srcset (480/800/1200/1600, never upscaled; hero adds 2000), width/height attrs, fallback src ≈800px, and a ≤2400px WebP q80 for `data-zoom-src` (never the original). Used by cards (`featured-card.html`), markdown images (`render-image.html`), the hero (`layouts/partials/hero/big.html`, override of the theme's — eager + fetchpriority high) and the profile photo. SVG/GIF pass through untouched
- `feature-image.html` returns a dict `{res, url}` (resource, or hotlinked URL), not a URL string
- `sizes`: frames span the picture area (~800 CSS px max) → `(min-width: 1024px) 800px, 92vw`; portrait post images are capped at 80vh, so their sizes is `min(800px, 92vw, calc(80vh * aspect))`
- EXIF AutoOrient only runs on JPEG/TIFF (PNGs have no orientation; a full-size re-encode of 12 MB PNGs was pure waste)
- `[imaging.webp] method = 4` (hugo.toml): WebP at Hugo's default method 2 was LARGER than JPEG q75 on the noisy iPhone photos; AVIF q50 is smaller still but much slower to encode
- `cascade.build.publishResources = false` (hugo.toml): only bundle files a template links to are published (output went 549 MB → ~90 MB; GitHub Pages limit is 1 GB). A file you want downloadable must be referenced via .RelPermalink (shortcodes/render hooks do this)
- Remaining published originals are only the cover images referenced by the theme's og:image/twitter:image (Hugo's internal opengraph template)
- The random background image is preloaded from the head script (it's a CSS-variable background, otherwise discovered late)
- CI caches Hugo's cacheDir + resources/_gen (`actions/cache`, HUGO_CACHEDIR=.hugo_cache); a fresh build is ~2+ min, cached builds only encode new images

## Content conventions
- Journal entries: page bundles (folder + index.md + images co-located)
- Front matter format: YAML (---), not TOML (+++) — Obsidian compatibility
- Images must be in the page bundle or assets/, NOT static/ — static/ skips Hugo's image pipeline
- draft: true = local preview only, draft: false = published on next push
- featureimage field sets the card thumbnail on list pages

## Portfolio layout
- Custom templates (not theme default): `layouts/portfolio/list.html` (root — 4 category cards) and `layouts/portfolio/category.html` (per-category — large entry cards), sharing `layouts/partials/portfolio/{featured-card,grid}.html`
- The portfolio root is shown on the **home page**: `layouts/partials/home/profile.html` (override of the theme partial) renders the root's intro text + category grid under the profile header. `content/portfolio/_index.md` has `build.render: never`, so `/portfolio/` itself isn't rendered; `content/_index.md` aliases `/portfolio/` → `/`. `layouts/portfolio/list.html` is therefore currently unused. The "Portfolio" menu entry points to `/`.
- Main-menu active highlighting: `layouts/partials/header/components/{desktop,mobile}-menu.html` (overrides) mark the current entry with `is-active`, styled in `assets/css/custom.css`. A menu entry with `params.section` is active on the home page and anywhere in that section; others use Hugo's IsMenuCurrent/HasMenuCurrent.
- `content/portfolio/_index.md` is the root; `content/portfolio/{films,vfx,blender,gamedev}/_index.md` are category pages
- Each category `_index.md` needs `layout: category` in front matter to pick up category.html (type stays "portfolio" for all descendants, so `layout:` is what selects the template)
- Category order on the root page is controlled by `weight` on each category's `_index.md` (films=10, vfx=20, blender=30, gamedev=40)
- Case study entries (e.g. `content/portfolio/films/odraz/`) are plain page bundles with no layout override — they use the theme's default `_default/single.html`
- Entry order within a category is controlled by `weight` on each entry (lower = shown first) — use this to put strongest work up top
- `description` front matter is used for the card blurb (root cards and category entry cards); falls back to `.Summary` if omitted
- Video embeds go inline in the entry body via theme shortcodes, not front matter: `{{< youtubeLite id="VIDEO_ID" label="..." >}}` for YouTube, `{{< video src="clip.mp4" >}}` for self-hosted files. The `_Templates/portfolio_entry.md` Obsidian template already includes a placeholder `youtubeLite` line (id="VIDEO_ID") to fill in or delete per entry
- Pinning: any portfolio page (root `_index.md` or a category `_index.md`) can pin arbitrary pages to the top of its grid via a `pinned` front-matter list of page refs, e.g. `pinned: ["/journal/TheGardenBath", "/journal/AnotherFishInTheSea"]`. Pinned cards render first (in list order), then normal children by weight; a pin that is also a real child is de-duped. Resolved by `layouts/partials/portfolio/resolve-pinned.html` — unresolvable refs are skipped with a build warning, not a failure. Since edits to category `_index.md` are done in the repo (not synced from Obsidian), pins live in git. Note: page refs with spaces work (e.g. `- /portfolio/blender/The Return`).
- Card feature images are resolved by `layouts/partials/portfolio/feature-image.html`, in order: `featureimage` front matter → a bundle image named `*feature*`/`*cover*`/`*thumbnail*` → the first image in the bundle. Journal posts (no `featureimage`) therefore show their first bundle image.
- Category cards on the root have no image of their own (a category `_index.md` is a branch bundle whose folder holds no images), so they **borrow** the image of their top entry — first pinned entry if any, else top entry by weight. To give a category a dedicated cover instead, drop a `cover.jpg` into the category folder (matched by the `*cover*` rule) — do NOT set `featureimage: cover.jpg` without the file present, that was the original bug. gamedev currently has no entries, so its card stays imageless until it gets an entry or a `cover.jpg`.

## Workflow
1. Write journal entries in Obsidian on Windows (E:\Dokumenty\PersonalProjects\Obsidian\Robin\Art Journal)
2. Run ./sync-journal.sh to sync, commit, and push — GitHub Actions deploys automatically
3. Write portfolio entries in Obsidian on Windows (E:\Dokumenty\PersonalProjects\Obsidian\Robin\Portfolio), one folder per entry inside films/, vfx/, blender/, or gamedev/ — use the _Templates/portfolio_entry.md template (title, description, featureimage, weight, draft)
4. Run ./sync-portfolio.sh to sync, commit, and push
5. For config/layout changes, or editing category framing text (content/portfolio/*/_index.md): edit directly in WSL, git add/commit/push manually

## Git
- Remote: https://github.com/RobinPeutlschmid/art-site
- Default branch: master
- themes/blowfish is a git submodule — stage with care, never edit inside it
- public/ and resources/_gen/ are gitignored (build output)
- content/.obsidian/ is gitignored

## Known gotchas
- Hugo TOML is case-sensitive and fails silently on typos — always run hugo server to validate
- Images in static/ are NOT processed (no WebP, no resize) — use assets/ or page bundles
- Theme updates via: git submodule update --remote --merge
- Do not run apt install hugo — the apt version is outdated and not Extended
- The sync-journal.sh script excludes _Templates/ and .obsidian/ from rsync
- The sync-portfolio.sh script additionally excludes _index.md from rsync, so it never deletes the category index pages (content/portfolio/*/_index.md) — those are edited directly in the repo, not from Obsidian
