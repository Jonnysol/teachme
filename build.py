#!/usr/bin/env python3
"""Build the encyclopedia into docs/ (served by GitHub Pages).

data/library.json   lessons, track order, lessons to build next
data/shelves/*.json one curated shelf per track or lesson
data/seen.json      first date each link appeared (drives the "New" tag)
lessons/<slug>/     each /teachme lesson (index.html + img/)
"""
import datetime, html, json, pathlib, shutil

ROOT = pathlib.Path(__file__).parent
DATA, DOCS = ROOT / "data", ROOT / "docs"
today = datetime.date.today().isoformat()

lib = json.loads((DATA / "library.json").read_text())
shelves = {p.stem: json.loads(p.read_text()) for p in sorted((DATA / "shelves").glob("*.json"))}
seen_path = DATA / "seen.json"
seen = json.loads(seen_path.read_text()) if seen_path.exists() else {}
for s in shelves.values():
    for it in s["items"]:
        it["added"] = seen.setdefault(it["url"], today)
seen_path.write_text(json.dumps(seen, indent=1, sort_keys=True))

shutil.rmtree(DOCS, ignore_errors=True)
DOCS.mkdir()
(DOCS / ".nojekyll").write_text("")
data = {**lib, "shelves": shelves, "built": today}
page = (ROOT / "templates/index.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False))
(DOCS / "index.html").write_text(page)

BACK = ('<a href="../../" style="position:fixed;top:12px;left:12px;z-index:50;font:500 14px/1 system-ui,sans-serif;'
        'padding:10px 14px;border-radius:999px;background:var(--card,#f5f6f7);color:var(--ink,#0e1116);'
        'text-decoration:none;box-shadow:0 1px 3px rgba(0,0,0,.12)">&larr; Encyclopedia</a>')

def shelf_html(s):
    e = html.escape
    rows = "".join(
        f'<li style="background:var(--card);border-radius:12px;padding:14px 16px;list-style:none">'
        f'<p style="margin:0 0 4px;font-size:13px;color:var(--mute);font-family:monospace">{e(it["kind"])} · {e(it.get("length",""))}</p>'
        f'<p style="margin:0 0 4px;font-weight:600"><a href="{e(it["url"])}" target="_blank" rel="noopener">{e(it["title"])}</a></p>'
        f'<p style="margin:0 0 4px;font-size:14px;color:var(--mute)">{e(it["source"])}{" · " + str(it["year"]) if it.get("year") else ""}</p>'
        f'<p style="margin:0;font-size:15.5px">{e(it["why"])}</p>'
        + (f'<p style="margin:6px 0 0;font-size:14.5px;color:var(--bink)">Start: {e(it["start"])}</p>' if it.get("start") else "")
        + "</li>" for it in s["items"])
    return (f'<section class="band" id="deeper"><div class="wrap"><h2>{e(s["name"])}</h2>'
            f'<p class="mute">{e(s["why"])}</p><ul style="display:grid;gap:10px;padding:0;margin:16px 0 0;'
            f'grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))">{rows}</ul></div></section>')

for l in lib["lessons"]:
    src, dst = ROOT / "lessons" / l["slug"], DOCS / "lessons" / l["slug"]
    shutil.copytree(src, dst)
    p = dst / "index.html"
    s = p.read_text()
    s = s.replace("<body>", "<body>\n" + BACK, 1)
    if l.get("shelf") in shelves and "<footer" in s:
        s = s.replace("<footer", shelf_html(shelves[l["shelf"]]) + "\n<footer", 1)
    p.write_text(s)

n = sum(len(s["items"]) for s in shelves.values())
print(f"built docs/: {len(lib['lessons'])} lessons, {len(shelves)} shelves, {n} picks")
