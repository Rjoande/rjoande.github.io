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
    }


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
        badges.append('<span class="badge ckan" title="Installable with CKAN">CKAN</span>')
    elif ckan == "pending":
        badges.append('<span class="badge soon" title="CKAN listing in review">CKAN soon</span>')
    meta = []
    if info and info["date"]:
        meta.append(f'<span data-date>Updated {esc(info["date"])}</span>')
    else:
        meta.append('<span data-date hidden></span>')
    if mod.get("license"):
        meta.append(f'<span>{esc(mod["license"])}</span>')
    return f"""
      <article class="card" data-group="{esc(mod['group'])}" data-repo="{esc(mod['repo'])}" data-ckan="{esc(ckan or 'none')}">
        <a class="visual" href="{esc(thread)}">{visual}</a>
        <div class="body">
          <h3><a href="{esc(thread)}">{esc(mod['name'])}</a></h3>
          <div class="badges">{''.join(badges)}</div>
          <p>{esc(mod['blurb'])}</p>
          <div class="meta">{' · '.join(meta)}</div>
          <nav class="links">
            {f'<a href="{esc(thread)}">Forum thread</a>' if mod.get("thread") else ''}
            <a href="{esc(repo)}">GitHub</a>
            <a href="{esc(download)}">Download</a>
          </nav>
        </div>
      </article>"""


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
            infos[m["id"]] = release_info(data["owner"], m["repo"])
            ckans[m["id"]] = ckan_state(m["ckan"])
            print(f"{m['id']:24} {infos[m['id']] and infos[m['id']]['tag'] or '-':10} "
                  f"CKAN {ckans[m['id']] or '-'}")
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
