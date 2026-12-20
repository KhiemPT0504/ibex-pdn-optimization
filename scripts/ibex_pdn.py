"""Run with python3 ibex_pdn.py in /lab/02_PDN. No third-party dependencies."""
import json, re, csv, statistics, sys
from pathlib import Path
from datetime import datetime
from html import escape

root=Path(sys.argv[1] if len(sys.argv)>1 else __file__).resolve()
if root.is_file(): root=root.parent
variants='base wide dense optimized capfix antfix'.split()
if not any((root/v).is_dir() for v in variants):
    sys.exit('Specify project folder: python3 ibex_pdn.py /lab/02_PDN')
out=root/'Portfolio'/datetime.now().strftime('PDN_%Y%m%d_%H%M%S_%f')
out.mkdir(parents=True)
blue='#1664b5'
red='#cd4036'
notes=[]
rows=[]
panels=[]
num=r'([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)'
def read(f):
    if f.is_file(): return f.read_text(errors='replace')
    notes.append('Missing: '+str(f.relative_to(root)))
    return ''
def val(s,pattern,scale=1):
    m=re.search(pattern,s,re.I|re.M)
    if m: return round(float(m[1])*scale,7)
def svg(name,title,body,h=440):
    content=f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="{h}" viewBox="0 0 800 {h}">
    <rect width="100%" height="100%" fill="white"/><g font-family="Arial,sans-serif" fill="#142e48">
    <text x="30" y="39" font-size="23" font-weight="bold">{escape(title)}</text>{body}</g></svg>'''
    (out/(name+'.svg')).write_text(content,encoding='utf8')
    panels.append(content)
def grid(s,r):
    units=val(s,r'UNITS DISTANCE MICRONS\s+'+num)
    die=re.search(r'DIEAREA\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)',s)
    block=re.search(r'(?ms)^\s*SPECIALNETS\s+\d+\s*;(.*?)^\s*END SPECIALNETS',s)
    if not (units and die and block): return False
    a,b,c,d=map(int,die.groups())
    r['die_width_um']=(c-a)/units
    r['die_height_um']=(d-b)/units
    k=610/max(c-a,d-b)
    lines=[]
    net=''
    for line in block[1].splitlines():
        m=re.match(r'\s*-\s+(\S+)',line)
        if m: net=m[1]
        if net not in ('VDD','VSS'): continue
        m=re.search(r'\b(?:NEW|ROUTED)\s+metal([47])\s+(\d+)\s+\+\s*SHAPE\s+STRIPE\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)\s*\(\s*([*]|-?\d+)\s+([*]|-?\d+)\s*\)',line,re.I)
        if not m: continue
        layer,w,x,y,u,v=m.groups()
        w,x,y=int(w),int(x),int(y)
        if w: lines.append((net,layer,w,x,y,x if u=='*' else int(u),y if v=='*' else int(v)))
    body=f'<text x="30" y="70">M4 + M7 stripes · {r["die_width_um"]:g} × {r["die_height_um"]:g} µm</text><text x="578" y="70" fill="{red}">━ VDD</text><text x="680" y="70" fill="{blue}">━ VSS</text><rect x="95" y="95" width="{(c-a)*k}" height="{(d-b)*k}" stroke="#9cafbf" fill="#f8fafc"/>'
    complete=True
    for layer in '47':
        for net in ['VDD','VSS']:
            group=[z for z in lines if z[:2]==(net,layer)]
            if not group:
                complete=False
                notes.append(f'{r["variant"]}: no {net} M{layer} stripes parsed')
                continue
            key='M'+layer+'_'+net
            pos=sorted(set(z[3 if layer=='4' else 4] for z in group))
            r[key+'_tracks']=len(pos)
            r[key+'_width_um']=statistics.median(z[2] for z in group)/units
            if len(pos)>1: r[key+'_pitch_um']=statistics.median(y-x for x,y in zip(pos,pos[1:]))/units
            for _,_,w,x,y,u,v in group:
                color=red if net=='VDD' else blue
                body+=f'<path d="M{95+(x-a)*k} {95+(d-y)*k}L{95+(u-a)*k} {95+(d-v)*k}" stroke="{color}" stroke-width="{w*k}"/>'
    if complete:
        body+='<text x="30" y="740" font-size="15">DEF SPECIALNETS · M1 rails and vias omitted · Crossings do not imply connections</text>'
        svg('PDN_'+r['variant'],'Ibex   /   '+r['variant'].upper(),body,765)
    return complete

metrics={'VDD_mV':'Worst VDD drop · mV','VSS_mV':'Worst VSS drop · mV','power_mW':'Total power · mW','area_um2':'Design area · µm²','setup_ps':'Worst setup slack · ps','hold_ps':'Worst hold slack · ps','cap':'Max capacitance violations','slew':'Max slew violations','fanout':'Max fanout violations'}
for variant in variants:
    def path(folder,name):
        return root/variant/folder/'nangate45'/'ibex'/variant/name
    r={'variant':variant}
    rows.append(r)
    ok=grid(read(path('results','6_final.def')),r)
    log=read(path('logs','6_report.log'))
    rpt=read(path('reports','6_finish.rpt'))
    r['area_um2']=val(log,r'Design area\s+'+num)
    r['power_mW']=val(log,r'Total power\s*:\s*'+num+r'\s+W\b',1000)
    net=''
    for line in log.splitlines():
        m=re.match(r'\s*Net\s*:\s*(\S+)',line)
        if m: net=m[1]
        if net in ('VDD','VSS') and 'Worstcase IR drop' in line:
            r[net+'_mV']=val(line,r'drop\s*:\s*'+num+r'\s+V\b',1000)
    for kind in ['cap','slew','fanout']:
        r[kind]=val(rpt,r'max\s+'+kind+r'\s+violation count\s+'+num)
    for typ,key in [('max','setup_ps'),('min','hold_ps')]:
        r[key]=val(rpt,r'worst slack\s+'+typ+r'\s+'+num,1000)
        if r[key] is None:
            for part in re.split(r'(?m)^\s*Startpoint:',rpt)[1:]:
                if re.search(r'Path Type:\s*'+typ+r'\b',part,re.I):
                    slack=val(part,r'^\s*'+num+r'\s+slack\s+\((?:MET|VIOLATED)\)')
                    if slack is not None:
                        r[typ+'_first_path_ps']=round(slack*1000,5)
                        break
    jf=path('logs','6_report.json')
    if jf.is_file():
        try:
            timing=json.loads(jf.read_text())
            for mode in ('setup','hold'):
                value=timing.get('finish__timing__'+mode+'__ws')
                if value is not None:
                    r[mode+'_ps']=round(float(value)*1000,6)
        except (ValueError,TypeError,AttributeError):
            notes.append(variant+' invalid timing JSON')
    absent=[key for key in metrics if r.get(key) is None]
    if absent: notes.append(variant+' missing metrics: '+', '.join(absent))
    print(variant,'PDN OK' if ok else 'PDN incomplete','| VDD mV:',r.get('VDD_mV'),'| missing:',','.join(absent) or '-')
with (out/'metrics.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
    writer.writeheader()
    writer.writerows(rows)
for key,title in metrics.items():
    values=[r[key] for r in rows if r.get(key) is not None]
    if not values: continue
    lo=min([0]+values)
    hi=max([0]+values)
    scale=485/(hi-lo or 1)
    zero=160-lo*scale
    body=f'<path stroke="#a9bacc" d="M{zero} 62v330"/>'
    for i,r in enumerate(rows):
        v=r.get(key)
        y=90+i*55
        body+=f'<text x="30" y="{y}">{r["variant"].title()}</text>'
        if v is not None:
            color=red if v<0 or (key in ("cap","fanout","slew") and v>0) else ("#008777" if i==5 else blue)
            body+=f'<rect x="{min(zero,zero+v*scale)}" y="{y-19}" width="{abs(v)*scale}" height="24" fill="{color}"/>'
        label='N/A' if v is None else f'{v:g}'
        body+=f'<text x="760" y="{y}" text-anchor="end">{label}</text>'
    svg(key,title,body)
dots=''
for i,r in enumerate(rows):
    x,y=r.get('area_um2'),r.get('VDD_mV')
    if x is not None and y is not None:
        dots+=f'<text x="30" y="{95+i*48}">{r["variant"].title()}</text><text x="315" y="{95+i*48}">{x:g}</text><text x="590" y="{95+i*48}">{y:g}</text>'
if dots: svg('comparison','Variant                         Area (µm²)                  VDD drop (mV)',dots,385)
(out/'checks.txt').write_text('\n'.join(notes) or 'All requested fields found.')
html='''<!doctype html><meta charset="utf-8"><title>Ibex PDN</title><style>body{font:16px Arial;background:#eef3f7;color:#142e48;max-width:1100px;margin:30px auto}svg{width:100%;height:auto;margin:10px 0}pre{white-space:pre-wrap}</style><h1>Ibex / Nangate45 · PDN study</h1><p>As routed · DEF stripe widths and same-net pitches are medians. Timing assumes ns. N/A means unavailable. First-path values in CSV are not worst-slack summaries.</p>'''
(out/'index.html').write_text(html+'<pre>'+escape('\n'.join(notes))+'</pre>'+''.join(panels),encoding='utf8')
print('Saved:',out/'index.html')
