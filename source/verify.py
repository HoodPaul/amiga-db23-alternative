"""Recheck D1.8 geometry in the output folder. Requires direct.py and CadQuery."""
from direct import *
import math
from itertools import combinations
folder=Path(sys.argv[1] if len(sys.argv)>1 else 'DB23-D1.8')
def read(id): return cq.importers.importStep(str(next((folder/'CAD').glob(id+'-*.step')))).val()
START=T+BODY+.30
OPEN_LEN=2.10        # trial open half, from tip towards rear face of flange
RIM_H=.40            # provisional test lip height, recess depth is 0.50
def wire(x,y,z,h=STOCK/2,tip=-3.2,start=START):
    if y==Y1:
        phi=pi/2+ALPHA
        path=(cq.Workplane("YZ",origin=(x,0,0)).moveTo(start,z).lineTo(WEB,L)
            .threePointArc((WEB+R*sin(phi/2),L-R+R*cos(phi/2)),(WEB+R*CA,L-R-R*SA))
            .lineTo(Y1+R-R*CA,EXIT+R*SA)
            .threePointArc((Y1+R-R*cos(ALPHA/2),EXIT+R*sin(ALPHA/2)),(Y1,EXIT))
            .lineTo(Y1,tip))
        return cq.Workplane("XZ",origin=(x,start,z)).circle(h).sweep(path).val()
    path=(cq.Workplane("YZ",origin=(x,0,0)).moveTo(start,z).lineTo(y-R,z)
          .threePointArc((y-R+R/sqrt(2),z-R+R/sqrt(2)),(y,z-R)).lineTo(y,tip))
    return cq.Workplane("XZ",origin=(x,start,z)).circle(h).sweep(path).val()
def sweep_clearance(x,y,z,h=.32):
    # Superset of a constant-radius fold. Includes the full region behind
    # the inner arc, down to Z-20 and out to Y26. Tool access is separate.
    if y==Y1:
        return return_region(x,2*h,h,START,26,-20)
    a,b=y-R,z-R; ri=R-h
    return (cq.Workplane('YZ',origin=(x-h,0,0)).moveTo(START,z+h)
        .lineTo(26,z+h).lineTo(26,-20).lineTo(y-h,-20).lineTo(y-h,b)
        .threePointArc((a+ri/sqrt(2),b+ri/sqrt(2)),(a,z-h))
        .lineTo(START,z-h).close().extrude(2*h).val())
def parameters():
    return [(x,Y1,LOWER) for x in xs(11)]+[(x,Y2,U) for x in xs(12)]
def envelope(x,z):
    return cyl((x,T+BODY,z),OD,CUPS-BODY,(0,1,0))
def cup(x,z,opening=OPEN_LEN):
    # Trial hollow solder bucket, open on the outward side, intact at the root.
    c=envelope(x,z).cut(cyl((x,T+BODY+.12,z),BORE,CUPS-BODY,(0,1,0)))
    if opening:
        z0,z1=(z-2,z) if z==L else (z,z+2)
        c=c.cut(box(x-2,x+2,TIP-opening,TIP+1,z0,z1))
    return c
def rim(x,height=RIM_H):
    return cyl((x,T,Z),RIM_D,height,(0,1,0)).cut(cyl((x,T-.1,Z),3.50,height+.2,(0,1,0)))
def fnuts():
    return [prism('XZ',(x,FSTART+2.4,Z),hex2(5.5),2.4) for x in (-A,A)]
def bnut():
    return [nut(x,B,SEAT,5.5,2.4) for x in (-A,A)]
def check_entries(s,n):
    # Inspect the real face on re-imported STEP, including every closed loop.
    faces=[f for f in s.Faces() if f.geomType()=='PLANE' and abs(f.Center().y-BACK)<1e-6 and abs(f.normalAt().y)>.99]
    rings=[r for f in faces for r in f.innerWires() if abs(r.BoundingBox().xlen-MOUTH_W)<1e-5 and abs(r.BoundingBox().zlen-MOUTH_H)<1e-5]
    assert len(rings)==n, (n,len(rings))
    pts=[(x,z) for x,y,z in parameters() if n==23 or x>10]
    for x,z in pts:
        assert any(abs(w.BoundingBox().center.x-x)<1e-5 and abs(w.BoundingBox().center.z-z)<1e-5 for w in rings)
    # Confirm a coaxial conical entry for every seat on the imported STEP.
    # OCC may split each cone into two trimmed faces where it meets the flats.
    faces=[f for f in s.Faces() if f.geomType()=='CONE' and abs(f.BoundingBox().ymin-BACK)<1e-5 and abs(f.BoundingBox().ymax-BACK-TAPER_LEN)<1e-5]
    cuts=[f.BoundingBox() for f in faces]
    for x,z in pts:
        assert any(abs(q.center.x-x)<1e-5 and abs(q.zmax-z-MOUTH_H/2)<1e-5 for q in cuts)
        assert any(abs(q.center.x-x)<1e-5 and abs(q.zmin-z+MOUTH_H/2)<1e-5 for q in cuts)
    return len(rings)
# This is a fit example only. Only the body depth, cup length and rim OD
# were measured. Use gauge 04 on the real rear shell before printing 01/02.
ZLO,ZHI,WLO,WHI=1.25,11.25,35.40,38.80
def shell_trial(y0=T):
    return prism('XZ',(0,T+BODY,0),[(-WLO/2,ZLO),(WLO/2,ZLO),(WHI/2,ZHI),(-WHI/2,ZHI)],T+BODY-y0)
def test():
    log={}; records={}
    def free(obj,items,label):
        v=obj.intersect(cq.Compound.makeCompound(items)).Volume()
        if abs(v)>1e-5: raise ValueError((label,v))
        log[label]=0
        print(label,flush=True)
    ax=parameters()
    assert len(ax)==23
    bent=[wire(*xyz) for xyz in ax]
    straight=[box(x-.32,x+.32,START,26,z-.32,z+.32) for x,y,z in ax]
    sweep=[sweep_clearance(*xyz) for xyz in ax]
    assert all(s.isValid() for s in bent+sweep)
    assert min(abs(x-xx) for (x,y,z),(xx,yy,zz) in combinations(ax,2))>.64
    cups=[envelope(x,z) for n,y,z in ROWS for x in xs(n)]
    body=shell_trial()
    # Retain a square-shoulder counterexample so the new design never
    # claims to fit a rectangular 39 mm donor at the base.
    square=box(-19.5,19.5,T,T+BODY,ZLO,ZHI)
    negative={}
    free(shell_trial(-25),fnuts(),'tapered trial shell clears front nuts during insertion')
    frame=read('04')
    assert len(frame.Solids())==1 and frame.isValid()
    free(frame,[shell_trial(-25)]+cups,'04 tapered trial shell through fit frame')
    free(frame,[rim(x,.499) for x in (-A,A)],'04 raised flange rims')
    free(frame,[cyl((x,0,Z),3,5.35,(0,1,0)) for x in (-A,A)],'04 jackpost centres')
    for hh in (.10,1.25,6.25,11.25,11.40):
        for sign in (-1,1):
            assert frame.isInside((sign*(limit_x(hh)+.03),T+.8,hh))
            assert not frame.isInside((sign*(limit_x(hh)-.03),T+.8,hh))
    for k in ('04','01','02','00','05'):
        intrusion=read(k).intersect(square).Volume()
        assert intrusion>1.0
        negative[k]=round(intrusion,5)
    records['deliberate_clash_rectangular_39_mm_shell_mm3']=negative
    shells=[cup(x,z) for x,y,z in ax]
    assert all(q.isValid() for q in shells)
    # The wire inside the solder is intentionally embedded. Test the swept
    # wire beyond the end plane against solid, filled cups, even with no opening.
    full=cq.Compound.makeCompound(cups)
    free(full,[wire(x,y,z,start=TIP) for x,y,z in ax],'exposed wires clear all 23 closed, filled cups')
    free(full,[q.intersect(box(-19,19,TIP,27,-21,12)) for q in [sweep_clearance(*xyz,h=.42) for xyz in ax]],
        'post-tip motion clears solid filled envelopes')
    free(cq.Compound.makeCompound([cup(x,z,0) for x,y,z in ax]),bent,'no reliance on cup opening')
    free(cq.Compound.makeCompound(shells),bent,'wires inside 23 hollow cups, including lower exit')
    free(cq.Compound.makeCompound(shells),[sweep_clearance(x,y,z,.40) for x,y,z in ax],
         'wire folding in cups with 0.40 half-width swept box')
    a=read('01')
    for k in ['01','02']:
        s=read(k)
        assert len(s.Solids())==1 and s.isValid()
        free(s,[body],k+' provisional tapered housing 35.40 to 38.80, height 10, depth 5')
        free(s,cups,k+' cup envelopes diameter 1.80 to 8.50 behind flange')
        free(s,straight,k+' straight pins')
        free(s,bent,k+' formed leads')
        free(s,sweep,k+' movement space for 11 returns plus 12 single right angles')
        # Sweeping the straight assembly from the front along +Y gives the
        # following extruded volumes. These are continuous, not sampled poses.
        free(s,[shell_trial(-25)],k+' body passage excluding front nuts')
        free(s,[cyl((x,-25,z),OD,TIP+25,(0,1,0)) for n,y,z in ROWS for x in xs(n)],k+' cup passage during slide')
        free(s,[box(x-.32,x+.32,-25,26,z-.32,z+.32) for x,y,z in ax],k+' full horizontal insertion of both straight rows')
        free(s,[box(x-.42,x+.42,-25,26,z-.42,z+.42) for x,y,z in ax],k+' straight insertion with extra 0.12 per side')
        free(s,[sweep_clearance(*xyz,h=.42) for xyz in ax],k+' bend spaces with extra 0.12 per side')
        free(s,[cyl((x,y,-.1),2.18,.57) for x,y,z in ax],k+' 23 pad keepouts')
        free(s,[rim(x) for x in (-A,A)],k+' measured OD 4.725 rim assuming 0.40 height')
        free(s,[rim(x,.499) for x in (-A,A)],k+' maximum rim depth check at 0.499')
        for sign in [-1,1]:
            assert s.isInside((sign*(A+BURR_D/2+.03),T+.2,Z))
            assert not s.isInside((sign*(A+BURR_D/2-.03),T+.2,Z))
            assert s.isInside((sign*(A+2),T+.52,Z))
            assert not s.isInside((sign*(A+2),T+.49,Z))
            # Mirrored tapers at the front, right across the donor depth.
            for yy in (T+.08, T+1.50, T+BODY-.08):
                for hh in (.15,.60,1.25,3.5,6.25,9.5,11.25,11.45):
                    xx=SH-END_IN+hh*END_IN/END_UP
                    assert s.isInside((sign*(xx+.03),yy,hh))
                    # The continuous board toe crosses under the shell at
                    # Y5.57. It must remain solid below Z0.85 at this section.
                    if yy>5.5 and hh<.85:
                        assert s.isInside((sign*(xx-.03),yy,hh))
                        assert not s.isInside((sign*(xx-.03),yy,.88))
                    else:
                        assert not s.isInside((sign*(xx-.03),yy,hh)),(sign,yy,hh,xx)
            # Reinforcements run right up to the outer pair of slots.
            for hh in (.68,1.20,3.40,5.36):
                assert s.isInside((sign*(FILL_EDGE+.03),REAR-.10,hh))
                assert not s.isInside((sign*(FILL_EDGE-.03),REAR-.10,hh))
            assert not s.isInside((sign*(LAST+.85),Y2,.40))
            assert s.isInside((sign*(LAST+.85),Y2,.53))
            # Recess edge towards the socket is now fully supported.
            for i in range(24):
                a0=i*math.pi/12
                assert s.isInside((sign*(A+(BURR_D/2+.04)*cos(a0)),T+.2,Z+(BURR_D/2+.04)*sin(a0)))
        # Test the round at every internal partition and the two end webs.
        for x in xs(12):
            for hh in (.82,1.60,2.45):
                assert s.isInside((x,curve_y(hh)-.025,hh))
                assert not s.isInside((x,curve_y(hh)+.025,hh))
        for x in xs(11):
            assert s.isInside((x,TOE+.20,.10))
            ramp_z=EXIT+(R+G)*SA+(8.66-Y1-R+(R+G)*CA)*CA/SA
            assert s.isInside((x,8.66,ramp_z+.05)) and not s.isInside((x,8.66,ramp_z-.05))
        for x in xs(10):assert s.isInside((x,9.30,1.87))
        for x in xs(11):assert s.isInside((x,HIGH_BACK-.06,U-.75))
        # Central strip is continuous across the full width between the posts.
        base=box(-17.32,17.32,6.07,6.95,.001,.65)
        assert base.cut(s).Volume()<.000001
        assert abs(s.BoundingBox().zmin)<1e-5
        records[k+'_enclosed_entries']=check_entries(s,23)
        # Diameter 2.00 flat-ended hand tool, limited to 3.00 from recess face.
        # This envelope includes the point of a 2.00 twist drill used by hand.
        free(s,[cyl((x,-2,z),2.00,BACK+3.00+2,(0,1,0)) for x,y,z in ax],k+' hand tool 2.00 through 3.00 including tip')
        for x,y,z in ax:
            assert not s.isInside((x,BACK+.18,z+1.18))
            assert s.isInside((x,BACK+.18,z+1.24))
            assert not s.isInside((x,BACK+.48,z+1.08))
            assert s.isInside((x,BACK+.48,z+1.12))
            assert s.isInside((x+1.19,BACK+.08,z))
            assert not s.isInside((x+1.15,BACK+.08,z))

        for i,(x,y,z) in enumerate(ax):
            h=.86 if i<11 else 6.04
            assert s.isInside((x,y-G-.04,h))
            assert not s.isInside((x,y-G+.04,h))
            assert s.isInside((x-.94,y,h)) and s.isInside((x+.94,y,h))
            assert not s.isInside((x,9.80,z))
            for sign in (-1,1):
                # The copper end is surrounded in both axes at the front.
                assert s.isInside((x+sign*P/2,6.44,z))
                assert s.isInside((x,6.44,z+sign*1.30))
                assert s.isInside((x+sign*(GUIDE/2+.02),9.80,z))
                assert not s.isInside((x+sign*(GUIDE/2-.02),9.80,z))
            if i<11:
                assert s.isInside((x,6.56,.01))
                assert not s.isInside((x,7.20,.30))
                assert s.isInside((x,7.20,.51))
        # Continuous horizontal material between staggered rows behind cups.
        web=box(-16.8,16.8,9.57,10.19,L+G+.02,6.64)
        assert web.cut(s).Volume()<1e-6
        # Check all ten lower partitions and eleven upper partitions independently.
        for n,yy,zz in ROWS:
            for x in xs(n-1):
                assert s.isInside((x,9.87,zz))
                assert s.isInside((x,yy,zz-1.45))
        assert abs(s.BoundingBox().zmax-H)<1e-5

        free(s,[cyl((x,0,Z),3,5.35,(0,1,0)) for x in [-A,A]],k+' 5.35 mm jackpost studs')
        for d in [0,1.4,3.5,6]:
            free(s,[e.translate((sign*d,0,0)) for sign,e in zip((1,-1),fnuts())],k+f' front nuts from centre offset {d}')
        free(s,[cyl((sg*26.162,18.3392,0),4,5.5) for sg in [-1,1]],k+' C198 model')
        # Preserve the D1.7 assumed filter zone as a flagged compatibility check.
        # The full-depth rear posts use 0.99 mm inside that conservative zone.
        band=box(-26,26,12.61,17,0,.8)
        hit=s.intersect(band)
        assert hit.Volume()>0 and all(abs(v.Center().x)>FILL_EDGE for v in hit.Solids())
        records[k+'_legacy_filter_zone']={'overlap_mm3':round(hit.Volume(),5),
            'overlap_depth_mm':round(hit.BoundingBox().ylen,5),
            'action':'Verify 1 mm of free board behind BOTH mounting feet. Legacy band is an assumed keep-out, not a measured component.'}
        free(s,[box(-FILL_EDGE,FILL_EDGE,12.61,17,0,.8)],k+' reference filters between mounting feet')
        if k=='01':
            for d in [0,1.4,3.5,5.0,6.5]:
                free(s,[e.translate((0,d,0)) for e in bnut()],k+f' rear nuts entering with offset {d}')
            free(s,[cyl((x,B,-2.1),3,12) for x in (-A,A)],k+' M3 x 12 board screw')
        else:
            free(s,[cyl((x,B,-.1),3.99,DEPTH+.099) for x in (-A,A)],k+' 4 mm insertion hole to full pilot depth')
            for x in (-A,A):
                assert s.isInside((x,B,DEPTH+.001)) and not s.isInside((x,B,DEPTH-.001))
                assert s.isInside((x,B+2.01,DEPTH-.10))
                assert s.isInside((x,REAR-.01,1.0))
                assert not s.isInside((x,REAR+.01,1.0))
            records['insert_mm']=dict(pilot=PILOT,depth=DEPTH,closed_top=round(H-DEPTH,3),
                back_wall_to_4_6_knurl=round(REAR-B-2.3,3),pocket_beyond_5_7_insert=round(DEPTH-5.7,3),
                m3x8_empty_pilot_margin=round(DEPTH-(8-1.6-.5),3))
            free(s,[cyl((x,B,-2.1),3,8) for x in (-A,A)],k+' M3 x 8 board screw')
        assert abs(s.BoundingBox().ymax-REAR)<.001
        cap=box(-25.0,25.0,T+.01,REAR-.01,H-.95,H-.01)
        assert abs(cap.cut(s).Volume())<1e-6, 'roof is interrupted'
    free(read('03'),bent,'tail gauge vs tails')
    for k in ['00','05']:
        records[k+'_enclosed_entries']=check_entries(read(k),4)
        free(read(k),cups+[body],k+' test end vs tapered trial shell and cups')
        free(read(k),sweep,k+' sample bend space')
    assert abs(make().Volume()-a.Volume())<.01
    assert abs(make(True).Volume()-read('02').Volume())<.01
    print('Exporting assembly',flush=True)
    records['individual_guides_mm']={'cup_entry_diameter':CUP_CLEAR,'assumed_unsoldered_radial_clearance':round((CUP_CLEAR-OD)/2,3),
             'straight_bore_web_min':round(P-CUP_CLEAR,3),'entrance_web_min':round(P-MOUTH_W,3),
             'lead_in_width_height_depth':[MOUTH_W,MOUTH_H,TAPER_LEN],'seat_depth':round(WEB-BACK,3),
             'cleanup_tip_limit_from_hole_face':3.0,'cleanup_hand_tool_diam':2.0,'bend_slot_width':GUIDE,'slot_separator_width':round(P-GUIDE,3),
             'lower_ramp_vertical_tangent_z':round(EXIT,4),'seat_end_from_flange_back':round(WEB-T,3),
             'groove_inside_radius':R-G,'rail_to_board':RAIL_Z}
    records['insertion']='Separate translational volumes for the body, cups and all straight leads. Each bracket checked against the fold envelopes (half width 0.42, nominal round wire radius 0.30). Filled solder limited to nominal cup diameter and length. Tool access, excess solder and springback require physical checks.'
    records['bottom_tapers_mm']={'inward_per_side':END_IN,'rise_at_wall':END_UP,
        'inside_at_board':round(2*limit_x(0),3),'inside_at_roof':2*SH,
        'opening_by_height':{str(hh):round(2*limit_x(hh),4) for hh in (0,ZLO,Z,ZHI,END_UP)},
        'illustrative_housing_widths':[WLO,WHI],'trial_Z':[ZLO,ZHI],
        'minimum_trial_side_clearance_normal':round(min(limit_x(ZLO)-WLO/2,limit_x(ZHI)-WHI/2)/sqrt(1+SLOPE**2),4),
        'rectangular_39_interference_per_side_at_Z1.25':round(19.5-limit_x(ZLO),4),
        'rim_ligament_min':round((A-limit_x(Z))/sqrt(1+SLOPE**2)-BURR_D/2,4)}
    records['rear_reinforcement_mm']={'infill_inside_X':FILL_EDGE,'nominal_added_width_per_end':round(17.3-FILL_EDGE,4),
        'lower_divider_radius':round(ARC_R,5),'round_starts_Z':ROOT_Z,'round_ends_Z':PAD_H,
        'added_depth_at_Z1.60':round(curve_y(1.6)-(HEEL+(1.6-PAD_H)*(LOW_BACK-HEEL)/(3.51-PAD_H)),4),
        'outer_upper_pad_reliefs':2,'unchanged_lower_pad_reliefs':11}
    records['lower_return']={'first_deg':90+round(ALPHA*180/pi,5),'reverse_deg':round(ALPHA*180/pi,5),
        'diagonal_mm':round(DIAG,5),'vertical_tangent_z':round(EXIT,5),'free_lead_before_turn':round(WEB-TIP,3),
        'reverse_starts_mm_along_wire_from_cup_tip':round(WEB-TIP+R*(pi/2+ALPHA)+DIAG,5),
        'length_beyond_cup_to_3.20_below_board_top_mm':round(WEB-TIP+R*(pi/2+2*ALPHA)+DIAG+EXIT+3.2,5),
        'groove_gap_nominal_mm':round(G-STOCK/2,4),'slot_lateral_gap_nominal_mm':round((GUIDE-STOCK)/2,4)}

    assembly=cq.Assembly(name='D17_reference')
    assembly.add(a,name='Bracket',color=cq.Color(.15,.26,.38))
    for i,pin in enumerate(bent):
        assembly.add(pin,name=f'Lead_{i+1:02d}_geometry_order',color=cq.Color(.09,.62,.63) if i<11 else cq.Color(.96,.6,.14))
    for i,metal in enumerate(shells):
        assembly.add(metal,name=f'Cup_{i+1:02d}_geometry_order',color=cq.Color(.72,.77,.80))
    for i,x in enumerate((-A,A)):
        assembly.add(rim(x),name=f'Raised_rim_{i+1}',color=cq.Color(.80,.82,.88))
    step=folder/'CAD'/'Reference-01-cups-and-wires.step'
    assembly.export(str(step))
    saved=cq.importers.importStep(str(step)).val()
    assert len(saved.Solids())==49 and saved.isValid()
    records['zero_overlap_volumes_mm3']=log
    records['nominal_dimensions_mm']={'A':BODY,'B':CUPS,'cup_diameter_assumed':OD,'flange_assumed':T,
         'lower_pin_axis_z':LOWER,'lower_bend_starts_from_back_of_flange':round(WEB-T,3),
         'roof_clearance_from_board':H-ROOF,'front_wall':round(FSTART-T,2),'step_assembly_solids':49,
         'front_rim_diameter':RIM_D,'front_rim_trial_height':RIM_H,'counterbore':[BURR_D,BURR_H],
         'floor_to_nut_pocket':round(FSTART-T-BURR_H,3),'open_half_length_assumed':OPEN_LEN,'wire_diameter':STOCK,
         'trial_cup_bore':BORE,'pad_diameter_depth':[2*PAD_R,PAD_H],'bend_R':R}
    records['qualification']=['Use 04 first. Actual rear housing taper unknown. A 39 mm wide rectangular body from Z1.25 to 11.25 clashes with this taper. Only a trial tapered section (35.40 to 38.80) was tested as a positive case.',
        'Both wire rows start inside the cup bores. Both bends start outside the nominal full cups. Verify the bare free length, actual solder volume and relief for the forming tool on a trial piece.',
        'Screw and insert pilots checked. No simulation of melting, torsion, tool access, solder fillets, connector clamping, printer error or springback. No test on live hardware.']
    (folder/'Fit-checks.json').write_text(json.dumps(records,indent=2))
    print('Checked',len(log),'intersections and 49 assembly solids')
if __name__=='__main__':test()
