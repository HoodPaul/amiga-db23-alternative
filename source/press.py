"""DB23 D1.8 hand finishing tools J0.2. Units mm, same coordinates as D1.8.
Python 3.12 with CadQuery 2.8. Run python press.py in an empty directory with
direct.py, verify.py, motion.py from the original D1.8 Source on PYTHONPATH.
Neither the D1.8 parts nor their files are modified.
"""
from direct import *
from math import atan2, asin,hypot,degrees
ROOT=Path('DB23-D1.8-Jig-J0.2')
TW=.84                      # slot 1.24
FENCE=(25.80+WIDTH)/2        # seated right fence, nominal max eccentricity .0825
TAIL=STOCK/2
BASE=-4.60
LEDGE=-.40
BLOCK=REAR+.45
BACKEND=20.60+EXTRA
GAP=.82
PEG=20.8
DROP=2.5
SHOULDER=Y1+TAIL-GAP
CLEAT=2.50
PEG_W=4.20
PEG_H=2.10
# Earlier transition than the finished wire to clear the moving return.
Z0=.60
R0=.67
R1=1.37
Z1=L-R
FLAT=Y1+TAIL
BULGE=WEB+R1
ht=Z1-Z0
w=BULGE-FLAT-R0-R1
ang=atan2(w,ht)+asin((R0+R1)/hypot(w,ht))
def finger(x,lower):
    # YZ profile. Every part can be withdrawn towards the rear (+Y).
    f=cq.Workplane('YZ',origin=(x-TW/2,0,0))
    if lower:
        c=FLAT+R0; d=WEB
        f=(f.moveTo(FLAT,-.78).lineTo(FLAT,Z0)
           .threePointArc((c-R0*cos(ang/2),Z0+R0*sin(ang/2)),(c-R0*cos(ang),Z0+R0*sin(ang)))
           .lineTo(d+R1*cos(ang),Z1-R1*sin(ang))
           .threePointArc((d+R1*cos(ang/2),Z1-R1*sin(ang/2)),(BULGE,Z1))
           .lineTo(BULGE+.25,4.32).lineTo(BLOCK+.6,4.32))
    else:
        y=Y2+TAIL
        f=(f.moveTo(y,-.78).lineTo(y,6.48).lineTo(y+.32,7.08).lineTo(BLOCK+.60,7.08))
    return f.lineTo(BLOCK+.6,-.78).close().extrude(TW).val()
def pad(x):
    # Rectangular peg with a tapered insertion end.
    y=SHOULDER
    sh=box(x-3.18,x+3.18,y,FLAT+.35,BASE,LEDGE)
    peg=box(x-PEG_W/2,x+PEG_W/2,y-CLEAT,y+.2,-DROP-PEG_H/2,-DROP+PEG_H/2)
    e=[a for a in peg.Edges() if abs(a.Center().y-y+CLEAT)<.0001]
    return sh.fuse(peg.chamfer(.30,None,e)).clean()
def keeper(sample=False):
    left=9.92 if sample else -24.55
    # Slightly shorter than the pegs. Full depth at the tails. Edge bevels.
    b=box(left,24.55,SHOULDER-2.4,SHOULDER,BASE,LEDGE)
    b=b.fillet(.58,[e for e in b.Edges() if e.BoundingBox().ylen>2.39])
    for x in ([PEG] if sample else [PEG,-PEG]):
        p=box(x-PEG_W/2-.24,x+PEG_W/2+.24,SHOULDER-3,SHOULDER+.1,
              -DROP-PEG_H/2-.22,-DROP+PEG_H/2+.22)
        b=b.cut(p)
    return b.clean()
def mark(s,n,sample):
    # Numerals recessed into the broad back of the tool, legible roof down.
    x=17.25 if sample else 0
    cy=.2 if n==11 else 3.5
    def stroke(x0,x1,z0,z1):return box(x+x0,x+x1,BACKEND-.44,BACKEND+.1,cy-z1,cy-z0)
    tools=[stroke(-2.35,-1.47,-2.35,2.35)]
    if n==11:tools+=[stroke(1.03,1.91,-2.35,2.35)]
    else:
        tools.extend([stroke(.05,3.15,t-.4,t+.4) for t in (-1.95,0,1.95)])
        tools.extend([stroke(2.31,3.15,.10,1.9),stroke(.05,.89,-1.9,-.10)])
    for t in tools:s=s.cut(t)
    return s.clean()
def body(lower=True,sample=False):
    n=11 if lower else 12
    active=xs(n)[-2:] if sample else xs(n)
    left=9.92 if sample else -24.55
    high=4.72 if lower else H
    y=FLAT if lower else Y2+TAIL
    s=box(left,29.15,BLOCK,BACKEND,BASE,high)
    if lower:
        for x in ([1] if sample else [-1,1]):
            l,r=sorted((17.0*x,(29.15 if x==1 else 24.55)*x))
            s=s.fuse(box(l,r,BLOCK,BACKEND,4.40,H))
    # Tails bear on a continuous flat face below the board, between the pegs.
    s=s.fuse(box(left,24.55,y,BLOCK+.20,BASE,LEDGE))
    # A single outside fence can be biased lightly onto either D1.8 width.
    rail=box(FENCE,29.15,2.05,BACKEND,0,H)
    rail=rail.chamfer(.75,None,[e for e in rail.Edges() if e.BoundingBox().zlen>12 and e.Center().y<2.1])
    s=s.fuse(rail,box(FENCE,29.15,BLOCK,BACKEND,-.3,H)).clean()
    for x in ([PEG] if sample else [PEG,-PEG]):
        # Leave the rear nut opening free. Stop only on solid plastic.
        for a,b in [(.78,5.85),(10.26,12.00)]:
            s=s.fuse(box(x-3.12,x+3.12,REAR,BLOCK+.35,a,b))
        if lower:s=s.fuse(pad(x))
    s=s.fuse(*[finger(x,lower) for x in active]).clean()
    # Soften the outside rear edges. Keep the bearing planes flat.
    es=[e for e in s.Edges() if e.BoundingBox().zlen>5 and e.Center().y>BACKEND-.01 and
        (abs(e.Center().x-left)<.01 or e.Center().x>29.14)]
    if es:s=s.fillet(1.10,es)
    return mark(s,n,sample)
def items():
    for sample in (True,False):
        a='A' if sample else 'B'
        b='Trial' if sample else 'Full'
        for i,n in enumerate(['Lower','Keeper','Upper']):
            name=f'{a}{i+1}-{b}-{n}'
            s=keeper(sample) if i==1 else body(i==0,sample)
            yield name,s
def build():
    for folder in ['CAD','Print']:(ROOT/folder).mkdir(parents=True,exist_ok=True)
    results={}
    for name,s in items():
        print(name,s.isValid(),s.Volume(),flush=True)
        assert s.isValid() and len(s.Solids())==1
        stp=ROOT/'CAD'/(name+'.step')
        s.exportStep(str(stp))
        a=cq.importers.importStep(str(stp)).val()
        assert a.isValid() and len(a.Solids())==1 and abs(a.Volume()-s.Volume())<.001
        p=s.rotate((0,0,0),(1,0,0),-90)
        b=p.BoundingBox()
        p=p.translate((-b.xmin,-b.ymin,-b.zmin))
        stl=ROOT/'Print'/(name+'.stl')
        p.exportStl(str(stl),tolerance=.004,angularTolerance=.055,relative=False)
        m=meshcheck(stl)
        assert abs(m['mesh_mm3']-s.Volume())/s.Volume()<.001
        results[name]=dict(step_valid=True,size=[round(q,4) for q in [b.xlen,b.ylen,b.zlen]],**m)
    (ROOT/'Mesh-checks.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':build()
