# insere android:theme=@android:style/Theme.Black.NoTitleBar.Fullscreen em <application> e <activity>
import struct,sys
d=open(sys.argv[1],'rb').read(); THEME=0x0103000a
def pool(d):
    t,h,sz,n,ns,fl,so,sto=struct.unpack_from('<HHIIIIII',d,8); assert t==1 and ns==0; R=[]
    for i in range(n):
        p=8+so+struct.unpack_from('<I',d,8+h+4*i)[0]
        if fl&256:
            a=d[p]; assert a<128 and d[p+1]<128; R.append(d[p+2:p+2+d[p+1]].decode())
        else:
            c,=struct.unpack_from('<H',d,p); R.append(d[p+2:p+2+2*c].decode('utf-16le'))
    return R,sz
def parse(d):
    S,sz=pool(d); q=8+sz; ids=(); out=[]
    while q<len(d):
        t,h,z=struct.unpack_from('<HHI',d,q)
        if t==0x180: ids=struct.unpack_from('<%dI'%((z-8)//4),d,q+8)
        elif t==0x102:
            _,nm,st,ss,n=struct.unpack_from('<IIHHH',d,q+16)
            out.append((S[nm],[(S[a[1]],ids[a[1]] if a[1]<len(ids) else 0,S[a[2]] if a[2]!=0xffffffff else None,a[5],a[6] if a[5]!=3 else S[a[6]]) for a in (struct.unpack_from('<IIIHBBI',d,q+16+st+ss*i) for i in range(n))]))
        q+=z
    return out
def build(d):
    S,sz=pool(d); q=8+sz; t,h,z=struct.unpack_from('<HHI',d,q); assert t==0x180
    ids=list(struct.unpack_from('<%dI'%((z-8)//4),d,q+8)); K=len(ids); assert 0x01010000 not in ids
    m=lambda i: i if i==0xffffffff or i<K else i+1
    S.insert(K,'theme'); ids.append(0x01010000); data=b''; off=[]
    for s in S: off.append(len(data)); data+=struct.pack('<H',len(s))+s.encode('utf-16le')+b'\0\0'
    data+=b'\0'*(-len(data)%4); hd=28+4*len(S)
    out=struct.pack('<HHIIIIII',1,28,hd+len(data),len(S),0,0,hd,0)+struct.pack('<%dI'%len(S),*off)+data
    out+=struct.pack('<HHI',0x180,8,8+4*len(ids))+struct.pack('<%dI'%len(ids),*ids); q+=z; ns=None
    while q<len(d):
        t,h,z=struct.unpack_from('<HHI',d,q); b=bytearray(d[q:q+z])
        def fix(o): struct.pack_into('<I',b,o,m(struct.unpack_from('<I',b,o)[0]))
        fix(12)
        if t in(0x100,0x101):
            fix(16); fix(20)
            if t==0x100: ns=struct.unpack_from('<I',b,20)[0]
        elif t==0x103: fix(16); fix(20)
        elif t==0x104: fix(16); assert b[23]!=3
        elif t==0x102:
            fix(16); fix(20); st,ss,n,i1,i2,i3=struct.unpack_from('<6H',b,24); assert ss==20 and st==20 and z==36+20*n and i1==i2==i3==0
            nm=S[struct.unpack_from('<I',b,20)[0]]
            for i in range(n):
                a=36+20*i; fix(a); fix(a+4); fix(a+8)
                if b[a+15]==3: fix(a+16)
            if nm in('application','activity'):
                b[36:36]=struct.pack('<IIIHBBI',ns,K,0xffffffff,8,0,1,THEME); struct.pack_into('<H',b,28,n+1); struct.pack_into('<I',b,4,z+20)
        else: assert 0,hex(t)
        out+=b; q+=z
    return struct.pack('<HHI',3,8,8+len(out))+out
new=build(d); A,B=parse(d),parse(new)
strip=[(n,[a for a in x if a[1]!=0x01010000]) for n,x in B]; assert strip==A
print([(n,[a for a in x if a[1]==0x01010000]) for n,x in B if any(a[1]==0x01010000 for a in x)],len(d),len(new)); open(sys.argv[2],'wb').write(new)
