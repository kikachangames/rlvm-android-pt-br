import zipfile,sys,struct,glob
def pool(d,o):
    t,h,sz,n,ns,fl,so,_=struct.unpack_from('<HHIIIIII',d,o); R=[]
    for i in range(n):
        p=o+so+struct.unpack_from('<I',d,o+h+4*i)[0]
        if fl&256:
            p+=2 if d[p]&128 else 1; l=d[p]
            if l&128: l=(l&127)<<8|d[p+1]; p+=1
            R.append(d[p+1:p+1+l].decode('utf8','replace'))
        else:
            l,=struct.unpack_from('<H',d,p); R.append(d[p+2:p+2+2*l].decode('utf-16le','replace'))
    return R,sz
def label(d,rid=0x7f050011):
    S,sz=pool(d,12); p=12+sz; out=[]
    h,=struct.unpack_from('<H',d,p+2); size,=struct.unpack_from('<I',d,p+4); q=p+h
    while q<p+size:
        t,hh,z=struct.unpack_from('<HHI',d,q)
        if t==0x201 and d[q+8]==(rid>>16&255):
            n,es=struct.unpack_from('<II',d,q+12); e=rid&0xffff
            if e<n:
                o,=struct.unpack_from('<I',d,q+hh+4*e)
                if o!=0xffffffff: out.append((bytes(d[q+20+8:q+20+12]),S[struct.unpack_from('<I',d,q+es+o+12)[0]],q+es+o+12))
        q+=z
    return out
if __name__=='__main__':
    A={}
    for f in sorted(sys.argv[1:]):
        z=zipfile.ZipFile(f); A[f]={i.filename:i.CRC for i in z.infolist() if 'META-INF' not in i.filename}
        print(f,label(z.read('resources.arsc')))
    r=[f for f in A if f.endswith('rlvm_target_27_air.apk')][0]
    for f in A:
        k=set(A[f])|set(A[r]); print('\n',f,'vs AIR27:',sorted(x for x in k if A[f].get(x)!=A[r].get(x)))
