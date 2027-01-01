"""Build the offline editorial atlas from its canonical SVGs and check companion files."""
import argparse
import json
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

DEST = Path(__file__).resolve().parents[1] / "docs/design"

def gallery(boards,svgs):
    nav=''.join(f'<button class="nav-item" data-page="{i}" data-search="{escape(b["title"].lower())}"><small>{i+1:02d}</small>{escape(b["title"])}</button>' for i,b in enumerate(boards))
    sections=''.join(f'<section class="board" data-board="{i}" hidden>{svgs[i]}</section>' for i in range(len(boards)))
    html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Brain CT/MRI Workflow - System design</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f5f5f5;color:#2d3142}aside{position:fixed;inset:0 auto 0 0;width:275px;padding:25px 15px;background:#2d3142;color:#4f5d75;overflow-y:auto}aside h1{font-size:21px;color:white;margin:8px 10px}aside p{font-size:12px;line-height:1.6;padding:0 10px;color:#ececec}input{width:100%;padding:10px;margin:15px 0;background:#4f5d75;border:1px solid #4f5d75;border-radius:6px;color:white;font:inherit;font-size:12px}input::placeholder{color:#ececec}.nav-item{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:none;border:0;color:#ececec;padding:12px 10px;border-radius:6px;font:inherit;font-size:12px;cursor:pointer}.nav-item small{opacity:.6}.nav-item.active{background:#bf4520;color:white}.nav-item[hidden]{display:none}.nav-item:hover{background:#4f5d75}main{margin-left:275px;padding:24px}.topbar{display:flex;justify-content:space-between;gap:10px;align-items:center}.topbar h2{font-size:20px;margin:0}.controls{display:flex;align-items:center;gap:7px;flex-wrap:wrap}button,a.control{border:1px solid #cccccc;background:white;color:#4f5d75;padding:9px 12px;border-radius:5px;font:inherit;font-size:12px;cursor:pointer;text-decoration:none}.status{background:#ececec;color:#4f5d75;padding:12px 16px;border:1px solid #4f5d75;border-radius:7px;font-size:12px;line-height:1.7;margin:18px 0}.stage{overflow:auto;background:#ececec;border:1px solid #4f5d75;border-radius:8px;min-height:500px}.board{width:100%;background:white}.board svg{width:100%;height:auto;display:block}.board[hidden]{display:none}footer{font-size:12px;color:#4f5d75;padding:15px 0;line-height:1.8}.source-links a{color:#4f5d75;margin-right:15px;font-size:12px}.small{font-size:11px;opacity:.75}.mobile-select{display:none}@media(max-width:900px){aside{display:none}main{margin:0;padding:12px}.topbar{display:block}.controls{margin-top:12px}.mobile-select{display:inline-block;padding:8px;border:1px solid #4f5d75;max-width:100%;margin-top:10px}.stage{min-height:200px}}@media print{aside,.topbar,.status,.source-links,footer,.mobile-select{display:none}main{margin:0;padding:0}.stage{border:0;overflow:visible;background:white}.board,.board[hidden]{display:block!important;width:100%!important;break-after:page}@page{size:A3 landscape;margin:10mm}}</style></head><body>
<aside><div class="small">GRADUATION PROJECT</div><h1>System design</h1><p>Twenty-four views of imaging, clinical review, data and operations.</p><input id="search" placeholder="Find a diagram" aria-label="Find a diagram">__NAV__<p>Version 0.1<br>16 December 2026<br>Editable sources stay in Git.</p></aside>
<main><div class="topbar"><h2 id="board-title"></h2><div class="controls"><button id="prev" aria-label="Previous diagram">Previous</button><button id="next" aria-label="Next diagram">Next</button><button id="zoom-out" aria-label="Zoom out">-</button><button id="fit">Fit</button><button id="zoom-in" aria-label="Zoom in">+</button><a class="control" href="System_Design_2026-12-16.pdf">Open PDF</a></div></div><select id="mobile-select" class="mobile-select" aria-label="Select diagram"></select>
<div class="status"><strong>Proposed design, not a deployed clinical system.</strong> Architecture, security and wireframes describe the target application. The current executable demo uses supplied reference masks; AI inference and production authentication remain pending.</div><div class="stage" id="stage">__SECTIONS__</div><p class="source-links"><a id="svg-download" download>Download editable SVG</a><a id="html-download" download>Standalone HTML</a><a href="README.md">Design notes</a></p><footer>Use Previous / Next, the keyboard arrow keys, or the sidebar. Fit restores the full page; zoom allows detailed inspection. All diagrams are embedded locally, with no runtime external requests.</footer></main>
<script>const boards=__DATA__;let page=0,zoom=1;const el=id=>document.getElementById(id);const select=el('mobile-select');boards.forEach((b,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`${i+1}. ${b.title}`;select.append(o)});function show(i){page=(i+boards.length)%boards.length;document.querySelectorAll('.board').forEach((e,k)=>{e.hidden=k!==page;e.style.width=(zoom*100)+'%'});document.querySelectorAll('.nav-item').forEach((e,k)=>{e.classList.toggle('active',k===page);e.setAttribute('aria-current',k===page?'page':'false')});el('board-title').textContent=`${String(page+1).padStart(2,'0')} / ${boards[page].title}`;el('svg-download').href='diagrams/'+boards[page].id+'.svg';el('html-download').href='diagrams/'+boards[page].id+'.html';select.value=page;history.replaceState(null,'','#'+boards[page].id)}document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>show(+b.dataset.page));el('prev').onclick=()=>show(page-1);el('next').onclick=()=>show(page+1);el('zoom-in').onclick=()=>{zoom=Math.min(2.5,zoom+.25);show(page)};el('zoom-out').onclick=()=>{zoom=Math.max(.5,zoom-.25);show(page)};el('fit').onclick=()=>{zoom=1;show(page)};select.onchange=()=>show(+select.value);el('search').oninput=e=>{document.querySelectorAll('.nav-item').forEach(b=>b.hidden=!b.dataset.search.includes(e.target.value.toLowerCase()))};document.addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(document.activeElement.tagName))return;if(e.key==='ArrowRight')show(page+1);if(e.key==='ArrowLeft')show(page-1)});const initial=boards.findIndex(b=>location.hash==='#'+b.id);show(initial<0?0:initial);</script></body></html>'''
    return html.replace('__NAV__',nav).replace('__SECTIONS__',sections).replace('__DATA__',json.dumps([{'id':b['id'],'title':b['title']} for b in boards]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    boards, images = [], []
    atlas = ["# CT/MRI design atlas", ""]
    for svg in sorted((DEST / "diagrams").glob("*.svg")):
        title = ET.parse(svg).getroot().findtext("{http://www.w3.org/2000/svg}title")
        if not title or not all(svg.with_suffix(ext).is_file() for ext in (".html", ".png")):
            raise SystemExit(f"Incomplete diagram: {svg.name}")
        boards.append({"id": svg.stem, "title": title})
        images.append(f'<img src="diagrams/{svg.name}" alt="{escape(title, quote=True)}" style="display:block;width:100%">')
        atlas.extend([f"## {title}", "", f"[Open standalone diagram](diagrams/{svg.stem}.html)", "", f"![{title}](diagrams/{svg.name})", ""])
    if len(boards) != 24:
        raise SystemExit("Expected 24 editorial views")
    for name, content in [("index.html", gallery(boards, images)), ("atlas.md", "\n".join(atlas))]:
        path = DEST / name
        if args.check:
            if path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Rebuild {name}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"Validated {len(boards)} editorial diagrams")

if __name__ == "__main__":
    main()
