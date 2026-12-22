from pathlib import Path
import struct
root=Path('DB23-D1.7-Jig-J0.1')
d=root/'Trial-plate'
d.mkdir(exist_ok=True)
out=bytearray(b'DB23 J0.1 A1 + A2. Two independent parts. Flat as supplied.'.ljust(80,b' ')+b'\0'*4)
for n,x,y in [('A1',0,0),('A2',2.30,23.10)]:
    inp=next((root/'Print').glob(n+'-*.stl')).read_bytes()
    for row in struct.iter_unpack('<12fH',inp[84:]):
        t=list(row)
        for i in (3,6,9):
            t[i]+=x;t[i+1]+=y
        out.extend(struct.pack('<12fH',*t))
out[80:84]=struct.pack('<I',(len(out)-84)//50)
file='DB23-J0.1-Lower-Trial.stl'
(d/file).write_bytes(out)
Path(file).write_bytes(out)
print(len(out))
