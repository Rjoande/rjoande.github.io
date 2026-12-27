"""Build the mods hub (GitHub Pages) and the forum signature from mods.json.

Usage:
    python build.py            # reads releases and CKAN state through `gh`
    python build.py --offline  # no network: versions and CKAN state left out

Output:
    docs/index.html, docs/.nojekyll  -> the published site (GitHub Pages serves main /docs)
    signature.txt                    -> forum signature, grouped
"""
import argparse
import datetime
import html
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE / "docs"


def gh_json(path):
    """GET a GitHub API path through `gh`; None when it fails (404, no gh)."""
    try:
        out = subprocess.run(["gh", "api", path], capture_output=True,
                             text=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if out.returncode != 0:
        return None
    return json.loads(out.stdout)


def gh_raw(path):
    """Raw text of a repository file through `gh`; None when it fails."""
    try:
        out = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", path],
                             capture_output=True, text=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout if out.returncode == 0 else None


def repo_file(owner, repo, name):
    """A file from `dev` (where ROADMAP.md lives, standard-mod §4.3), else the default branch."""
    return (gh_raw(f"repos/{owner}/{repo}/contents/{name}?ref=dev")
            or gh_raw(f"repos/{owner}/{repo}/contents/{name}"))


def count_items(text, sections):
    """Top-level bullets per `## ` section; `sections(title)` names the bucket or None.
    Bullets under `### Fixed` and the placeholder "Nothing planned." are not counted."""
    counts, bucket, fixed = {}, None, False
    for line in text.splitlines():
        if line.startswith("## "):
            bucket, fixed = sections(line[3:].strip()), False
        elif line.startswith("### "):
            fixed = line[4:].strip().lower() == "fixed"
        elif bucket and not fixed and line.startswith(("- ", "* ")):
            if line[2:].strip().rstrip(".").lower() != "nothing planned":
                counts[bucket] = counts.get(bucket, 0) + 1
    return counts


def dev_state(owner, repo):
    """Development state from CHANGELOG.md (done: released versions and [Unreleased])
    and ROADMAP.md (Next, Later); None without a roadmap."""
    roadmap = repo_file(owner, repo, "ROADMAP.md")
    if roadmap is None:
        return None
    plan = count_items(roadmap, lambda t: t.lower() if t.lower() in ("next", "later") else None)
    log = repo_file(owner, repo, "CHANGELOG.md") or ""
    done = count_items(log, lambda t: "done" if t.startswith("v") or "unreleased" in t.lower() else None)
    return {"done": done.get("done", 0), "next": plan.get("next", 0), "later": plan.get("later", 0)}


def release_info(owner, repo):
    # Newest published release, pre-releases included (shown as beta):
    # releases/latest skips them (TimeForScience 0.3.0 on 2026-12-20).
    rels = gh_json(f"repos/{owner}/{repo}/releases?per_page=5") or []
    rel = next((r for r in rels if not r.get("draft")), None)
    if not rel:
        return None
    name = rel.get("name") or rel.get("tag_name") or ""
    return {
        "tag": rel.get("tag_name", ""),
        "date": (rel.get("published_at") or "")[:10],
        "beta": bool(rel.get("prerelease")) or "beta" in name.lower(),
        "sizes": [a["size"] for a in rel.get("assets", []) if a.get("size")],
    }


# Content tags, in fixed order of importance: a tag appears when its file type is in
# GameData/ at the release tag; how much it weighs does not matter.
# `content` in mods.json replaces the computed list (a mod whose GameData is not in the repo).
CONTENT_TAGS = [
    ("Plugin", "Compiled plugin (DLL)"),
    ("Config", "ModuleManager patches and config files"),
    ("Models", "Part, prop or IVA models"),
    ("Textures", "Texture files"),
    ("Scripts", "Lua or kOS scripts"),
    ("Audio", "Sound files"),
    ("KSPedia", "KSPedia pages (asset bundles)"),
]
TAG_IDS = {name: name.lower() for name, _ in CONTENT_TAGS}


def tag_for(path):
    """Content tag of a file under GameData/, None for files that do not define the mod
    (localization, .version, readme, licence, PNG icons)."""
    low = path.lower()
    ext = low.rsplit(".", 1)[-1] if "." in low.rsplit("/", 1)[-1] else ""
    if ext == "dll":
        return "Plugin"
    if ext == "cfg":
        return None if "/localization/" in low else "Config"
    if ext == "mu":
        return "Models"
    if ext in ("dds", "tga", "mbm", "jpg", "jpeg"):
        return "Textures"
    if ext in ("lua", "ks"):
        return "Scripts"
    if ext in ("wav", "ogg"):
        return "Audio"
    if ext == "ksp":
        return "KSPedia"
    return None


def content_tags(owner, repo, tag):
    """Tags found in GameData/ of the repo at the release tag; None if GameData is not tracked."""
    tree = gh_json(f"repos/{owner}/{repo}/git/trees/{tag}?recursive=1") or {}
    found = {tag_for(x["path"]) for x in tree.get("tree", [])
             if x.get("type") == "blob" and x["path"].startswith("GameData/")}
    if not found:
        return None
    return [name for name, _ in CONTENT_TAGS if name in found]


def fmt_size(n):
    """Decimal units, as GitHub shows asset sizes."""
    if n >= 10e6:
        return f"{n / 1e6:.0f} MB"
    if n >= 1e6:
        return f"{n / 1e6:.1f} MB"
    return f"{max(1, round(n / 1e3))} KB"


def ckan_state(identifiers):
    """'yes' if every identifier is in CKAN-meta, 'pending' otherwise, None if none."""
    if not identifiers:
        return None
    for ident in identifiers:
        if gh_json(f"repos/KSP-CKAN/CKAN-meta/contents/{ident}") is None:
            return "pending"
    return "yes"


def esc(s):
    return html.escape(s or "", quote=True)


COVER_EXT = (".webp", ".jpg", ".png")


def local_cover(mod):
    for ext in COVER_EXT:
        if (SITE / "covers" / f"{mod['id']}{ext}").exists():
            return f"covers/{mod['id']}{ext}"
    return None


def banner_src(mod):
    """Cover without text if present, else the forum banner (with the name)."""
    return local_cover(mod) or mod.get("banner_fallback")


def main_link(mod, data):
    """Forum thread, or the GitHub repo for a mod without a thread of its own."""
    if mod.get("thread"):
        return data["forum_topic"].format(thread=mod["thread"])
    return f"https://github.com/{data['owner']}/{mod['repo']}"


def details(mod, info, owner):
    """Optional block shown by the Details switch: content tags and download size."""
    tags = mod.get("content") or (info or {}).get("content") or []
    for t in tags:
        assert t in TAG_IDS, f"{mod['id']}: unknown content tag {t}"
    titles = dict(CONTENT_TAGS)
    pills = "".join(f'<span class="tag t-{TAG_IDS[t]}" title="{esc(titles[t])}">{esc(t)}</span>'
                    for t in tags)
    # Always present, hidden without a roadmap: the page script refills it from the repos
    # (renderDev in template.html, same markup).
    state = (info or {}).get("dev")
    inner = ""
    if state:
        total = sum(state.values()) or 1
        outlook = ("Active development" if state["next"] else
                   "More planned" if state["later"] else "Feature-complete")
        segs = "".join(f'<span class="seg {k}" style="width:{100 * state[k] / total:.1f}%"></span>'
                       for k in ("done", "next", "later") if state[k])
        # a link to the roadmap, which the page script opens in a window (nothing to open
        # when the mod is feature-complete)
        if state["next"] or state["later"]:
            href = f"https://github.com/{owner}/{mod['repo']}/blob/HEAD/ROADMAP.md"
            outlook = f'<a data-roadmap href="{esc(href)}" title="Show the roadmap">{outlook}</a>'
        inner = f"""
              <div class="devbar">{segs}</div>
              <div class="devtext"><b>{outlook}</b> · {state['done']} done · {state['next']} next · {state['later']} later</div>
            """
    devbar = f"""
            <div class="dev" data-dev title="Changes done (changelog) against changes planned (roadmap)"{'' if state else ' hidden'}>{inner}</div>"""
    sizes = (info or {}).get("sizes") or []
    size = " / ".join(fmt_size(n) for n in sizes)
    return f"""
          <div class="details">
            <div class="tags">{pills}</div>{devbar}
            <div class="size"{'' if size else ' hidden'}>Download <span data-size>{esc(size)}</span></div>
          </div>"""


def card(mod, data, info, ckan):
    thread = main_link(mod, data)
    repo = f"https://github.com/{data['owner']}/{mod['repo']}"
    download = f"{repo}/releases/tag/{info['tag']}" if info else f"{repo}/releases"
    src = banner_src(mod)
    if src:
        focus = mod.get("cover_focus")
        style = f' style="object-position:{esc(focus)}"' if focus else ""
        visual = (f'<img src="{esc(src)}" alt="{esc(mod["name"])} banner" '
                  f'width="800" height="400" loading="lazy"{style} '
                  f'onerror="this.replaceWith(Object.assign(document.createElement(\'span\'),'
                  f'{{className:\'nobanner\',textContent:this.alt.replace(/ banner$/,\'\')}}))">')
    else:
        visual = f'<span class="nobanner">{esc(mod["name"])}</span>'
    badges = []
    if info:
        badges.append(f'<span class="badge ver" data-ver>{esc(info["tag"])}</span>')
        if info["beta"]:
            badges.append('<span class="badge beta" data-beta>beta</span>')
    else:
        badges.append('<span class="badge ver" data-ver hidden></span>')
    if ckan == "yes":
        badges.append('<span class="badge ckan" data-ckan-badge title="Installable with CKAN">CKAN</span>')
    elif ckan == "pending":
        badges.append('<span class="badge soon" data-ckan-badge title="CKAN listing in review">CKAN soon</span>')
    meta = []
    if info and info["date"]:
        meta.append(f'<span data-date>Updated {esc(info["date"])}</span>')
    else:
        meta.append('<span data-date hidden></span>')
    if mod.get("license"):
        meta.append(f'<span>{esc(mod["license"])}</span>')
    return f"""
      <article class="card" data-group="{esc(mod['group'])}" data-repo="{esc(mod['repo'])}" data-ckan="{esc(ckan or 'none')}" data-ckan-ids="{esc(' '.join(mod['ckan']))}">
        <a class="visual" href="{esc(thread)}">{visual}</a>
        <div class="body">
          <h3><a href="{esc(thread)}">{esc(mod['name'])}</a></h3>
          <div class="badges">{''.join(badges)}</div>
          <p>{esc(mod['blurb'])}</p>
          <div class="meta">{' · '.join(meta)}</div>{details(mod, info, data['owner'])}
          <nav class="links">
            {f'<a href="{esc(thread)}">Forum thread</a>' if mod.get("thread") else ''}
            <a href="{esc(repo)}">GitHub</a>
            <a href="{esc(download)}">Download</a>
          </nav>
        </div>
      </article>"""


# Previews: new mods being explored, curated by hand in mods.json (`previews`); never read
# from Ideas.md. Stages follow the phases of 000_MASTER's incubator.
STAGES = {"idea": "Idea", "research": "Research", "design": "Design",
          "development": "In development"}


def previews(data):
    items = data.get("previews") or []
    if not items:
        return ""
    names = {m["id"]: m["name"] for m in data["mods"]}
    cards = []
    for pv in items:
        assert pv["stage"] in STAGES, f"preview {pv['id']}: unknown stage {pv['stage']}"
        for r in pv.get("related", []):
            assert r in names, f"preview {pv['id']}: unknown related mod {r}"
        title = (f'<a href="{esc(pv["link"])}">{esc(pv["name"])}</a>' if pv.get("link")
                 else esc(pv["name"]))
        related = ", ".join(esc(names[r]) for r in pv.get("related", []))
        cards.append(f"""
        <article class="pcard">
          <div class="badges"><span class="badge stage s-{esc(pv['stage'])}">{STAGES[pv['stage']]}</span></div>
          <h3>{title}</h3>
          <p>{esc(pv['blurb'])}</p>
          {f'<div class="meta">Related: {related}</div>' if related else ''}
        </article>""")
    return f"""
    <section class="previews" id="previews">
      <h2>On the drawing board</h2>
      <p class="note">Ideas being explored, under working titles. No dates, no promises.</p>
      <div class="pgrid">{''.join(cards)}
      </div>
    </section>"""


def build_page(data, infos, ckans):
    chips = ['<button class="chip on" data-filter="all">All</button>']
    sections = []
    for g in data["groups"]:
        mods = [m for m in data["mods"] if m["group"] == g["id"]]
        chips.append(f'<button class="chip" data-filter="{esc(g["id"])}">'
                     f'{esc(g["label"])} <span>{len(mods)}</span></button>')
        cards = "".join(card(m, data, infos.get(m["id"]), ckans.get(m["id"]))
                        for m in mods)
        sections.append(f"""
    <section class="group" data-group="{esc(g['id'])}">
      <h2>{esc(g['label'])}</h2>
      <div class="grid">{cards}
      </div>
    </section>""")
    built = datetime.date.today().isoformat()
    template = (HERE / "template.html").read_text(encoding="utf-8")
    return (template
            .replace("{{TITLE}}", esc(data["title"]))
            .replace("{{TAGLINE}}", esc(data["tagline"]))
            .replace("{{OWNER_LOWER}}", esc(data["owner"].lower()))
            .replace("{{OWNER}}", esc(data["owner"]))
            .replace("{{COUNT}}", str(len(data["mods"])))
            .replace("{{CKAN_COUNT}}", str(sum(1 for v in ckans.values() if v == "yes")))
            .replace("{{CHIPS}}", "\n        ".join(chips))
            .replace("{{SECTIONS}}", "".join(sections))
            .replace("{{PREVIEWS}}", previews(data))
            .replace("{{BUILT}}", built))


def build_signature(data):
    lines = []
    for g in data["groups"]:
        links = [f"[{m['sig']}]({main_link(m, data)})"
                 for m in data["mods"] if m["group"] == g["id"]]
        lines.append(f"**{g['sig']}:** " + " · ".join(links))
    lines.append(f"[» All my mods](https://{data['owner'].lower()}.github.io/)")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()
    data = json.loads((HERE / "mods.json").read_text(encoding="utf-8"))
    group_ids = {g["id"] for g in data["groups"]}
    for m in data["mods"]:
        assert m["group"] in group_ids, f"{m['id']}: unknown group {m['group']}"
    infos, ckans = {}, {}
    if not args.offline:
        for m in data["mods"]:
            info = infos[m["id"]] = release_info(data["owner"], m["repo"])
            ckans[m["id"]] = ckan_state(m["ckan"])
            if info:
                info["content"] = content_tags(data["owner"], m["repo"], info["tag"])
                info["dev"] = dev_state(data["owner"], m["repo"])
            auto = info and info["content"]
            shown = m.get("content") or auto
            note = (" (manual; computed: " + (", ".join(auto) if auto else "none") + ")"
                    if m.get("content") else "" if auto else "  <- no GameData in repo: set content")
            print(f"{m['id']:24} {info and info['tag'] or '-':10} "
                  f"CKAN {ckans[m['id']] or '-':8} {', '.join(shown or []) or '-'}{note}")
            dv = info and info.get("dev")
            print(" " * 36 + (f"dev: {dv['done']} done, {dv['next']} next, {dv['later']} later"
                              if dv else "dev: no ROADMAP.md"))
    SITE.mkdir(exist_ok=True)
    (SITE / "covers").mkdir(exist_ok=True)
    (SITE / "index.html").write_text(build_page(data, infos, ckans),
                                     encoding="utf-8", newline="\n")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    (HERE / "signature.txt").write_text(build_signature(data),
                                        encoding="utf-8", newline="\n")
    missing = [m["id"] for m in data["mods"] if not local_cover(m)]
    if missing:
        print("No cover in docs/covers/ (forum banner used):", ", ".join(missing))
    print("Written:", SITE / "index.html", "and", HERE / "signature.txt")


if __name__ == "__main__":
    main()
