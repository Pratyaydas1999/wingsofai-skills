#!/usr/bin/env python3
"""Build <library>/library.html (browsable gallery) and <library>/index.md.

Scans every <library>/<id>/meta.json. The gallery is one self-contained HTML file
(thumbnails are referenced relatively), so it works offline by double-clicking it.
Standard library only.
"""
import argparse
import html
import json
import os
import re
import sys
import webbrowser
from pathlib import Path
from urllib.parse import quote

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}


def default_library() -> Path:
    return Path(os.environ.get("REF_LIBRARY") or Path.home() / "video-references")


# ---------- tiny markdown -> html (headings, lists, paragraphs, bold/italic/code/links) ----------
def inline(text: str) -> str:
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*\s][^*]*)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        t,
    )
    return t


def md_to_html(md: str) -> str:
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    out, para, in_list = [], [], None

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def close_list():
        nonlocal in_list
        if in_list:
            out.append(f"</{in_list}>")
            in_list = None

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush_para()
            close_list()
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            flush_para()
            close_list()
            level = len(m.group(1)) + 1  # modal already has the page-level title
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            continue
        m = re.match(r"^\s*([-*]|\d+\.)\s+(.*)$", line)
        if m:
            flush_para()
            kind = "ol" if m.group(1)[0].isdigit() else "ul"
            if in_list != kind:
                close_list()
                out.append(f"<{kind}>")
                in_list = kind
            out.append(f"<li>{inline(m.group(2))}</li>")
            continue
        close_list()
        para.append(line.strip())
    flush_para()
    close_list()
    return "\n".join(out)


def is_blank_breakdown(md: str) -> bool:
    """True if breakdown.md still only contains the template (no real content)."""
    body = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    lines = [l.strip() for l in body.splitlines() if l.strip() and not l.strip().startswith("#")]
    return not lines


def load_entries(lib: Path):
    entries = []
    for folder in sorted(p for p in lib.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        meta_path = folder / "meta.json"
        if not meta_path.exists():
            continue
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"warning: skipping {folder.name}: bad meta.json ({e})", file=sys.stderr)
            continue
        meta["id"] = folder.name

        thumb = (meta.get("thumbnail") or "").strip()
        if not thumb or not (folder / thumb).exists():
            frames = sorted(f for f in (folder / "frames").glob("*") if f.suffix.lower() in IMG_EXT) if (folder / "frames").is_dir() else []
            thumb = f"frames/{frames[0].name}" if frames else ""
        meta["thumb_url"] = quote(f"{folder.name}/{thumb}") if thumb else ""

        bd_path = folder / "breakdown.md"
        bd = bd_path.read_text(encoding="utf-8") if bd_path.exists() else ""
        meta["pending"] = is_blank_breakdown(bd)
        # the popup already shows the title, so drop the breakdown's own leading "# Title" line
        bd_body = re.sub(r"\A\s*#\s[^\n]*\n", "", bd)
        meta["body_html"] = md_to_html(bd_body) if bd and not meta["pending"] else ""
        meta["tags"] = [str(t) for t in meta.get("tags", [])]
        entries.append(meta)
    entries.sort(key=lambda e: (e.get("added", ""), e["id"]), reverse=True)
    return entries


def write_index(lib: Path, entries) -> None:
    lines = ["# Reference library index", "", f"{len(entries)} reference(s). Generated file: do not edit by hand.", ""]
    for e in entries:
        tags = ", ".join(e["tags"])
        who = f" · {e['creator']}" if e.get("creator") else ""
        note = " (breakdown pending)" if e["pending"] else ""
        lines.append(f"- [{e['id']}]({e['id']}/breakdown.md) — {e.get('title', '')}{who} · tags: {tags or 'none'} — {e.get('takeaway', '')}{note}")
    (lib / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reference Library</title>
<style>
:root{--bg:#f7f7f5;--surface:#fff;--text:#1c1c1a;--muted:#6b6b66;--line:#e2e2dd;--accent:#2f5bea;--accent-text:#fff;--chip:#eeeeea}
@media (prefers-color-scheme:dark){:root{--bg:#141413;--surface:#1e1e1c;--text:#ecece8;--muted:#9a9a93;--line:#333330;--accent:#7b9bff;--accent-text:#0d0d0c;--chip:#2a2a27}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.wrap{max-width:1200px;margin:0 auto;padding:24px 16px 64px}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:baseline;justify-content:space-between;margin-bottom:16px}
h1{font-size:1.5rem;margin:0}
.count{color:var(--muted);font-size:.9rem}
input[type=search]{width:100%;padding:10px 14px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--text);font:inherit}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 20px}
.chip{border:1px solid var(--line);background:var(--chip);color:var(--text);padding:4px 10px;border-radius:999px;font:inherit;font-size:.82rem;cursor:pointer}
.chip[aria-pressed=true]{background:var(--accent);color:var(--accent-text);border-color:var(--accent)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(260px,100%),1fr));gap:16px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;cursor:pointer;text-align:left;padding:0;font:inherit;color:inherit}
.card:hover,.card:focus-visible{border-color:var(--accent);outline:none}
.thumb{aspect-ratio:16/9;background:var(--chip);display:flex;align-items:center;justify-content:center;color:var(--muted);font-size:.85rem;overflow:hidden}
.thumb img{width:100%;height:100%;object-fit:cover;display:block}
.body{padding:12px 14px 14px;display:flex;flex-direction:column;gap:6px;flex:1}
.title{font-weight:600;line-height:1.3}
.sub{color:var(--muted);font-size:.82rem}
.take{font-size:.9rem}
.mini{display:flex;flex-wrap:wrap;gap:4px;margin-top:auto;padding-top:4px}
.mini span{background:var(--chip);border-radius:6px;padding:1px 7px;font-size:.74rem;color:var(--muted)}
.pending{color:#b45309;font-size:.78rem}
.empty{color:var(--muted);text-align:center;padding:48px 0}
dialog{border:1px solid var(--line);border-radius:14px;background:var(--surface);color:var(--text);width:min(760px,calc(100vw - 24px));max-height:90vh;padding:0}
dialog::backdrop{background:rgba(0,0,0,.5)}
.dhead{position:sticky;top:0;background:var(--surface);border-bottom:1px solid var(--line);padding:16px 20px;display:flex;gap:12px;justify-content:space-between;align-items:flex-start}
.dhead h2{margin:0;font-size:1.2rem}
.dbody{padding:4px 20px 20px}
.dbody h2,.dbody h3,.dbody h4{margin:1.2em 0 .3em;font-size:1.05rem}
.dbody ul,.dbody ol{padding-left:1.3em;margin:.3em 0}
.dbody code{background:var(--chip);padding:1px 5px;border-radius:4px}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
button.act,a.act{background:var(--accent);color:var(--accent-text);border:0;border-radius:8px;padding:8px 14px;font:inherit;font-size:.9rem;cursor:pointer;text-decoration:none}
button.sec,a.sec{background:var(--chip);color:var(--text)}
.close{background:none;border:0;color:var(--muted);font-size:1.5rem;line-height:1;cursor:pointer}
</style>
</head>
<body>
<div class="wrap">
  <header><h1>Reference Library</h1><span class="count" id="count"></span></header>
  <input type="search" id="q" placeholder="Search title, creator, tags, takeaway, breakdown…" aria-label="Search references">
  <div class="tags" id="tags"></div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" hidden>No references match. Clear the search or a tag filter.</div>
</div>
<dialog id="dlg" aria-labelledby="dtitle">
  <div class="dhead">
    <div>
      <h2 id="dtitle"></h2><div class="sub" id="dsub"></div>
      <div class="btns" id="dbtns"></div>
    </div>
    <button class="close" id="dclose" aria-label="Close">&times;</button>
  </div>
  <div class="dbody" id="dbody"></div>
</dialog>
<script id="data" type="application/json">__DATA__</script>
<script>
const ENTRIES = JSON.parse(document.getElementById('data').textContent);
const $ = id => document.getElementById(id);
const active = new Set();
function el(tag, props = {}, ...kids){
  const e = document.createElement(tag);
  for (const [k,v] of Object.entries(props)){ if(k==='class') e.className=v; else if(k==='text') e.textContent=v; else e.setAttribute(k,v); }
  kids.forEach(k => e.append(k)); return e;
}
function haystack(e){ return [e.title,e.creator,e.platform,e.takeaway,e.tags.join(' '),e.body_html.replace(/<[^>]+>/g,' ')].join(' ').toLowerCase(); }
ENTRIES.forEach(e => e._h = haystack(e));

const allTags = [...new Set(ENTRIES.flatMap(e => e.tags))].sort();
function renderTags(){
  const box = $('tags'); box.replaceChildren();
  allTags.forEach(t => {
    const b = el('button',{class:'chip',type:'button','aria-pressed':active.has(t)},t);
    b.onclick = () => { active.has(t) ? active.delete(t) : active.add(t); renderTags(); render(); };
    box.append(b);
  });
}
function render(){
  const q = $('q').value.trim().toLowerCase();
  const words = q ? q.split(/\s+/) : [];
  const shown = ENTRIES.filter(e => [...active].every(t => e.tags.includes(t)) && words.every(w => e._h.includes(w)));
  $('count').textContent = shown.length === ENTRIES.length ? ENTRIES.length + ' reference' + (ENTRIES.length===1?'':'s') : shown.length + ' of ' + ENTRIES.length;
  $('empty').hidden = shown.length > 0;
  const grid = $('grid'); grid.replaceChildren();
  shown.forEach(e => {
    const thumb = el('div',{class:'thumb'});
    if (e.thumb_url){ const i = el('img',{src:e.thumb_url,alt:'',loading:'lazy'}); i.onerror = () => thumb.replaceChildren('No thumbnail'); thumb.append(i); } else thumb.textContent = 'No thumbnail';
    const body = el('div',{class:'body'},
      el('div',{class:'title',text:e.title || e.id}),
      el('div',{class:'sub',text:[e.creator,e.duration,e.platform].filter(Boolean).join(' · ')}),
      el('div',{class:'take',text:e.takeaway || ''}));
    if (e.pending) body.append(el('div',{class:'pending',text:'Breakdown pending'}));
    const mini = el('div',{class:'mini'}); e.tags.forEach(t => mini.append(el('span',{text:t}))); body.append(mini);
    const card = el('button',{class:'card',type:'button'},thumb,body);
    card.onclick = () => openEntry(e);
    grid.append(card);
  });
}
async function copy(text, btn){
  const old = btn.textContent;
  try { await navigator.clipboard.writeText(text); }
  catch { const t = el('textarea'); t.value = text; document.body.append(t); t.select(); try{document.execCommand('copy');}catch{} t.remove(); }
  btn.textContent = 'Copied!'; setTimeout(() => btn.textContent = old, 1500);
}
function openEntry(e){
  $('dtitle').textContent = e.title || e.id;
  $('dsub').textContent = [e.creator,e.duration,e.platform,'added '+(e.added||'')].filter(Boolean).join(' · ');
  const btns = $('dbtns'); btns.replaceChildren();
  const use = el('button',{class:'act',type:'button',text:'Use this reference'});
  use.onclick = () => copy('Use reference: ' + e.id, use);
  btns.append(use);
  if (/^https?:\/\//i.test(e.url||'')) btns.append(el('a',{class:'act sec',href:e.url,target:'_blank',rel:'noopener noreferrer',text:'Open original video'}));
  const body = $('dbody');
  if (e.pending) body.replaceChildren(el('p',{text:'The breakdown for this reference has not been written yet.'}));
  else body.innerHTML = e.body_html;   // generated server-side from escaped markdown
  $('dlg').showModal();
}
$('dclose').onclick = () => $('dlg').close();
$('dlg').addEventListener('click', ev => { if (ev.target === $('dlg')) $('dlg').close(); });
$('q').addEventListener('input', render);
renderTags(); render();
</script>
</body>
</html>
"""


def build(lib: Path) -> Path:
    lib.mkdir(parents=True, exist_ok=True)
    entries = load_entries(lib)
    payload = [
        {k: e.get(k, "") for k in ("id", "title", "creator", "url", "platform", "duration", "added", "tags", "takeaway", "thumb_url", "pending", "body_html")}
        for e in entries
    ]
    data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    out = lib / "library.html"
    out.write_text(PAGE.replace("__DATA__", data), encoding="utf-8")
    write_index(lib, entries)
    return out


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--library", default=str(default_library()))
    p.add_argument("--open", action="store_true", help="open the gallery in the default browser")
    a = p.parse_args()
    lib = Path(a.library).expanduser()
    out = build(lib)
    print(f"Built {out}")
    if a.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
