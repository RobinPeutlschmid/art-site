# art-site — Robin Peutlschmid's personal site

## What this is
A Hugo static site using the Blowfish theme, deployed to GitHub Pages via GitHub Actions.
Live at: https://www.robinpeutlschmid.cz

## Project structure
- `config/_default/` — all site configuration (hugo.toml, languages.en.toml, menus.en.toml, params.toml, markup.toml)
- `content/journal/` — art journal entries as page bundles (copied from the Obsidian vault on the E: drive by ./publish)
- `content/portfolio/` — portfolio entries divided into films/, vfx/, blender/, gamedev/ (copied from the Obsidian vault on the E: drive by ./publish)
- `content/about.md` — about page
- `assets/img/` — site-level images (profile photo etc.)
- `layouts/` — custom template overrides and shortcodes
- `static/` — favicon and other verbatim-copied files
- `themes/blowfish/` — git submodule, never edit directly
- `.github/workflows/hugo.yaml` — GitHub Actions deploy workflow

## Hugo version
Extended edition, currently 0.163.3. Must be Extended for WebP image processing.

## Theme
Blowfish is still installed as a git submodule (themes/blowfish) but only supplies leftovers: RSS, sitemap, robots and rarely used shortcodes. Every page template, the CSS and the JS are our own. Never edit files inside themes/blowfish/.

## Key config facts
- baseURL: https://www.robinpeutlschmid.cz/
- defaultContentLanguage: en
- pluralizeListTitles = false
- Taxonomies: tags, categories, series, worlds (custom, for Onen Svět worldbuilding)
- No site search (removed in the redesign)
- `static/vfx/` is a separate unlisted app (VFX log) served at /vfx/. Leave it alone and do not link to it

## Design ("grading room with the lights off")
Direction agreed with Robin, made with the unslop skill. Goal: represent Robin as a "VFX generalist with a focus on 3D" while studying. English only. The old film-strip design is in git history before the redesign.
- True black page and untinted greys, so nothing shifts the colour of the work and black bars baked into film stills vanish. NEVER put grain, dirt, filters, tints or crops on the work
- One accent, amber `--edge`, only for edge numbers, the wipe line and focus outlines. Text typeface: Plus Jakarta Sans (Robin's choice, self-hosted in assets/fonts), weights 400/500, plus Recia Medium for h1 and block headings. Recia's licence (ITF FFL) allows self-hosting on the site but NOT putting the file in a public repo, so `partials/site/title-font.html` downloads it from Fontshare at build time. Never commit it, subset it or convert it
- Signature: film "edge print" (entry title + still number) running up the right side of each still
- Styles in `assets/css/site.css`, behaviour in `assets/js/site.js` (video, wipe, large view). No Tailwind
- `.row` = justified rows: items grow by aspect ratio (`--ar`), so a row shares one height with nothing cropped. Used for covers (`partials/portfolio/cards.html`) and stills
- Home (`layouts/index.html`): reel and selected work come from `reel` and `pinned` in `content/_index.md`
- Entries (`_default/single.html`): title, description, optional credits from front matter (`role`, `tools`, `team`, `models`, `festival`, `year`, text or list), wipe, content. `partials/entry-content.html` lifts images/videos out of paragraphs and groups neighbouring images into rows
- Wipe (`partials/wipe.html`) appears by file name alone: `final*` (or `after*`) plus any of `clay*`, `wire*`, `plate*`, `before*` in the entry folder, same frame size. A `clay_fit.png` style name (screenshot scaled and padded to the final frame) wins over the raw file. Several shots in one entry: `NAME_before` + `NAME_after` pairs, in name order
- Video (`partials/video.html`): local poster (the entry's cover), YouTube only loads on click. A bare YouTube link on its own line works the same as `youtubeLite`
- About page: everything is front matter in `content/about.md`, rendered by `layouts/_default/about.html`
- The repo is PUBLIC and the vault may hold a CV with a phone number: PDFs are excluded in ./publish and .gitignore
- Missing images and an unfilled `VIDEO_ID` are left out of the page with a build warning
- Headless screenshots: lazy images often render blank; test on a copy with loading=lazy replaced by eager

## Image pipeline (performance)
- ALL raster images go through `layouts/partials/img/responsive.html`: WebP q75 srcset (480/800/1200/1600, never upscaled), width/height attrs, and a <=2400px WebP q80 for the large view (never the original). SVG/GIF pass through untouched
- AVIF was tested on five site images (Hugo q60 vs WebP q75): about 20% smaller on photos, larger on renders. Not worth it
- og:image is a <=1200px JPEG made in `partials/site/head.html`
- `feature-image.html` returns a dict `{res, url}` (resource, or hotlinked URL), not a URL string
- EXIF AutoOrient only runs on JPEG/TIFF (PNGs have no orientation; a full-size re-encode of 12 MB PNGs was pure waste)
- `[imaging.webp] method = 4` (hugo.toml): WebP at Hugo's default method 2 was LARGER than JPEG q75 on the noisy iPhone photos; AVIF q50 is smaller still but much slower to encode
- `cascade.build.publishResources = false` (hugo.toml): only bundle files a template links to are published (output went 549 MB → ~90 MB; GitHub Pages limit is 1 GB). A file you want downloadable must be referenced via .RelPermalink (shortcodes/render hooks do this)
- CI caches Hugo's cacheDir + resources/_gen (`actions/cache`, HUGO_CACHEDIR=.hugo_cache); a fresh build is ~2+ min, cached builds only encode new images

## Content conventions
- Journal entries: page bundles (folder + index.md + images co-located)
- Front matter format: YAML (---), not TOML (+++) — Obsidian compatibility
- Images must be in the page bundle or assets/, NOT static/ — static/ skips Hugo's image pipeline
- draft: true = local preview only, draft: false = published on next push
- featureimage field sets the card thumbnail on list pages

## Portfolio layout
- `/portfolio/` ("Work" in the menu, `layouts/portfolio/list.html`) shows every entry grouped by category; `layouts/portfolio/category.html` is one category
- `content/portfolio/_index.md` is the root; `content/portfolio/{films,vfx,blender,gamedev}/_index.md` are category pages
- Each category `_index.md` needs `layout: category` in front matter to pick up category.html (type stays "portfolio" for all descendants, so `layout:` is what selects the template)
- Category order on the root page is controlled by `weight` on each category's `_index.md` (vfx=10, blender=20 titled "3D", films=30, gamedev=40 titled "Games")
- Entry order within a category is controlled by `weight` on each entry (lower = shown first) — use this to put strongest work up top
- `description` front matter is used for the card blurb (root cards and category entry cards); falls back to `.Summary` if omitted
- Video embeds go inline in the entry body via theme shortcodes, not front matter: `{{< youtubeLite id="VIDEO_ID" label="..." >}}` for YouTube, `{{< video src="clip.mp4" >}}` for self-hosted files. The `_Templates/portfolio_entry.md` Obsidian template already includes a placeholder `youtubeLite` line (id="VIDEO_ID") to fill in or delete per entry
- Pinning: any portfolio page (root `_index.md` or a category `_index.md`) can pin arbitrary pages to the top of its grid via a `pinned` front-matter list of page refs, e.g. `pinned: ["/journal/TheGardenBath", "/journal/AnotherFishInTheSea"]`. Pinned cards render first (in list order), then normal children by weight; a pin that is also a real child is de-duped. Resolved by `layouts/partials/portfolio/resolve-pinned.html` — unresolvable refs are skipped with a build warning, not a failure. Since edits to category `_index.md` are done in the repo (not synced from Obsidian), pins live in git. Note: page refs with spaces work (e.g. `- /portfolio/blender/The Return`).
- Card feature images are resolved by `layouts/partials/portfolio/feature-image.html`, in order: `featureimage` front matter → a bundle image named `*feature*`/`*cover*`/`*thumbnail*` → the first image in the bundle. Journal posts (no `featureimage`) therefore show their first bundle image.

## Workflow
1. Write journal entries in Obsidian on Windows (E:\Dokumenty\PersonalProjects\Obsidian\Robin\Art Journal)
2. Write portfolio entries in Obsidian on Windows (E:\Dokumenty\PersonalProjects\Obsidian\Robin\Portfolio), one folder per entry inside films/, vfx/, blender/, or gamedev/ — use the _Templates/portfolio_entry.md template (title, description, featureimage, weight, draft)
3. Run `./publish` (or double-click `publish.cmd` on Windows). It copies both vault folders, shrinks images over 2560 px (which also drops EXIF/GPS), lists changes and problems, opens a preview, and on "y" commits `content/`, pushes and waits for the deploy. The vault is never modified
4. `./publish` commits everything changed under `content/`, including `about.md`, the home page and category `_index.md` files. For config/layout changes: git add/commit/push manually

## Journal from the phone (/admin/)
- `static/admin/` is Sveltia CMS (journal only). It commits straight to master through the GitHub API, sign-in is a fine-grained token (this repo, Contents read/write) kept in the browser. New post directly: `/admin/#/collections/journal/new`. Unlinked and noindex, not secret
- The script is pinned with a checksum. To update: change the version and `integrity` in `static/admin/index.html` (`openssl dgst -sha384 -binary sveltia-cms.js | base64 -w0`)
- Photos picked there go to the `photos` front matter list, shown after the text by `partials/entry-content.html`. Shrunk to 2560 px WebP in the browser, EXIF/GPS removed
- Its commits start with "Web:". `./publish` relies on that (`web_files()`) to keep posts that are not in the vault, and website edits to posts unchanged in Obsidian. Changed in both: the Obsidian version wins, with a note
- `timeZone` in hugo.toml is needed: otherwise a post made just after midnight in Prague is "in the future" on GitHub and gets skipped

## Git
- Remote: https://github.com/RobinPeutlschmid/art-site
- Default branch: master
- themes/blowfish is a git submodule — stage with care, never edit inside it
- public/ and resources/_gen/ are gitignored (build output)
- content/.obsidian/ is gitignored

## Status (2026-12-22)
Done and live: broken image fix, full redesign, About page, Recia titles, Noir Blood Bath wipe, "Need A Hand?" (folder `blender/The First Hand Shake`) second on the home page, `./publish`.

Open, waiting on Robin:
- First real run of `./publish` (so far tested on a copy only). Expect one small change: an empty `role:` in the journal entry TheGameIsDone
- Judgement: fill in the YouTube `VIDEO_ID` or delete the line
- Le Chat Noir: add the missing `cover.png` or delete the line
- Noir Blood Bath: older stills have "[WIP]" text burned in, clean exports needed
- Glitcher: grey text box instead of a cover, on purpose for now
- Credits (`role`, `tools`...) missing on Brothers and vfx/Odraz
- New showreel planned for summer 2027: change `reel.id` in `content/_index.md`

Decided against: a colour grading before/after entry (Robin does not want to show that film), Czech version, site search, AVIF.

## Known gotchas
- `./publish` is plain Python with no packages; Hugo does the image resizing. Originals published before it existed stay full size in git. Test it on a clone with `ART_VAULT=/path/to/copy ART_NO_BROWSER=1`
- Hugo TOML is case-sensitive and fails silently on typos — always run hugo server to validate
- Images in static/ are NOT processed (no WebP, no resize) — use assets/ or page bundles
- Theme updates via: git submodule update --remote --merge
- Do not run apt install hugo — the apt version is outdated and not Extended
- `./publish` skips _Templates/, .obsidian/ and _index.md, so it never deletes the category index pages (content/portfolio/*/_index.md) — those are edited directly in the repo, not from Obsidian
