"""Generate the optional D1.8 drill trial from a section of the actual 01 STEP."""
from verify import *
def trial():
    # Three complete lower mouths and four upper. Keep installed orientation
    # in CAD. Export print face down just like the full bracket.
    angle=[(-2*P,9.70),(2*P,9.70),(2*P,6.9425),(1.5*P,5.5575),
           (1.5*P,3.0),(-1.5*P,3.0),(-1.5*P,5.5575),(-2*P,6.9425)]
    section=prism('XZ',(0,LOW_BACK,0),angle,LOW_BACK-BACK+.3)
    s=read('01').intersect(section).clean()
    name='06-Drill-sample'
    data=write(s,name,folder,True)
    sample=read('06')
    faces=[f for f in sample.Faces() if f.geomType()=='PLANE' and abs(f.Center().y-BACK)<1e-6 and abs(f.normalAt().y)>.99]
    rings=[w for f in faces for w in f.innerWires() if abs(w.BoundingBox().xlen-MOUTH_W)<1e-5 and abs(w.BoundingBox().zlen-MOUTH_H)<1e-5]
    assert len(rings)==7
    assert abs(sample.BoundingBox().ymin-BACK)<1e-5
    centres=[(x,z) for x,y,z in parameters() if abs(x)<4.16]
    assert len(centres)==7
    for x,z in centres:
        assert any(abs(w.BoundingBox().center.x-x)<1e-5 and abs(w.BoundingBox().center.z-z)<1e-5 for w in rings)
        assert sample.intersect(cyl((x,BACK-.5,z),2.0,3.5,(0,1,0))).Volume()<1e-6
    data['enclosed_entries']=len(rings)
    mesh=folder/'Mesh-checks.json'
    results=json.loads(mesh.read_text())
    results[name]=data
    mesh.write_text(json.dumps(results,indent=2))
    print(data)
if __name__=='__main__':trial()
