"""Print area on the first layers (SPEC 3): the circle, minus where the Eddy board meets the back bed knob
(below Z_KNOB) and where a carriage reaches its rail's mounting block. Draws docs/images/print-area-first-layers.png.
Numbers: Klipper values of 2026-12-27; knob and board sizes from kossel.FCStd; +3 mm for the ribbon cable.

Bed stack (owner, measured 2026-12-28): magnetic sheet 2.0 mm, PEI sheet 1.0 mm, so the print surface is 3.0 mm above
the aluminium bed. The first run (2026-12-27) used the 0.6 mm stack then modelled: its heights above the bed were
2.4 mm too generous (knob limit Z 5.8, carriage limit taken at the wrong level). LIFT corrects both."""
import numpy as np, math, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","docs","images","print-area-first-layers.png")
LIFT=3.0-0.6            # print surface above the level the limits below were first worked out for
Z_KNOB=5.8-LIFT         # the board's connector tab clears the back knob from this nozzle height
R,L=142.09,267.0
ang={"A":210.44,"B":330.52,"C":90.0}
D=R+111.1
hmin=math.sqrt(L*L-D*D)
def carriage_ok(x,y,z=0.0):
    ok=np.ones_like(x,bool)
    for a in ang.values():
        tx,ty=R*math.cos(math.radians(a)),R*math.sin(math.radians(a))
        d2=(x-tx)**2+(y-ty)**2
        ok&=np.sqrt(np.maximum(L*L-d2,0))+z+LIFT>=hmin
    return ok
kc,kr=145.6,7.9
def knob_hit(x,y,extra=0.0):
    hit=np.zeros_like(x,bool)
    for hw,reach in ((4.0,44.7+extra),(19.0,39.7),(19.0,36.5)):
        dx=np.maximum(np.abs(x)-hw,0.0)
        dy=np.maximum(kc-(y+reach),0.0)
        hit|=(dx*dx+dy*dy<=kr*kr)&(y<kc)
    return hit
g=np.arange(-125,125.01,0.25); X,Y=np.meshgrid(g,g); r=np.hypot(X,Y)
def area(m): return m.sum()*0.25**2/100
for rad in (105,109,115):
    c=r<=rad
    print("RES r %d: circle %.0f cm2 | carriage limit (Z0) %.1f cm2 | back knob (CAD) %.1f cm2, (ribbon +3) %.1f cm2"%(
        rad,area(c),area(c&~carriage_ok(X,Y)),area(c&knob_hit(X,Y)),area(c&knob_hit(X,Y,3.0))))
print("RES knob limit applies below Z %.1f"%Z_KNOB)
for z in (0,2,5,8,10,11,13):
    m=carriage_ok(X,Y,z); print("RES Z %2d: reach opposite a tower %.1f"%(z, (-Y[(np.abs(X)<0.2)&m]).max()))
for xx in (0,10,12,19,25,27,28):
    col=knob_hit(np.full_like(g,xx),g,3.0); print("RES X %2d: back limit (ribbon +3) Y %s"%(xx, ("%.1f"%g[col].min()) if col.any() else "none"))
fig,ax=plt.subplots(figsize=(7.2,7.2))
ok=(r<=115)&carriage_ok(X,Y)&~knob_hit(X,Y,3.0)
ax.contourf(X,Y,ok.astype(float),levels=[0.5,1.5],colors=["#cfe8cf"])
ax.contourf(X,Y,((r<=115)&~carriage_ok(X,Y)).astype(float),levels=[0.5,1.5],colors=["#f2b8a0"])
ax.contourf(X,Y,((r<=115)&knob_hit(X,Y,3.0)).astype(float),levels=[0.5,1.5],colors=["#d9534f"])
t=np.linspace(0,2*np.pi,400)
for rad,ls,lab in ((115,"-","r 115 (designed print radius)"),(109,"--","r 109 (print_radius and slicer bed 218)"),(105,":","r 105")):
    ax.plot(rad*np.cos(t),rad*np.sin(t),"k",ls=ls,lw=1,label=lab)
ZONE=[(-32,105.3),(-32,100),(-24,93),(-16,93),(-16,90),(-9,85),(9,85),(16,90),(16,93),(24,93),(32,100),(32,105.3),(16,108.9),(0,110),(-16,108.9)]
ax.add_patch(plt.Polygon(ZONE,closed=True,fill=False,ec="#7a0000",lw=1.5,label="slicer exclusion area (notch + 5 mm)"))
for n,a in ang.items():
    ax.annotate("tower "+n,(119*math.cos(math.radians(a)),119*math.sin(math.radians(a))),ha="center",va="center",fontsize=9)
ax.plot([0],[0],"k+"); ax.set_aspect("equal"); ax.set_xlim(-128,128); ax.set_ylim(-128,128)
ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
ax.set_title("Nozzle positions allowed on the first layers (Z < %.1f)\ngreen"%Z_KNOB+": free   orange: carriage on the rail's mounting block   red: Eddy board on the back knob",fontsize=9)
ax.legend(loc="lower center",fontsize=8,ncol=2,frameon=False,bbox_to_anchor=(0.5,-0.2))
fig.savefig(OUT,dpi=130,bbox_inches="tight"); print("RES saved")
