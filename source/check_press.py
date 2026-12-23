"""Off-board fit and ideal path checks. Pass the D1.8 directory as argument."""
from press import *
from motion import pose
from verify import wire,envelope,bnut
import numpy as np
br=Path(sys.argv[1])
def readone(d,f):
    return cq.importers.importStep(str(next((d/'CAD').glob(f+'-*.step')))).val()
def die(z):
    a=Z0+R0*sin(ang); b=Z1-R1*sin(ang)
    return np.select([z<Z0,z<a,z<b,z<Z1],
        [FLAT,FLAT+R0-np.sqrt(np.maximum(0,R0**2-(z-Z0)**2)),FLAT+R0*(1-cos(ang))+(z-a)*sin(ang)/cos(ang),WEB+np.sqrt(np.maximum(0,R1**2-(z-Z1)**2))],
        BULGE+.25*(z-Z1)/(4.32-Z1))
def path_check():
    # For a circular wire, minimum over oblique points of each cross-section.
    # Sample the actual outer profile relative to the advancing tail.
    ztest=np.arange(-4.60,4.32,.01)
    dz=np.linspace(-.30,.30,101)
    dy=np.sqrt(np.maximum(0,.09-dz**2))
    samples=[]
    for a in np.linspace(90,145,221):
        p=pose(a);y,z=p.T; move=y[-1]-Y1
        face=np.interp(ztest[:,None]-dz,z[::-1],y[::-1],right=-1)+dy
        gap=die(ztest)+move-face.max(axis=1)
        keeper_gap=np.min(np.interp(np.linspace(-4.6,-.4,80),z[::-1],y[::-1])-.3-(SHOULDER+move))
        samples.append((a,move,gap.min(),gap[ztest>=1.0].min(),keeper_gap))
    m=np.array(samples)
    assert np.all(np.diff(m[:,1])<0) and m[:,2].min()>-1e-5 and m[:,4].min()>.219
    return dict(lower_poses=len(samples),first_deg=[90,145],return_deg=[0,55],lower_travel=round(m[0,1],5),
        min_wire_face_gap=round(m[:,2].min(),5),min_gap_above_Z1=round(m[:,3].min(),5),
        keeper_space_above_wire_diameter=round(m[:,4].min(),5),notes='Flat intentionally touches. Sampled nominal constant-radius lead path and moving outside profile. No material deformation, load or springback simulation.')
def check():
    val={'motion':path_check(),'interference_mm3':{}}
    print(val,flush=True)
    def zero(a,b,desc):
        v=a.intersect(b).Volume()
        assert abs(v)<.000001,(desc,v)
        val['interference_mm3'][desc]=round(v,6)
    for group in ['A','B']:
        l,k,u=[readone(ROOT,group+str(n)) for n in (1,2,3)]
        zero(k,l,group+' keeper to lower')
        zero(k.translate((0,-1.35,0)),l,group+' keeper insertion')
        ax=lambda n:xs(n)[-2:] if group=='A' else xs(n)
        low=[wire(x,Y1,L) for x in ax(11)]
        up=[wire(x,Y2,U) for x in ax(12)]
        cups=[envelope(x,z) for n,y,z in ROWS for x in ax(n)]
        straight=[cyl((x,TIP,U),.30*2,40,(0,1,0)) for x in ax(12)]
        def group_(*bits):return cq.Compound.makeCompound([b for r in bits for b in r])
        for i,dd in enumerate((('00','05') if group=='A' else ('01','02'))):
            w=readone(br,dd)
            dx=w.BoundingBox().xmax-FENCE
            assert abs(abs(dx)-.0825)<.00001
            print(group,dd,dx,flush=True)
            offset=lambda s,t=0:s.translate((dx,t,0))
            die1=offset(l); die2=offset(u); hold=offset(k)
            for s,n in [(die1,'lower'),(die2,'upper'),(hold,'keeper')]:
                zero(s,w,dd+' '+n+' final')
                if n!='keeper':
                    assert s.distance(w)<1e-5
                    if i==0:zero(s,group_(bnut()),dd+' '+n+' rear M3 nuts')
                    for z in (2.2,11.10):
                        for x in ([PEG] if group=='A' else [PEG,-PEG]):
                            assert s.isInside((x,REAR+.1,z)) and w.isInside((x,REAR-.1,z))
                    zero(s.translate((0,1.16,0)),w,dd+' '+n+' part stroke')
                    zero(s.translate((0,2.47,0)),w,dd+' '+n+' entry')
            zero(hold,group_(low),dd+' keeper tails')
            zero(die1,group_(low,cups,straight),dd+' lower + full cups, lower bent, upper straight')
            zero(die2,group_(low,up,cups),dd+' upper + full cups, both formed')
            for tool,leads,yy in ((die1,ax(11),Y1),(die2,ax(12),Y2)):
                assert all(tool.isInside((x,yy+.31,-1.55)) and not tool.isInside((x,yy+.29,-1.55)) for x in leads)
            # Upper wire row clears the foot on both variants. Lower wires remain straight
            # below their return during the approach by the second die.
            zero(die2.translate((0,1,0)),group_(low,up),dd+' upper retraction')
            zero(die1.translate((0,1,0)),group_(low,straight),dd+' lower retraction')
    val['scope']='Nominal aligned STEP models. A on 00/05, B on 01/02. Fence registered to the right. Prototype only. Check printer accuracy, wire stiffness, joint condition and actual unloaded fit on test pieces.'
    print('Verified',len(val['interference_mm3']),'overlaps',flush=True)
    (ROOT/'Fit-checks.json').write_text(json.dumps(val,indent=2))
if __name__=='__main__':check()
