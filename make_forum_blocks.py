"""Copy-ready 'You may also like...' blocks for the forum first posts.

    python make_forum_blocks.py

Reads you-may-also-like.json ('new') and mods.json, writes forum-blocks.html (local, not
published). Each block reproduces the structure already used on the forum (an H4 heading, a
centred paragraph of 200x100 linked banners) plus a link to the hub. Banners come from
https://rjoande.github.io/banners/<id>.png; links go to the forum thread, or to the GitHub repo
for a mod without a thread. The 'Copy' button copies the block as rich text, ready to paste
into the forum editor.
"""
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = "https://rjoande.github.io/"
esc = html.escape


def main():
    data = json.loads((HERE / "mods.json").read_text(encoding="utf-8"))
    ymal = json.loads((HERE / "you-may-also-like.json").read_text(encoding="utf-8"))
    mods = {m["id"]: m for m in data["mods"]}
    extra = ymal.get("extra_threads", {})
    owner = data["owner"]

    def link(mid):
        m = mods[mid]
        if m.get("thread"):
            return data["forum_topic"].format(thread=m["thread"])
        return f"https://github.com/{owner}/{m['repo']}"

    def label(tid):
        return mods[tid]["name"] if tid in mods else extra[tid]["name"]

    def thread_url(tid):
        t = mods[tid]["thread"] if tid in mods else extra[tid]["thread"]
        return data["forum_topic"].format(thread=t)

    sections = []
    for tid, v in ymal["threads"].items():
        new, now = v["new"], v["now"]
        added = [mods[x]["name"] for x in new if x not in now]
        removed = [mods[x]["name"] for x in now if x not in new]
        changes = []
        if added:
            changes.append('<span class="add">+ ' + esc(", ".join(added)) + "</span>")
        if removed:
            changes.append('<span class="del">− ' + esc(", ".join(removed)) + "</span>")
        if not changes:
            changes.append('<span class="same">banner invariati: cambiano solo indirizzi e riga dell\'hub</span>')
        banners = "".join(
            f'<a href="{esc(link(x))}"><img src="{HUB}banners/{esc(x)}.png" alt="{esc(mods[x]["name"])}" '
            f'width="200" height="100"></a> ' for x in new).rstrip()
        sections.append(f"""
  <section class="thread">
    <header>
      <h2>{esc(label(tid))}</h2>
      <a class="open" href="{esc(thread_url(tid))}" target="_blank" rel="noopener">apri il thread</a>
      <button type="button" data-copy="b-{esc(tid)}">Copia</button>
    </header>
    <p class="changes">{' · '.join(changes)}</p>
    <div class="block" id="b-{esc(tid)}">
      <h4 style="text-align:justify;">You may also like...</h4>
      <p style="text-align:center;">{banners}</p>
      <p style="text-align:center;"><a href="{HUB}">» All my mods</a></p>
    </div>
  </section>""")

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Blocchi "You may also like..." per i primi post</title>
<style>
  body {{ font: 15px/1.5 "Segoe UI", system-ui, sans-serif; margin: 0; background: #eef1f6; color: #172036; }}
  main {{ max-width: 980px; margin: 0 auto; padding: 24px 20px 60px; }}
  .intro {{ color: #4a5670; }}
  .thread {{ background: #fff; border: 1px solid #d9dfec; border-radius: 10px; margin: 18px 0; padding: 14px 18px; }}
  .thread header {{ display: flex; align-items: center; gap: 14px; }}
  .thread h2 {{ font-size: 18px; margin: 0; flex: 1; }}
  .open {{ font-size: 13px; }}
  button {{ font: inherit; padding: 5px 16px; border-radius: 6px; border: 1px solid #1f6fb2; background: #1f6fb2; color: #fff; cursor: pointer; }}
  button.done {{ background: #23874f; border-color: #23874f; }}
  .changes {{ font-size: 13px; margin: 6px 0 10px; }}
  .add {{ color: #23874f; }} .del {{ color: #b3261e; }} .same {{ color: #5a6680; }}
  .block {{ border: 1px dashed #c3cbdc; border-radius: 6px; padding: 4px 14px; background: #fafbfd; }}
  .block img {{ vertical-align: middle; }}
</style>
</head>
<body>
<main>
  <h1>"You may also like..." — blocchi da incollare</h1>
  <p class="intro">Un blocco per thread: <b>Copia</b> copia il riquadro tratteggiato come testo formattato
  (titolo, banner cliccabili, link all'hub). Nel primo post sostituisci la vecchia sezione con
  quella copiata. I banner stanno su {HUB}banners/; le righe colorate dicono cosa cambia rispetto
  al forum di oggi. Generato da <code>make_forum_blocks.py</code> da <code>you-may-also-like.json</code>.</p>
{''.join(sections)}
</main>
<script>
  document.querySelectorAll("button[data-copy]").forEach(b => b.addEventListener("click", () => {{
    const el = document.getElementById(b.dataset.copy);
    const r = document.createRange(); r.selectNodeContents(el);
    const s = getSelection(); s.removeAllRanges(); s.addRange(r);
    const ok = document.execCommand("copy"); s.removeAllRanges();
    b.textContent = ok ? "Copiato ✓" : "Errore: seleziona e copia a mano";
    b.classList.toggle("done", ok);
    setTimeout(() => {{ b.textContent = "Copia"; b.classList.remove("done"); }}, 2500);
  }}));
</script>
</body>
</html>
"""
    out = HERE / "forum-blocks.html"
    out.write_text(page, encoding="utf-8")
    print(f"Written {out} ({len(sections)} threads)")


if __name__ == "__main__":
    main()
