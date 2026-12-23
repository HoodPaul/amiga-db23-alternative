"""Amiga DB23 D1.8. Rebuild in a fresh directory with CadQuery 2.8 / Python 3.12.
Paul of UK Computing Limited and Jon of JMC Electronics, with AI assistance through Codex.
Flange front Y0. Board top Z0. All dimensions in mm.
"""
from pathlib import Path
import cadquery as cq
from math import pi,cos,sin,sqrt
from collections import Counter,defaultdict
import struct,json,sys
V=cq.Vector
A=22.135; B=9.50; Z=6.25; THICK=.65; H=12.50
T=THICK
OUT='DB23-D1.8'
P=2.77; DY=2.84; DZ=2.84
Y1=B-DY/2; Y2=B+DY/2; L=Z-DZ/2; U=Z+DZ/2
ROWS=[(11,Y1,L),(12,Y2,U)]
BODY=5.00; CUPS=8.50  # Paul measured both from back of metal flange
TIP=T+CUPS; BACK=T+BODY+.40; WEB=THICK+CUPS+.40
WIDTH=25.635; GUIDE_REAR=12.60; EXTRA=1.00; REAR=GUIDE_REAR+EXTRA; ROOF=1.00; SH=19.80
AF=5.80; SEAT=7.00; RECESS=2.70
FSTART=T+2.00; FEND=T+4.65; FSTOP=T+4.85
PILOT=4.00; DEPTH=8.90
RIM_D=4.725; BURR_D=5.20; BURR_H=.50
R=1.00; STOCK=.60; OD=1.80; BORE=1.20
LOWER=L
PAD_R=1.10; PAD_H=.48
# Individual round seats for the solder cups, then narrow bend slots.
CUP_CLEAR=2.20   # Includes 0.20 per side on an unsoldered 1.80 cup
# Front lead-in is conical, bounded by two flats to protect neighbouring walls.
MOUTH_H=2.60
MOUTH_W=2.34
TAPER_LEN=.40
assert CUP_CLEAR<MOUTH_W<MOUTH_H and P-MOUTH_W>=.42
GUIDE=1.24
G=.60
LOW_BACK=10.22
HIGH_BACK=GUIDE_REAR
# Lower kick-back. The metal and solder end at TIP. The tangent starts
# at WEB, with both bends entirely behind the end of the solder cup.
ALPHA=55*pi/180
CA=cos(ALPHA); SA=sin(ALPHA)
DIAG=(WEB-Y1+R*(2*CA-1))/SA
EXIT=L-R*(1+2*SA)-DIAG*CA
END_IN=2.0; END_UP=H-ROOF
SLOPE=END_IN/END_UP
GAUGE_DEPTH=2.0
LAST=5.5*P
FILL_EDGE=LAST+GUIDE/2
# Arc at the rear of each partition. Tangent at Z2.55, ending at the pad step.
ROOT_Z=2.55
HEEL=8.72
ARC_R=((LOW_BACK-HEEL)**2+(ROOT_Z-PAD_H)**2)/(2*(LOW_BACK-HEEL))
def curve_y(z):
    return LOW_BACK-ARC_R+sqrt(ARC_R**2-(ROOT_Z-z)**2)
def limit_x(z):
    return SH-END_IN+z*SLOPE
assert LOW_BACK<=Y2-G and FILL_EDGE>5*P+PAD_R
assert FILL_EDGE<17.3 and END_IN<SH-17.3

TOE=4.65
assert DIAG>0 and EXIT>PAD_H and WEB>TIP
def return_region(x,width,h,front,back,bottom):
    # Offset the centreline along its normal, including the reverse radius.
    # The far side is open all the way to the rear for straight lead insertion.
    v=R+h; w=R-h; phi=ALPHA+pi/2
    return (cq.Workplane('YZ',origin=(x-width/2,0,0))
            .moveTo(front,L+h).lineTo(back,L+h).lineTo(back,bottom)
            .lineTo(Y1-h,bottom).lineTo(Y1-h,EXIT)
            .threePointArc((Y1+R-v*cos(ALPHA/2),EXIT+v*sin(ALPHA/2)),(Y1+R-v*CA,EXIT+v*SA))
            .lineTo(WEB+w*CA,L-R-w*SA)
            .threePointArc((WEB+w*sin(phi/2),L-R+w*cos(phi/2)),(WEB,L-h))
            .lineTo(front,L-h).close().extrude(width).val())

RAIL_Z=0.
def xs(n): return [(k-(n-1)/2)*P for k in range(n)]
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def cyl(p,d,h,axis=(0,0,1)):return cq.Solid.makeCylinder(d/2,h,V(*p),V(*axis))
def cone(p,d0,d1,h,axis=(0,0,1)):return cq.Solid.makeCone(d0/2,d1/2,h,V(*p),V(*axis))
def prism(plane,org,points,length):
    return cq.Workplane(plane,origin=org).polyline(points).close().extrude(length).val()
def hex2(a):
    r=a/sqrt(3)
    return [(r*cos(pi/6+i*pi/3),r*sin(pi/6+i*pi/3)) for i in range(6)]
def nut(x,y,z,af,h):
    return prism('XY',(x,y,z),hex2(af),h)
def end(insert=False):
    w=25.8 if insert else WIDTH
    e=box(17.3,w,T,REAR,0,H)
    for y,r in ((REAR,.55),(T,.5)):
        edges=[i for i in e.Edges() if i.BoundingBox().zlen>12 and abs(i.Center().y-y)<.01 and (y==REAR or i.Center().x>w-.01)]
        e=e.fillet(r,edges)
    # Full side taper in the socket opening, 35.60 at Z0 to 39.60 at Z11.50.
    # Cut the front nut access AFTER forming this wall to preserve centre loading.
    taper=[(16,-1),(limit_x(-1),-1),(SH,END_UP),(16,END_UP)]
    e=e.cut(prism('XZ',(0,BACK,0),taper,BACK-T+1))
    # Front M3 nut, insert from centre with flats vertical
    a=AF/2; b=AF/sqrt(3)
    profile=[(-6,-b),(0,-b),(a,-b/2),(a,b/2),(0,b),(-6,b)]
    e=e.cut(prism('XZ',(A,FEND,Z),profile,FEND-FSTART))
    # Shallow cylindrical relief for the rolled rear edge of the flange hole.
    # The taper leaves material around the complete counterbore.
    e=e.cut(cyl((A,T-1,Z),3.5,FSTOP-T+1,(0,1,0)),
            cyl((A,T-.1,Z),BURR_D,BURR_H+.1,(0,1,0)))
    if insert:
        # Blind from the motherboard. Set insert just below bearing face.
        e=e.cut(cyl((A,B,-1),PILOT,DEPTH+1))
        e=e.cut(cone((A,B,-.01),PILOT+.62,PILOT,.31))
    else:
        # Rear loading from +Y. Upper stop keeps the outside roof unbroken.
        notch=[(-a,5),(-a,-b/2),(0,-b),(a,-b/2),(a,5)]
        e=e.cut(prism('XY',(A,B,SEAT),notch,RECESS))
        e=e.cut(cyl((A,B,-1),3.60,11.60))
        # Roof-down bridging under the nut. The first two 0.08 mm layers
        # span the slot in straight strips. The next two bridge at 90 deg.
        # This supports the circular bore without a breakaway membrane.
        e=e.cut(box(A-a,A+a,B-1.80,B+1.80,SEAT-.16,SEAT+.04))
        e=e.cut(box(A-1.80,A+1.80,B-1.80,B+1.80,SEAT-.32,SEAT+.04))
    return e.clean()
def scallop(x,y,r,bottom,top):
    # Semicircular seat opening towards the back so a bent wire can drop in.
    return (cq.Workplane("XY",origin=(0,0,bottom)).moveTo(x-r,y+2.4+EXTRA)
            .lineTo(x-r,y).threePointArc((x,y-r),(x+r,y))
            .lineTo(x+r,y+2.4+EXTRA).close().extrude(top-bottom).val())

def wire_channel(x,y,z):
    if y==Y1:
        return return_region(x,GUIDE,G,BACK-.1,REAR+1,-1)
    # Clear a horizontal wire and its entire sweep to the vertical stop.
    # The internal corner has a true radius, not a square step.
    r=R-G; yc=y-R; zc=z-R
    return (cq.Workplane("YZ",origin=(x-GUIDE/2,0,0))
        .moveTo(BACK-.1,z+G).lineTo(REAR+1,z+G).lineTo(REAR+1,-1)
        .lineTo(y-G,-1).lineTo(y-G,zc)
        .threePointArc((yc+r/sqrt(2),zc+r/sqrt(2)),(yc,zc+r))
        .lineTo(BACK-.1,z-G).close().extrude(GUIDE).val())

def lead_in():
    # Make one cutter at the origin and translate to each cup axis. The
    # overruns avoid coincident faces with the entrance and main bore.
    extra=.025
    slope=(MOUTH_H-CUP_CLEAR)/TAPER_LEN
    tool=cone((0,-extra,0),MOUTH_H+extra*slope,CUP_CLEAR-extra*slope,
              TAPER_LEN+2*extra,(0,1,0))
    return tool.intersect(box(-MOUTH_W/2,MOUTH_W/2,-1,1,-2,2)).clean()

def core(coupon=False):
    # D1.8. The roof, wire guides and board-bearing toe are a single spine.
    # No suspended bars. The setback below the upper row keeps the two
    # staggered banks of descending slots at different depths.
    # Keep the wire trajectory. Extend the material BETWEEN the leads.
    # The new outer arc descends to the pad step without shifting the board edge.
    s=(cq.Workplane('YZ',origin=(-17.95,0,0))
        .moveTo(T,H).lineTo(REAR,H).lineTo(REAR,U+G).lineTo(HIGH_BACK,U+G).lineTo(HIGH_BACK,L+G).lineTo(LOW_BACK,L+G)
        .lineTo(LOW_BACK,ROOT_Z).threePointArc((curve_y(1.60),1.60),(HEEL,PAD_H))
        .lineTo(HEEL,0).lineTo(TOE,0).lineTo(5.50,.85).lineTo(5.65,.85)
        .lineTo(BACK,1.25).lineTo(BACK,H-ROOF).lineTo(T,H-ROOF)
        .close().extrude(35.90).val())
    # Fill the stepped spaces outside the first and last upper wire channel.
    # Clearances are cut through the completed spine, including these blocks.
    # Extend both end posts and the flat back above the opening.
    # All internal dividers still terminate at the original face.
    block=box(FILL_EDGE,18.10,8.5,REAR,0,U+G+.1)
    s=s.fuse(block,block.mirror('YZ')).clean()
    s=s.fuse(box(-20.1,20.1,T,BACK,H-ROOF,H)).clean()
    pts=[(x,y,z) for n,y,z in ROWS for x in xs(n) if not coupon or x>10]
    # All front entry perimeters are complete. The individual cup seats terminate
    # 0.40 beyond the measured metal, above the new lower return ramp.
    seats=[cyl((x,BACK-.1,z),CUP_CLEAR,WEB-BACK+.1,(0,1,0)) for x,y,z in pts]
    s=s.cut(*seats).clean()
    mouth=lead_in()
    s=s.cut(*[mouth.translate((x,BACK,z)) for x,y,z in pts]).clean()
    s=s.cut(*[wire_channel(x,y,z) for x,y,z in pts]).clean()
    # Protect all lower pads as before plus both outermost upper pads.
    s=s.cut(*[scallop(x,y,PAD_R,-.2,PAD_H) for x,y,z in pts if y==Y1 or abs(x)>=LAST-.001])
    return s.clean()

def make(insert=False,coupon=False):
    e=end(insert)
    s=core(coupon).fuse(e,e.mirror('YZ')).clean()
    if coupon:
        # An angled edge between the two rows retains four complete seats,
        # avoiding half a hole at the cut and clearing the adjacent cups.
        edges=[(3.5*P,-1),(29,-1),(29,16),(4*P,16),(4*P,6.9425),(3.5*P,5.5575)]
        s=s.intersect(prism('XZ',(0,16,0),edges,18))
        s=s.cut(box(-1,4*P,LOW_BACK,16,-1,16)).clean()
    return s

def fit_frame():
    # Removable thin template. Two notches on the narrow, board-facing side.
    # Print with counterbores up. Pass the bare socket through from that face.
    t=GAUGE_DEPTH
    outer=box(-WIDTH,WIDTH,T,T+t,-1.60,H)
    outer=outer.fillet(1.0,[q for q in outer.Edges() if q.BoundingBox().ylen>t-.01])
    pat=[(-limit_x(0),0),(limit_x(0),0),(SH,END_UP),(-SH,END_UP)]
    opening=prism('XZ',(0,T+t+.1,0),pat,t+.2)
    outer=outer.cut(opening)
    for x in (-A,A):
        outer=outer.cut(cyl((x,T-.10,Z),3.50,t+.20,(0,1,0)),
                        cyl((x,T-.10,Z),BURR_D,BURR_H+.10,(0,1,0)))
    for x in (-11,11):
        outer=outer.cut(prism('XZ',(x,T+t+.10,0),[(-.90,-1.70),(.90,-1.70),(0,-.96)],t+.2))
    return outer.clean()

def gauge():
    # Sacrificial 1.6 mm registration plate. V-notches on front edge only.
    g=box(-WIDTH,WIDTH,T,GUIDE_REAR,0,1.6)
    g=g.fillet(1.55,[e for e in g.Edges() if e.BoundingBox().zlen>1.5])
    tools=[cyl((x,y,-1),1.35,4) for n,y,z in ROWS for x in xs(n)]
    for x in (-A,A): tools.append(cyl((x,B,-1),3.60,4))
    for x in (-12,12):
        tools.append(prism('XY',(x,0,-1),[(-1.2,T-.1),(1.2,T-.1),(0,T+0.95)],4))
    # Long opening for visibility and material saving.
    slot=box(-17.5,17.5,2.25,5.70,-1,4)
    slot=slot.fillet(1.50,[e for e in slot.Edges() if e.BoundingBox().zlen>4])
    return g.cut(slot,*tools).clean()
def meshcheck(file):
    d=file.read_bytes(); n=struct.unpack_from('<I',d,80)[0]
    assert len(d)==84+50*n
    edges=Counter(); near=defaultdict(set); volume=0
    for i in range(n):
        f=struct.unpack_from('<12fH',d,84+50*i)
        a,b,c=f[3:6],f[6:9],f[9:12]
        assert len({a,b,c})==3
        volume+=V(*a).dot(V(*b).cross(V(*c)))/6
        for u,v in [(a,b),(b,c),(c,a)]:
            edges[u,v]+=1; near[u].add(v); near[v].add(u)
    assert all(v==1 and edges[b,a]==1 for (a,b),v in edges.items())
    stack=[a]; done=set()
    while stack:
        q=stack.pop()
        if q not in done: done.add(q); stack.extend(near[q]-done)
    assert len(done)==len(near) and volume>0
    return dict(triangles=n,closed_connected=True,mesh_mm3=round(volume,4))
def write(s,name,path,invert=True):
    print('Exporting',name,flush=True)
    assert len(s.Solids())==1 and s.isValid()
    stp=path/'CAD'/(name+'.step'); stl=path/'Print'/(name+'.stl')
    s.exportStep(str(stp))
    back=cq.importers.importStep(str(stp)).val()
    assert back.isValid() and len(back.Solids())==1 and abs(s.Volume()-back.Volume())<.005
    p=s.rotate((0,0,0),(1,0,0),180).translate((0,REAR,H)) if invert else s
    if name.startswith('04-'): p=s.rotate((0,0,0),(1,0,0),-90)
    b=p.BoundingBox()
    p=p.translate((-b.xmin,-b.ymin,-b.zmin))
    p.exportStl(str(stl),tolerance=.005,angularTolerance=.08,relative=False)
    m=meshcheck(stl)
    assert abs(m['mesh_mm3']-s.Volume())/s.Volume()<.001
    return dict(bounds_mm=[round(d,3) for d in [b.xlen,b.ylen,b.zlen]],step_valid=True,
                 solid_mm3=round(s.Volume(),4),**m)

if __name__=='__main__':
    path=Path(sys.argv[1] if len(sys.argv)>1 and not sys.argv[1].startswith('--') else OUT)
    for d in ['CAD','Print']: (path/d).mkdir(exist_ok=True,parents=True)
    data={}
    for name,shape,inv in [('00-Test-end',make(False,True),True),('01-One-piece-rear-nuts',make(),True),
                           ('02-One-piece-inserts',make(True),True),('03-Tail-gauge',gauge(),False),
                           ('04-Socket-fit-gauge',fit_frame(),False),('05-Insert-test',make(True,True),True)]:
        data[name]=write(shape,name,path,inv)
    (path/'Mesh-checks.json').write_text(json.dumps(data,indent=2))
    print(json.dumps(data,indent=2))
