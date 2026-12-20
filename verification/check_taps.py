import klayout.db as k
import sys
from collections import Counter
l=k.Layout()
l.read(sys.argv[1])
t=l.top_cell()
assert t.name=='ibex_core'
def shapes(cell,n): return k.Region(cell.begin_shapes_rec(l.layer(n,0)))
tap=l.cell('TAPCELL_X1')
taprefs=[i for i in t.each_inst() if i.cell.name=='TAPCELL_X1']
print('Direct tap references:',len(taprefs),flush=True)
for c in l.each_cell():
    active=k.Region(c.shapes(l.layer(1,0)))
    if not active.is_empty():
        uncovered=active.not_interacting(k.Region(c.shapes(l.layer(4,0)))+k.Region(c.shapes(l.layer(5,0)))+k.Region(c.shapes(l.layer(9,0))))
        if uncovered.count(): print('Unimplanted active without poly:',c.name,uncovered.count(),flush=True)
nt=k.LayoutToNetlist('ibex_core',l.dbu)
layers={}
for n in range(11,28):
    r=shapes(t,n)
    nt.register(r,'L'+str(n))
    layers[n]=r
    nt.connect(r)
    if n>11:nt.connect(layers[n-1],r)
nt.extract_netlist()
def net(n,pt):
    v=nt.probe_net(layers[n],pt)
    return v.cluster_id if v else None
supply={}
for s in t.shapes(l.layer(23,0)).each():
    if s.is_text() and s.text.string in ['VDD','VSS']:
        supply[s.text.string]=net(23,k.Point(s.text.x,s.text.y))
print('M7 net IDs:',supply,flush=True)
assert len(set(supply.values()))==2 and None not in supply.values()
for well,name in [(2,'VSS'),(3,'VDD')]:
    w=shapes(t,well).merged()
    anchors=shapes(tap,10)&shapes(tap,well)&shapes(tap,1)&shapes(tap,11)
    hits=k.Region()
    counts=Counter()
    for i in taprefs:
        for tr in i.cell_inst.each_trans():
            for poly in anchors.each():
                q=poly.transformed(tr)
                cid=net(11,q.bbox().center())
                counts[cid]+=1
                if cid==supply[name]:hits.insert(q)
    print(name,'contacts by M1 net ID:',counts,'well regions:',w.count(),'without expected tap:',w.not_interacting(hits).count())
