"""DB23 D1.8. Forming check for one common profile at every X on each row.
Run after direct.py, verify.py and trial.py. All distances in mm.
The STEP checks include the full rearward clearance volumes. This calculation
independently samples constant-length bending into those clearance volumes.
It does not model forming forces, pliers, solder outside the cup or springback.
"""
from direct import *
import numpy as np
from math import ceil, radians, degrees, hypot
STEP=.02
TIP_Z=-3.20
def length(lower):
    if lower:return WEB-TIP+R*(pi/2+2*ALPHA)+DIAG+EXIT-TIP_Z
    return Y2-R-TIP+R*pi/2+U-R-TIP_Z
def along(end):return np.linspace(0,end,1+max(1,ceil(abs(end)/STEP)))
def pose(primary,lower=True,paired=True):
    # Track the same material at the start of the reverse bend. In stage 2
    # the main turn grows into the diagonal while the return grows into the tail.
    a=radians(primary); b=max(0.,a-pi/2) if paired else 0.
    s,z=(WEB,L) if lower else (Y2-R,U)
    t=along(a); y0=s+R*np.sin(t); z0=z-R+R*np.cos(t)
    remaining=length(lower)-(s-TIP)-R*a
    ls=DIAG+R*(ALPHA-b) if b>0 else remaining
    d=along(ls)
    y1=y0[-1]+cos(a)*d; z1=z0[-1]-sin(a)*d
    if b>0:
        u=along(b)
        y2=y1[-1]+R*(cos(b)-np.cos(b-u))
        z2=z1[-1]+R*(np.sin(b-u)-sin(b))
        dz=remaining-ls-b*R
        assert dz>0
        z3=z2[-1]-along(dz)
        y3=np.full_like(z3,y2[-1])
        return np.column_stack([np.r_[y0,y1,y2,y3],np.r_[z0,z1,z2,z3]])
    return np.column_stack([np.r_[y0,y1],np.r_[z0,z1]])
def closest(p,lower=True,h=G):
    # Euclidean distance to each section of the inner wall. The actual
    # intersecting seat, lead-in and pad cutouts can open this space further.
    y,z=p.T; s,w=(WEB,L) if lower else (Y2-R,U)
    def d(a,b):return np.hypot(y-a,z-b)
    a=np.clip(np.arctan2(y-s,z-w+R),0,pi/2+(ALPHA if lower else 0))
    ds=[d(np.minimum(y,s),w-h),d(s+(R-h)*np.sin(a),w-R+(R-h)*np.cos(a)),w+h-z]
    if lower:
        # First turn has y>=WEB. Include both endpoints on the rear half
        # since atan2 wraps at the negative Z axis.
        u=s+(R-h)*CA; v=w-R-(R-h)*SA
        l=np.clip((u-y)*SA+(v-z)*CA,0,DIAG)
        b=np.clip(np.arctan2(z-EXIT,Y1+R-y),0,ALPHA)
        ds+=[d(u-l*SA,v-l*CA),d(Y1+R-(R+h)*np.cos(b),EXIT+(R+h)*np.sin(b)),
             d(Y1-h,np.minimum(z,EXIT))]
    else:
        ds+=[d(Y2-h,np.minimum(z,U-R))]
    return np.min(ds)
def run(root):
    report={}
    for lo,n,stop,yy in [(True,11,145,Y1),(False,12,90,Y2)]:
        widths=[]; inner=[]; count=0; cup=[]; lowest=[]
        for primary in np.linspace(0,stop,1+stop*4):
            p=pose(primary,lo)
            count+=len(p)
            # Modelled constant material length computed from sampled arcs.
            assert abs((WEB if lo else Y2-R)-TIP+np.linalg.norm(np.diff(p,axis=0),axis=1).sum()-length(lo))<.0002
            widths.append(closest(p,lo))
            inner.append(closest(p,lo,.42))
            # Filled cup has a closed rectangular section in this plane.
            # Test the curved and returning lead. The short straight stub
            # running directly from the solder surface is intentionally joined.
            cup.append(np.min(np.hypot(np.maximum(p[:,0]-TIP,0),np.maximum(np.abs(p[:,1]-(L if lo else U))-OD/2,0))))
            if primary>90:
                b=radians(primary-90)
                lowest.append(L-R-2*R*sin(b)-(DIAG+R*(ALPHA-b))*cos(b))
        assert np.allclose(p[-1],(yy,TIP_Z))
        assert min(widths)>=G-1e-6 and min(inner)>=.42-1e-6
        assert min(cup)>=.4-1e-6
        assert all(abs(s)<17.3 for s in xs(n))
        report['lower' if lo else 'upper']=dict(axes_X=xs(n),step_deg=.25,poses=1+4*stop,
              sampled_points_per_profile=count,arc_step_rad_max=STEP,straight_step_mm_max=STEP,
              nominal_wire_diameter=STOCK,trial_length_from_cup_tip_mm=round(length(lo),5),
              min_nominal_profile_gap=round(min(widths)-STOCK/2,5),min_side_gap=(GUIDE-STOCK)/2,
              min_centreline_distance_to_verified_inner_sweep=round(min(inner),5),
              min_turn_centreline_to_closed_cup=round(min(cup),5),
              tail_target_from_back_of_flange=round(yy-T,3),tail_tip_z=TIP_Z)
        if lo:
            report['lower']['min_exit_tangent_height_in_motion']=round(min(lowest),5)
    # Negative control. A 145 degree hook with a straight remaining tail
    # passes through the solid ahead of the slot. Check both imported bodies.
    report['negative_control']={}
    bad=pose(145,True,False)
    for f in ('01','02'):
        model=cq.importers.importStep(str(next((root/'CAD').glob(f+'-*.step')))).val()
        q=bad[np.argmin(np.abs(bad[:,1]-.76))]
        hits=[x for x in xs(11) if model.isInside((x,float(q[0]),float(q[1])))]
        assert len(hits)==11
        report['negative_control'][f]={'primary_only_deg':145,'blocked_positions':len(hits),'example_YZ':list(q)}
    report['scope']='Common 2D profile, applied at each X via the enclosing CAD motion spaces in Fit-checks.json. Off board. Nominal bare lead and solder confined inside the cup. Does not simulate tooling, bend stiffness, forming load or springback.'
    (root/'Motion-checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(OUT))
