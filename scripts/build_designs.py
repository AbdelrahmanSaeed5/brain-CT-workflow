"""Render the editable design specification as SVG, Mermaid, HTML and a vector PDF.

Run from any directory: python scripts/build_designs.py
Requires the optional docs/design/requirements.txt, not the demo runtime packages.
"""
from pathlib import Path
from html import escape
import argparse, json, textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'docs/design'
W,H=1600,1080
COLORS={'process':('#e7f2ee','#4f8d7a'),'person':('#ffffff','#849e9b'),
        'data':('#eaf1f8','#7e9db9'),'review':('#fff5df','#c8a45c'),
        'failure':('#fbecec','#c78b8c'),'panel':('#f5f8f7','#d8e2de')}

def wrapped(text,width,size,bold=False):
    font='Helvetica-Bold' if bold else 'Helvetica'
    lines=[]
    for raw in text.split('\n'):
        current=''
        for word in raw.split(' '):
            trial=(current+' '+word).strip()
            if current and stringWidth(trial,font,size)>width:
                lines.append(current);current=word
            else:current=trial
        lines.append(current)
    return lines

class Drawing:
    def __init__(self,pdf):
        self.svg=[];self.pdf=pdf
        pw,ph=landscape(A3);self.scale=min((pw-36)/W,(ph-36)/H)
        self.pw=pw;self.ph=ph
    def rect(self,x,y,w,h,fill='#ffffff',stroke=None,r=10):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke or fill}" stroke-width="1.5"/>')
        p=self.pdf;s=self.scale;p.setFillColor(HexColor(fill));p.setStrokeColor(HexColor(stroke or fill))
        p.roundRect(18+x*s,self.ph-18-(y+h)*s,w*s,h*s,r*s,fill=1,stroke=bool(stroke))
    def text(self,x,y,value,size=21,width=1400,bold=False,color='#24433f',leading=None):
        leading=leading or size*1.28;lines=wrapped(value,width,size,bold)
        for index,line in enumerate(lines):
            baseline=y+size+index*leading
            self.svg.append(f'<text x="{x}" y="{baseline}" font-size="{size}" font-family="Arial, sans-serif" font-weight="{700 if bold else 400}" fill="{color}">{escape(line)}</text>')
            self.pdf.setFillColor(HexColor(color));self.pdf.setFont('Helvetica-Bold' if bold else 'Helvetica',size*self.scale)
            self.pdf.drawString(18+x*self.scale,self.ph-18-baseline*self.scale,line)
        return y+len(lines)*leading
    def line(self,points,color='#68837b',dashed=False,arrow=False):
        dash=' stroke-dasharray="7 6"' if dashed else ''
        self.svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="none" stroke="{color}" stroke-width="2.2"{dash}/>')
        p=self.pdf;s=self.scale;p.setStrokeColor(HexColor(color));p.setLineWidth(2.2*s);p.setDash([7*s,6*s] if dashed else [])
        path=p.beginPath();path.moveTo(18+points[0][0]*s,self.ph-18-points[0][1]*s)
        for x,y in points[1:]:path.lineTo(18+x*s,self.ph-18-y*s)
        p.drawPath(path);p.setDash([])
        if arrow:
            x,y=points[-1];a,b=points[-2];dx=x-a;dy=y-b
            if abs(dx)>abs(dy):sgn=1 if dx>0 else -1;vertices=[(x,y),(x-11*sgn,y-5),(x-11*sgn,y+5)]
            else:sgn=1 if dy>0 else -1;vertices=[(x,y),(x-5,y-11*sgn),(x+5,y-11*sgn)]
            self.svg.append(f'<polygon points="'+ ' '.join(f'{xx},{yy}' for xx,yy in vertices)+f'" fill="{color}"/>')
            path=p.beginPath();path.moveTo(18+vertices[0][0]*s,self.ph-18-vertices[0][1]*s)
            for xx,yy in vertices[1:]:path.lineTo(18+xx*s,self.ph-18-yy*s)
            path.close();p.setFillColor(HexColor(color));p.drawPath(path,fill=1,stroke=0)
    def node(self,node):
        x,y,w,h=[node[k] for k in ('x','y','w','h')]
        fill,stroke=COLORS[node['tone']];self.rect(x,y,w,h,fill,stroke)
        title_size=24;body_size=20
        while True:
            title_height=len(wrapped(node['title'],w-32,title_size,True))*title_size*1.28
            body_height=len(wrapped(node['body'],w-32,body_size))*body_size*1.28 if node['body'] else 0
            if title_height+body_height+39<=h:break
            if body_size>17:body_size-=1;title_size-=.5
            else:raise ValueError(f'Node text overflows: {node["id"]}')
        yy=self.text(x+16,y+14,node['title'],title_size,w-32,True)
        if node['body']:self.text(x+16,yy+10,node['body'],body_size,w-32)

def validate(boards):
    ids=set()
    for b in boards:
        if b['id'] in ids:raise ValueError('Duplicate board ID')
        ids.add(b['id']);nodes={n['id']:n for n in b['nodes']}
        if len(nodes)!=len(b['nodes']):raise ValueError('Duplicate node ID')
        for n in b['nodes']:
            if not (0<=n['x']<n['x']+n['w']<=W and 180<=n['y']<n['y']+n['h']<=930):
                raise ValueError(f'Out-of-bounds node: {b["id"]}/{n["id"]}')
        for e in b['edges']:
            if e['source'] not in nodes or e['target'] not in nodes:raise ValueError('Unknown edge endpoint')
            for (x,y),(xx,yy) in zip(e['points'],e['points'][1:]):
                if x!=xx and y!=yy:raise ValueError('Only orthogonal connectors are supported')
                if min(x,xx)<0 or max(x,xx)>W or min(y,yy)<180 or max(y,yy)>930:raise ValueError('Connector outside canvas')
    return True

def render_board(b,index,total,pdf):
    d=Drawing(pdf);d.rect(0,0,W,H,'#ffffff',r=0);d.rect(0,0,W,10,'#0c6154',r=0)
    d.text(64,38,'BRAIN MRI WORKFLOW  /  SYSTEM DESIGN  /  16 DECEMBER 2026',17,1100,True,'#5f7c72')
    d.rect(1238,36,298,38,'#fff3d6',r=6);d.text(1254,43,b['kind'],16,270,True,'#8c6628')
    d.text(64,92,f'{index:02d}  {b["title"]}',36,1460,True)
    d.text(64,150,b['subtitle'],22,1460)
    for panel in b['panels']:
        fill,stroke=COLORS[panel['tone']];d.rect(panel['x'],panel['y'],panel['w'],panel['h'],fill,stroke)
        if panel['title']:d.text(panel['x']+18,panel['y']+16,panel['title'],19,panel['w']-36,True,'#59766d')
    for line in b.get('lines',[]):d.line(line['points'],dashed=line['dashed'],color='#c9d8d1')
    for edge in b['edges']:d.line(edge['points'],dashed=edge['dashed'],arrow=True)
    for n in b['nodes']:d.node(n)
    for e in b['edges']:
        if e['label'] and e['at']:
            size=16 if b['id']=='07-sequence' else 17
            width=920 if b['id']=='07-sequence' else 225
            lines=wrapped(e['label'],width,size);height=len(lines)*size*1.28+5
            xx,yy=e['at'];d.rect(xx-4,yy-1,min(width,max(stringWidth(t,'Helvetica',size) for t in lines))+8,height,'#ffffff',r=2)
            d.text(xx,yy,e['label'],size,width)
    for item in b['texts']:d.text(item['x'],item['y'],item['text'],item['size'],item['width'],item['bold'],item['color'])
    if 'table' in b:
        table=b['table'];yy=table['y']
        for rowindex,row in enumerate(table['rows']):
            height=62 if rowindex==0 else 75;xx=table['x']
            for col,value in enumerate(row):
                width=table['widths'][col];d.rect(xx,yy,width,height,'#dfece6' if rowindex==0 else '#f5f8f7' if rowindex%2==0 else '#ffffff','#d7e0da',r=0)
                d.text(xx+13,yy+12,value,19,width-26,rowindex==0)
                xx+=width
            yy+=height
    d.rect(64,952,1472,75,'#edf4f0',r=8)
    end=d.text(82,963,b['notes'],18,1436)
    if end>1026:raise ValueError('Board notes overflow')
    d.text(64,1041,'TARGET DESIGN v0.1  |  Current demo: reference masks, SQLite and no login.',16,1320,False,'#6f857c')
    d.text(1450,1041,f'{index} / {total}',16,120,True,'#6f857c')
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title"><title id="title">{escape(b["title"])}</title>'+''.join(d.svg)+'</svg>'
    pdf.showPage();return svg

def mermaid(b):
    if b['id']=='07-sequence':
        rows=['sequenceDiagram','    autonumber']
        rows += [f'    participant {n["id"]} as {n["title"]}' for n in b['nodes']]
        rows += [f'    {e["source"]}->>{e["target"]}: {e["label"].replace(";", ",")}' for e in b['edges']]
        return '\n'.join(rows)+'\n'
    rows=['flowchart LR']
    for n in b['nodes']:
        label=escape(n['title']+'\n'+n['body']).replace('\n','<br/>').replace('"',"'")
        rows.append(f'    {n["id"]}["{label}"]')
    for e in b['edges']:
        label=e['label'].replace('|','/').replace('"',"'")
        connector='-.->' if e['dashed'] else '-->'
        if label:rows.append(f'    {e["source"]} {connector}|"{label}"| {e["target"]}')
        else:rows.append(f'    {e["source"]} {connector} {e["target"]}')
    return '\n'.join(rows)+'\n'

def gallery(boards,svgs):
    nav=''.join(f'<button class="nav-item" data-page="{i}" data-search="{escape(b["title"].lower())}"><small>{i+1:02d}</small>{escape(b["title"])}</button>' for i,b in enumerate(boards))
    sections=''.join(f'<section class="board" data-board="{i}" hidden>{svgs[i]}</section>' for i in range(len(boards)))
    html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Brain MRI Workflow - System design</title>
<style>*{box-sizing:border-box}body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#edf2ef;color:#173e33}aside{position:fixed;inset:0 auto 0 0;width:275px;padding:25px 15px;background:#123c32;color:#c2d6ce;overflow-y:auto}aside h1{font-size:21px;color:white;margin:8px 10px}aside p{font-size:12px;line-height:1.6;padding:0 10px;color:#9db9ac}input{width:100%;padding:10px;margin:15px 0;background:#214c40;border:1px solid #46695a;border-radius:6px;color:white;font:inherit;font-size:12px}input::placeholder{color:#b1cbbf}.nav-item{display:flex;align-items:center;gap:12px;width:100%;text-align:left;background:none;border:0;color:#b7d0c3;padding:12px 10px;border-radius:6px;font:inherit;font-size:12px;cursor:pointer}.nav-item small{opacity:.6}.nav-item.active{background:#2f6550;color:white}.nav-item[hidden]{display:none}.nav-item:hover{background:#254f40}main{margin-left:275px;padding:24px}.topbar{display:flex;justify-content:space-between;gap:10px;align-items:center}.topbar h2{font-size:20px;margin:0}.controls{display:flex;align-items:center;gap:7px;flex-wrap:wrap}button,a.control{border:1px solid #ccdbd1;background:white;color:#315e47;padding:9px 12px;border-radius:5px;font:inherit;font-size:12px;cursor:pointer;text-decoration:none}.status{background:#fff4da;color:#8e6725;padding:12px 16px;border:1px solid #e8d4a5;border-radius:7px;font-size:12px;line-height:1.7;margin:18px 0}.stage{overflow:auto;background:#dce6df;border:1px solid #d0ded4;border-radius:8px;min-height:500px}.board{width:100%;background:white}.board svg{width:100%;height:auto;display:block}.board[hidden]{display:none}footer{font-size:12px;color:#779080;padding:15px 0;line-height:1.8}.source-links a{color:#35694f;margin-right:15px;font-size:12px}.small{font-size:11px;opacity:.75}.mobile-select{display:none}@media(max-width:900px){aside{display:none}main{margin:0;padding:12px}.topbar{display:block}.controls{margin-top:12px}.mobile-select{display:inline-block;padding:8px;border:1px solid #ccdacf;max-width:100%;margin-top:10px}.stage{min-height:200px}}@media print{aside,.topbar,.status,.source-links,footer,.mobile-select{display:none}main{margin:0;padding:0}.stage{border:0;overflow:visible;background:white}.board,.board[hidden]{display:block!important;width:100%!important;break-after:page}@page{size:A3 landscape;margin:10mm}}</style></head><body>
<aside><div class="small">ENAWY GRADUATION PROJECT</div><h1>System design</h1><p>Twelve connected views, from the clinical scenario to the proposed screens.</p><input id="search" placeholder="Find a diagram" aria-label="Find a diagram">__NAV__<p>Version 0.1<br>16 December 2026<br>Editable sources stay in Git.</p></aside>
<main><div class="topbar"><h2 id="board-title"></h2><div class="controls"><button id="prev" aria-label="Previous diagram">Previous</button><button id="next" aria-label="Next diagram">Next</button><button id="zoom-out" aria-label="Zoom out">-</button><button id="fit">Fit</button><button id="zoom-in" aria-label="Zoom in">+</button><a class="control" href="System_Design_2026-12-16.pdf">Open PDF</a></div></div><select id="mobile-select" class="mobile-select" aria-label="Select diagram"></select>
<div class="status"><strong>Proposed design, not a deployed clinical system.</strong> Architecture, security and wireframes describe the target application. The current executable demo uses supplied reference masks; AI inference and production authentication remain pending.</div><div class="stage" id="stage">__SECTIONS__</div><p class="source-links"><a id="svg-download" download>Download editable SVG</a><a id="mermaid-download" download>Mermaid source</a><a href="design-spec.json">Layout specification</a><a href="README.md">Design notes</a></p><footer>Use Previous / Next, the keyboard arrow keys, or the sidebar. Fit restores the full page; zoom allows detailed inspection. All diagrams are embedded locally, with no runtime external requests. Wireframes show structure, not functional product screens.</footer></main>
<script>const boards=__DATA__;let page=0,zoom=1;const el=id=>document.getElementById(id);const select=el('mobile-select');boards.forEach((b,i)=>{const o=document.createElement('option');o.value=i;o.textContent=`${i+1}. ${b.title}`;select.append(o)});function show(i){page=(i+boards.length)%boards.length;document.querySelectorAll('.board').forEach((e,k)=>{e.hidden=k!==page;e.style.width=(zoom*100)+'%'});document.querySelectorAll('.nav-item').forEach((e,k)=>{e.classList.toggle('active',k===page);e.setAttribute('aria-current',k===page?'page':'false')});el('board-title').textContent=`${String(page+1).padStart(2,'0')} / ${boards[page].title}`;el('svg-download').href='diagrams/'+boards[page].id+'.svg';el('mermaid-download').href='diagrams/'+boards[page].id+'.mmd';select.value=page;history.replaceState(null,'','#'+boards[page].id)}document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>show(+b.dataset.page));el('prev').onclick=()=>show(page-1);el('next').onclick=()=>show(page+1);el('zoom-in').onclick=()=>{zoom=Math.min(2.5,zoom+.25);show(page)};el('zoom-out').onclick=()=>{zoom=Math.max(.5,zoom-.25);show(page)};el('fit').onclick=()=>{zoom=1;show(page)};select.onchange=()=>show(+select.value);el('search').oninput=e=>{document.querySelectorAll('.nav-item').forEach(b=>b.hidden=!b.dataset.search.includes(e.target.value.toLowerCase()))};document.addEventListener('keydown',e=>{if(['INPUT','SELECT'].includes(document.activeElement.tagName))return;if(e.key==='ArrowRight')show(page+1);if(e.key==='ArrowLeft')show(page-1)});const initial=boards.findIndex(b=>location.hash==='#'+b.id);show(initial<0?0:initial);</script></body></html>'''
    return html.replace('__NAV__',nav).replace('__SECTIONS__',sections).replace('__DATA__',json.dumps([{'id':b['id'],'title':b['title']} for b in boards]))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true');args=parser.parse_args()
    spec=json.loads((DEST/'design-spec.json').read_text(encoding='utf-8'));boards=spec['boards'];validate(boards)
    if args.check:print(f'OK: {len(boards)} boards, unique IDs, valid endpoints and in-bounds orthogonal connectors');return
    diagram_dir=DEST/'diagrams';diagram_dir.mkdir(exist_ok=True)
    pdf=canvas.Canvas(str(DEST/'System_Design_2026-12-16.pdf'),pagesize=landscape(A3),invariant=1)
    pdf.setTitle('Brain MRI Workflow - System Design v0.1');pdf.setAuthor('Enawy graduation project')
    svgs=[];markdown=['# Design atlas\n','Proposed design, not a claim of implemented production features.\n']
    for i,b in enumerate(boards,1):
        svg=render_board(b,i,len(boards),pdf);svgs.append(svg)
        (diagram_dir/(b['id']+'.svg')).write_text(svg,encoding='utf-8',newline='\n')
        source=mermaid(b);(diagram_dir/(b['id']+'.mmd')).write_text(source,encoding='utf-8',newline='\n')
        markdown += [f'## {i}. {b["title"]}\n',b['subtitle']+'\n',f'![{b["title"]}](diagrams/{b["id"]}.svg)\n',b['notes']+'\n',f'<details><summary>Editable Mermaid source</summary>\n\n```mermaid\n{source}```\n\n</details>\n']
    pdf.save();(DEST/'index.html').write_text(gallery(boards,svgs),encoding='utf-8',newline='\n')
    (DEST/'atlas.md').write_text('\n'.join(markdown),encoding='utf-8',newline='\n')
    print(f'Rendered {len(boards)} SVG + Mermaid sources, offline HTML atlas and {len(boards)}-page vector PDF')

if __name__=='__main__':main()
