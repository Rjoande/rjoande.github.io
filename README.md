# rjoande.github.io — mods hub (GitHub Pages), forum banners and signature

Repo `Rjoande/rjoande.github.io`, cloned in `E:\Giochi\KSP\Mods\_mods-hub\`.
It is maintained by **000_MASTER**, working directly here (decided on
2026-12-20; before that it lived in `000_MASTER\tools\mods-hub\` with a
robocopy mirror). Commits and pushes are the author's.

Layout:

- `docs/` — **the published site** (GitHub Pages: `main`, folder
  `/docs`): `index.html`, `.nojekyll`, `covers/`, `banners/`, `hero.jpg`, `og.jpg`. It is
  generated, never edited by hand;
- root — tools and data: `build.py`, `make_covers.py`,
  `make_banners.py`, `make_hero.py`, `make_forum_blocks.py`, `template.html`, `mods.json`,
  `covers.json`, `banners.json`, `you-may-also-like.json`, `art/`;
- local only (`.gitignore`): `sources/` (copies of the cover sources,
  ~84 MB), `prove/`, `forum-blocks.html`.

A single data file, `mods.json`, produces:

- `docs/` — the static site for `https://rjoande.github.io/`;
- `signature.txt` — the forum signature, grouped by family, with the
  "» All my mods" link to the hub.

Started on 2026-12-20 (MASTER worklog, entries 66–69). Page text and this
README are in English.

## Commands

```
python E:\Giochi\KSP\Mods\_mods-hub\build.py
python E:\Giochi\KSP\Mods\_mods-hub\build.py --offline
```

Without `--offline` the script reads through `gh` the newest release of
every repo, **pre-releases included** (tag, date, beta if it is a
pre-release or its name contains "beta"; the Download link points to that
release), and the CKAN state (identifier found in `KSP-CKAN/CKAN-meta` →
**CKAN** badge; missing → **CKAN soon**; empty list → no badge). On the
published page the versions also update by themselves: the browser reads
the releases again from the GitHub API (6-hour cache); if that fails, the
build values stay. The CKAN state changes only with a new build.

Besides the family filters, the **On CKAN only** switch shows only the mods
with the CKAN badge (it combines with the family; the count is the build's).

On the right, the **Details** switch (remembered between visits) shows on
every card the content tags and the download size. The tags follow a fixed
order of importance (Plugin, Config, Models, Textures, Scripts, Audio,
KSPedia): the build derives them from which file types are in `GameData/`
of the repo at the release tag, not from how much they weigh (`.dll`,
`.cfg` outside `Localization/`, `.mu`, `.dds/.tga/.mbm/.jpg`, `.lua/.ks`,
`.wav/.ogg`, `.ksp`; PNG, `.version` and text files do not count). The
size is that of the release zips (several zips: separated by " / "), also
read again by the browser. The build prints the tags used for every mod
and flags the mods with no `GameData` in the repo (decided on 2026-12-21).

The same block shows the **development state** (standard-mod §4.3): a bar
with the items done (`CHANGELOG.md`: `## vX.Y.Z` sections and
`[Unreleased]`, except `### Fixed`) against the items planned
(`ROADMAP.md`: `## Next`, striped, and `## Later`), plus a label:
*Active development* if Next has items, *More planned* if only Later has
any, *Feature-complete* if nothing is planned (`- Nothing planned.` does
not count). Both files are read from the `dev` branch, where the roadmap
lives, and from the default branch if there is no `dev`; a mod without
`ROADMAP.md` shows no bar. The state changes only with a new build.

## `mods.json`

- `groups`: the families, in page and signature order; `label` for the
  page, `sig` for the signature.
- `mods`: one entry per mod, in order within its family.
  - `id`: file name of the cover (`docs/covers/<id>.jpg|png|webp`);
  - `name` for the page, `sig` for the signature (today the signature
    labels chosen on 2026-12-20);
  - `thread`, `repo`, `ckan` (list of identifiers: `[]` if it does not go
    on CKAN); `thread: null` for a mod without a thread of its own
    (StockNames): the main link and the signature point to the repo, no
    "Forum thread" link;
  - `license`: `null` where it is unclear (APIP, NASA Countdown);
  - `banner_fallback`: imgur URL of the banner used in the first posts
    (found on the forum on 2026-12-20), used while the cover is missing;
    `null` for Station Decommission, which has no banner;
  - `cover_focus` (optional): CSS `object-position` of the cover, for
    example `"50% 30%"`, if the 2:1 crop moves the subject;
  - `blurb`: one sentence, from the repo and `.netkan` descriptions;
  - `content` (optional): list of tags that replaces the computed ones,
    in the wanted order (today KSO, KSPedia, NASA Countdown).
- `previews`: the previews of the *On the drawing board* section, at the
  bottom of the page (decided on 2026-12-21). A **hand-curated** list: the
  build does not read `Ideas.md`. Only new mods go here; the future of an
  existing mod belongs in its `ROADMAP.md`. Ideas for personal use,
  private projects and work on other authors' mods (TweakScale, Hangar
  Extender) stay out. Fields: `id`, `name` (working title), `stage`
  (`idea`, `research`, `design`, `development`, like the incubator
  phases), `blurb`, `related` (ids of mods in `mods`, optional), `link`
  (optional, for example a forum discussion). A public mod with no release
  yet (today Fishbowl) sits here with `stage: development` and `link` to
  the repo; at its first release it moves to `mods`. The section shows only
  with the *All* filter and without *On CKAN only*, and is left out of the
  counts.

A new mod: an entry in `mods.json`, its cover (`covers.json`,
`make_covers.py`), its banner (`banners.json`, `make_banners.py`),
`build.py`; then commit and push (author) and the signature from
`signature.txt`.

## Covers and banners

Two different images per mod (decided on 2026-12-20):

- **forum banner** (200x100, with the name): stays in the first posts,
  where it is the only thing that identifies the mod;
- **hub cover** (`docs/covers/<id>.jpg`, 800x400, 2:1, **no text**): the
  card already has name and description, so the cover shows the mod
  (screenshot, interface, mascot). Subject in the middle.

Without a cover the page uses the forum banner; without either, the name.
The build lists the missing covers.

The cover sources are **copies owned by the hub** in `sources/`: the hub
does not depend on the mod folders, which may move or delete their files.
`covers.json` gives for every mod the file in `sources/`, where it was
copied from (`origin`, path under `Mods\`), the centre of the 2:1 crop
(`center`, 0..1: `[0.5, 0.0]` = aligned to the top) and `pixel` for pixel
art.
`overlays` (optional) places one or more interface screenshots over the
cover, also copied into `sources/`: `box` = `[x, y, width]` as fractions
of the cover, with rounded corners, a thin border and a shadow (example:
KRILL, the mod's window over the illustration).

```
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py krab elk
python E:\Giochi\KSP\Mods\_mods-hub\make_covers.py --import
```

`--import` copies into `sources/` the missing `origin` files (it never
overwrites): to change an image, remove the old copy, update
`covers.json` and run it again. The covers in `docs/covers/` are always
rebuilt from `sources/`, never by hand. `provino.jpg` (candidates of
2026-12-20) and `copertine-prova.jpg` (the current covers side by side)
are only for choosing.

`make_covers.py` can also crop the source (`crop`), clean it (`clean`:
filled rectangles, and lines erased by interpolating the pixels on either
side) and crop the overlays: full format in the docstring.

**Trials** (`prove/`): same format in `prove/covers-prove.json`, output in
`prove/`, not seen by the site:

```
python make_covers.py --config prove/covers-prove.json --out prove
```

An approved trial moves into `covers.json` (same entry) and is rebuilt
with `make_covers.py`. `prove/prove-affiancate.jpg` shows them together.

As of 2026-12-20 all 16 mods have a cover. The author's artwork is in
`art/` (`NCD.jpeg`, `RB.jpeg`). StockNames: a GitHub-style diff of the
`JNSQKerbin` → `Kerbin` rename (real lines of
`JNSQ-Reborn/Bodies/Kerbin.cfg`), generated by
`art/make_stocknames_diff.py` into `art/StockNames-diff.png`. KSO: full
screenshot of Taranis with the results window enlarged (kept this way by
the author on 2026-12-20).

## Header and link preview

`make_hero.py` derives from a screenshot of the real install (copy in
`sources/hero-shuttle-dawn.png`; origin and crops in the script's `HERO`
dictionary):

- `docs/hero.jpg` (2400x600, no text): header background; title and
  subtitle are HTML, over two gradients from the template (dark on the
  left, towards the page background at the bottom); on mobile the image
  shifts to the right;
- `docs/og.jpg` (1200x630, with title): preview of shared links
  (`og:image`, `twitter:card`).

Chosen on 2026-12-21: dawn seen from the shuttle cabin (screenshot1 of
2026-12-21). To change it: new copy in `sources/`, update `HERO`, run
`make_hero.py`, then `build.py`.

## Forum banners

The banners of the "You may also like..." sections of the first posts
(200x100) are served by the hub, `https://rjoande.github.io/banners/<id>.png`
(decided on 2026-12-20): the forum embeds images from their original URL,
without copying them (verified that day), so replacing a file updates every
thread (GitHub Pages cache: 10 minutes). **Ids and paths never change
again**: every thread links them.

`make_banners.py` derives them from the covers (`docs/covers/<id>.jpg`):
black gradient at the bottom, white title, optional orange subtitle,
square corners; texts in `banners.json`. Rebuild them after changing a
cover:

```
python E:\Giochi\KSP\Mods\_mods-hub\make_banners.py
python E:\Giochi\KSP\Mods\_mods-hub\make_banners.py krab elk
```

Pairings per thread are in `you-may-also-like.json` (`now` = forum, `new` =
proposal); `make_forum_blocks.py` writes `forum-blocks.html` (local, not
published): one block per thread with the forum structure (H4, centred
paragraph of clickable banners, link to the hub) and a **Copy** button
that copies the block as formatted text.

The old imgur banners (`banner_fallback` in `mods.json`) remain only as
the page's fallback.

## Publishing (author)

Every update: MASTER regenerates `docs/` with the scripts, then the author
commits and pushes to `main`. Pages serves `main` / `docs` (Settings →
Pages → Deploy from a branch); public addresses do not depend on the
folder (`/covers/…`, `/banners/…`).

**Coexistence with project Pages** (verified on 2026-12-20 with the
GitHub API): the only other repo with Pages is RealBattery, a project page
at `https://rjoande.github.io/RealBattery/` (`gh-pages` branch, no custom
domain). The user site takes the root and project pages keep their paths.
Rules:

- never create in `docs/` a folder named after a repo that has Pages
  (today `RealBattery/`), as it would overlap the project page's path;
- do not give the user site a custom domain (`CNAME`) without thinking it
  through: project pages would follow it and change address.
