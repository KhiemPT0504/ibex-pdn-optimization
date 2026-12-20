import runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
db=runpy.run_path(str(root/'verification/check_taps.py'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
k=db['k']
scale=db['l'].dbu
def draw(mode):
    f,ax=plt.subplots(figsize=(7,7))
    ax.set_position([0,0,1,1])
    ax.axis('off')
    ax.set_xlim(0,239.28)
    ax.set_ylim(0,239.28)
    for n in (17,23):
        polys=[]
        colors=[]
        for p in db['layers'][n].each():
            if mode=='power':
                box=p.bbox()
                if max(box.width(),box.height())*scale<200 or not p.is_box(): continue
                signal=db['net'](n,box.center())
                if signal not in db['supply'].values(): continue
                color='#d55032' if signal==db['supply']['VDD'] else '#1664b5'
            else:color='#195699' if n==17 else '#df622b'
            colors.append(color)
            polys.append([(pt.x*scale,pt.y*scale) for pt in p.each_point_hull()])
        print(mode,n,len(polys))
        ax.add_collection(PolyCollection(polys,facecolors=colors,edgecolors='none'))
    f.savefig(root/'figures'/(mode+'.png'),dpi=240)
    plt.close(f)
for m in ('routing','power'):draw(m)
