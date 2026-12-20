from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
root=Path(__file__).resolve().parents[1]
with (root/'data/metrics.csv').open(encoding='utf-8-sig') as f:
 rows=list(csv.DictReader(f))
assert [r['variant'] for r in rows]=='base wide dense optimized capfix antfix'.split()
labels=[r['variant'].title() for r in rows]
def col(k):return [float(r[k]) for r in rows]
def change(k):return [(x/col(k)[0]-1)*100 for x in col(k)]
with (root/'data/deltas.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['variant','VDD_change_pct','VSS_change_pct','power_change_pct','area_change_pct','setup_change_ps','hold_change_ps','cap_count_change'])
 for i,v in enumerate(labels):w.writerow([v]+[round(change(k)[i],3) for k in ['VDD_mV','VSS_mV','power_mW','area_um2']]+[col(k)[i]-col(k)[0] for k in ['setup_ps','hold_ps','cap']])
navy='#102e46';teal='#007968';blue='#3466a1';red='#bc4830';gray='#51677a';pale='#edf4f6'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':navy,'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
def text(x,y,s,n=10,c=navy,b=False,ha='left'):
 fig.text(x,y,s,fontsize=n,color=c,weight='bold' if b else 'normal',ha=ha,va='top',linespacing=1.55)
def page(num,title,sub):
 global fig
 fig=plt.figure(figsize=(8.3,11.7))
 text(.07,.951,'IBEX    /    PHYSICAL DESIGN                                      NANGATE45     •     OPENROAD',9,teal,True)
 text(.07,.90,title,22,navy,True);text(.07,.852,sub,10,gray)
 text(.07,.046,'RISC-V   /   ibex_core      •      PDN study                                      '+str(num)+'   /   4',9,gray)
def table(y,headers,values,xs):
 for i,line in enumerate([headers]+values):
  yy=y-i*.032
  fig.add_artist(plt.Rectangle((.067,yy-.026),.866,.032,transform=fig.transFigure,color=navy if i==0 else '#ddf3ed' if i==6 else pale if i%2 else 'white',zorder=-2))
  for x,s in zip(xs,line):text(x,yy,str(s),9,'white' if not i else navy,i in [0,6])
def plot(ax,key,limit,title):
 x=range(6);a=col(key)
 ax.set_ylim(*limit);ax.set_xlim(-.6,5.6)
 ax.axhline(0,color=gray,lw=.8)
 ax.set_title(title,loc='left',weight='bold',fontsize=11,pad=8)
 ax.set_xticks(list(x),labels,fontsize=8)
 ax.set_yticks([]);ax.tick_params(length=0,pad=8)
 for sp in ax.spines.values():sp.set_visible(False)
 colors=[red if (key=='setup_ps' and v<0) or (key=='cap' and v>0) else teal if i==5 else blue for i,v in enumerate(a)]
 ax.bar(x,a,width=.55,color=colors)
 for i,v in enumerate(a):ax.annotate(f'{v:.2f}' if key=='setup_ps' else f'{v:g}',(i,v),xytext=(0,4 if v>=0 else -4),textcoords='offset points',ha='center',va='bottom' if v>=0 else 'top',fontsize=9,weight='bold')
def charts(pos,keys,filename):
 for x,(k,lim,t) in zip([.07,.525],keys):plot(fig.add_axes([x,pos,.405,.155]),k,lim,t)
 from matplotlib.transforms import Bbox
 fig.savefig(root/'figures'/filename,dpi=200,bbox_inches=Bbox.from_extents(.035*8.3,(pos-.034)*11.7,.965*8.3,(pos+.195)*11.7))
with PdfPages(root/'Ibex_PDN_Final.pdf') as pdf:
 page(1,'Power delivery in the Ibex core','Six routed variants on a fixed 239.28 × 239.28 µm die  /  1.10 V supply')
 text(.07,.797,'Antfix reduced worst VDD drop by 46.3%',15,teal,True)
 text(.07,.759,'Compared with Base, Antfix gained 53.44 ps of setup slack and cleared all four maximum\ncapacitance violations. Reported cell area increased by 102 µm² (+0.35%).',10)
 charts(.51,[('VDD_mV',(0,4.6),'Worst VDD drop (mV)'),('VSS_mV',(0,3.2),'Worst VSS rise (mV)')],'rails.png')
 text(.07,.449,'Post-route comparison',13,navy,True)
 table(.402,['Variant','VDD','VSS','Setup','Hold','Cap¹','mW','µm²'],[[labels[i]]+[f'{float(r[k]):.2f}' if k.endswith('_ps') else f'{float(r[k]):g}' for k in ['VDD_mV','VSS_mV','setup_ps','hold_ps','cap','power_mW','area_um2']] for i,r in enumerate(rows)],[.078,.217,.30,.39,.506,.61,.70,.808])
 text(.07,.172,'VDD and VSS in mV. Setup and hold slack in ps. ¹ Maximum capacitance violations.',8.7,gray)
 text(.07,.134,'Optimized had the lowest VDD drop (1.87 mV), but retained three capacitance violations.\nDense had the lowest VSS rise (2.01 mV), but missed setup by 40.76 ps. Antfix and Capfix\nboth met setup and electrical limits. The 0.01 mV difference alone is a weak tie-breaker.',9.5)
 pdf.savefig(fig);plt.close(fig)
 page(2,'Grid geometry and verification','M4 carries vertical stripes. M7 carries horizontal stripes. Pitches refer to same-net tracks.')
 text(.07,.798,'What changed across the six runs',14,teal,True)
 text(.07,.758,'Base used 0.48 µm M4 stripes at 56 µm pitch. Wide increased width to 0.72 µm at the same\npitch. Dense and the three subsequent variants used 0.48 µm at 42 µm pitch, increasing\nM4 tracks from 4 VDD / 5 VSS to 6 / 6. M7 stayed at 1.40 µm width and 30 µm pitch (8 / 8).',9.6)
 charts(.478,[('setup_ps',(-55,48),'Worst setup slack (ps)'),('cap',(0,5.1),'Maximum capacitance violations')],'closure.png')
 text(.07,.422,'Why retain Antfix?',13,navy,True)
 text(.07,.388,'Antfix combines +31.06 ps setup slack with zero reported electrical violations. The supplied\nrun logs also confirm zero setup and hold violations, zero antenna net and pin violations,\na passing output equivalence check and zero KLayout DRC markers under FreePDK45.\nAt 1.10 V, its worst VDD drop of 2.03 mV is about 0.185% of the supply.',9.6)
 text(.07,.277,'Limits of the comparison',13,navy,True)
 text(.07,.241,'Antfix met hold timing (+86.18 ps). LVS matched with the adapted deck described on\npage 3. The four runs with identical M4/M7\ngeometry differ in their results, so stripe geometry alone cannot explain every change.\nReported power fell from 12.8 to 12.7 mW (0.78%), a single increment at the shown precision.',9.6)
 text(.07,.125,'Evidence   /   Original CSV, 6_report.json timing fields and Antfix terminal captures.\nMethod   /   Relative changes use Base as denominator. Slack changes use absolute ps.\nScope   /   Educational implementation study. No foundry signoff claim.',8.6,gray)
 pdf.savefig(fig);plt.close(fig)

 page(3,'Layout versus schematic','Antfix  /  ibex_core  /  KLayout 0.30.0  /  external FreePDK45 deck')
 text(.07,.798,'79 of 79 circuits matched with the adapted deck',15,teal,True)
 text(.07,.754,'The original GDS and concatenated CDL were unchanged for the matching run. The initial\ncomparison failed in 78 cell types and skipped the core. In INV_X1 the extracted NMOS\nbody used a separate PWELL pin. The reference tied both body and source to VSS.',9.7)
 table(.641,['Comparison','Result','Well warnings'],[['Original deck','Mismatch','4'],['PWELL added to the VSS group','Match','8'],['PWELL group + tap recognition','Match','0'],['Changed inverter input in a test copy','Mismatch','—']],[.082,.56,.72])
 text(.07,.449,'How the well connections were checked',13,navy,True)
 text(.07,.404,'The GDS contains 423 TAPCELL_X1 instances. Only this cell type contained active shapes\nwithout overlapping implant or polysilicon in the cell scan. The adapted deck treats these\nregions as taps according to the enclosing well. The original device comparison remains active.',9.5)
 text(.07,.315,'An independent geometry trace through metal and via layers reached the expected M7 rail\nfrom 846 contacts per supply. Each of 85 P-well regions and 85 N-well regions had at least\none corresponding tap. This check relies on the inferred tap type in the supplied layout.',9.5)
 text(.07,.218,'Negative control and scope',13,navy,True)
 text(.07,.178,'Changing the input of inverter X_14554_ from _00420_ to VSS in a separate CDL copy caused\na mismatch. This tests sensitivity to one wiring fault. The rule adaptation is specific to this\nGDS and library. It does not establish implant correctness or foundry signoff.',9.5)
 text(.07,.086,'Evidence   /   LVS_Debug.zip, KLayout comparison databases, tap trace and test logs.',8.6,gray)
 pdf.savefig(fig);plt.close(fig)

 page(4,'Routing and power distribution','Antfix   /   ibex_core   /   239.28 µm × 239.28 µm   /   extracted from 6_final.gds')
 for left,mode,title in [(.07,'routing','M4 and M7 routing'),(.53,'power','Long supply straps')]:
    text(left,.794,title,13,teal,True)
    ax=fig.add_axes([left,.477,.40,.284])
    ax.imshow(plt.imread(root/'figures'/(mode+'.png')))
    ax.axis('off')
 text(.07,.46,'Blue   M4     /     Orange   M7',9,navy,True)
 text(.53,.46,'Blue   VSS     /     Red   VDD',9,navy,True)
 text(.07,.398,'Which wires carry power?',13,navy,True)
 text(.07,.356,'The left view includes both signal and supply routes. The right view shows M4 and M7\nrectangles at least 200 µm long connected to the labeled supply nets. Connectivity was\ntraced across the metal and via stack. Short segments and local rails are omitted.',9.7)
 text(.07,.256,'Docker recheck confirmed the match',13,teal,True)
 text(.07,.214,'The project owner repeated the adapted-deck comparison in Docker with KLayout 0.30.12.\nThe terminal reported a match in 41 seconds and wrote tapcheck.cir and tapcheck.lvsdb.\nThe 79-circuit count comes from the separate KLayout 0.30.0 database on page 3.',9.7)
 text(.07,.104,'Source   /   GDS geometry and owner-provided terminal capture, 20 December 2026.\nThe two colors in the supply view identify nets, independent of layer.',8.6,gray)
 pdf.savefig(fig);plt.close(fig)
