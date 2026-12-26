import zipfile,struct,hashlib,base64,subprocess,sys,os
S=os.path.dirname(os.path.abspath(__file__))+'/'; SRC=sys.argv[2]; OUT=sys.argv[1]
LIB='lib/armeabi-v7a/libapplication.so'
subprocess.run(['openssl','pkcs8','-inform','DER','-nocrypt','-in',S+'chave/testkey.pk8','-out','k.pem'],check=True); os.chmod('k.pem',0o600)
der=subprocess.run(['openssl','x509','-in',S+'chave/testkey.x509.pem','-outform','DER'],capture_output=True,check=True).stdout
pub=subprocess.run(['openssl','x509','-in',S+'chave/testkey.x509.pem','-pubkey','-noout'],capture_output=True,check=True).stdout
pubder=subprocess.run(['openssl','pkey','-pubin','-outform','DER'],input=pub,capture_output=True,check=True).stdout
def eocd(d): return d.rindex(b'PK\5\6')
def digest(d,cdend_blk=None):
    e=eocd(d); cd,=struct.unpack_from('<I',d,e+16); start=cd
    if d[cd-16:cd]==b'APK Sig Block 42': start=cd-8-struct.unpack_from('<Q',d,cd-24)[0]
    eo=bytearray(d[e:]); struct.pack_into('<I',eo,16,start)
    ch=[]
    for sec in (d[:start],d[cd:e],bytes(eo)):
        for i in range(0,len(sec),1<<20):
            c=sec[i:i+(1<<20)]; ch.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(c))+c).digest())
    return hashlib.sha256(b'\x5a'+struct.pack('<I',len(ch))+b''.join(ch)).digest(),start,cd
lp=lambda x: struct.pack('<I',len(x))+x
def block(d):
    _,s,cd=digest(d)
    if s==cd: return None
    p=s+8
    while p<cd-24:
        n,i=struct.unpack_from('<QI',d,p)
        if i==0x7109871a: return d[p+12:p+8+n]
        p+=8+n
def verify(d,tag):
    v=block(d)
    if v is None: print(tag,'sem v2'); return
    def r(x,o=0): n,=struct.unpack_from('<I',x,o); return x[o+4:o+4+n],o+4+n
    signer,_=r(r(v)[0]); sd,o=r(signer); sigs,o=r(signer,o); pk,_=r(signer,o)
    dg=r(r(sd)[0])[0]; alg,=struct.unpack_from('<I',dg); val=r(dg,4)[0]
    ok=val==digest(d)[0] if alg in(0x103,) else 'alg %x'%alg
    sg=r(sigs)[0]; open('s.bin','wb').write(r(sg,4)[0]); open('sd.bin','wb').write(sd); open('p.pem','wb').write(subprocess.run(['openssl','pkey','-pubin','-inform','DER'],input=pk,capture_output=True).stdout)
    x=subprocess.run(['openssl','dgst','-sha256','-verify','p.pem','-signature','s.bin','sd.bin'],capture_output=True,text=True).stdout.strip()
    print(tag,'v2: digest confere =',ok,'| assinatura:',x,'| mesma chave =',pk==pubder)

zi=zipfile.ZipFile(SRC); new={}; order=[]
for i in zi.infolist():
    if i.filename.startswith('META-INF/'): continue
    order.append(i); new[i.filename]=open('libapplication.so','rb').read() if i.filename==LIB else zi.read(i)
h=lambda x: base64.b64encode(hashlib.sha1(x).digest()).decode()
def line(k,v):
    s=(k+': '+v).encode(); o=s[:70]; s=s[70:]
    while s: o+=b'\r\n '+s[:69]; s=s[69:]
    return o+b'\r\n'
head=b'Manifest-Version: 1.0\r\nCreated-By: 1.0 (Android)\r\n\r\n'; ents={n:line('Name',n)+line('SHA1-Digest',h(c))+b'\r\n' for n,c in new.items()}
mf=head+b''.join(ents.values())
sf=b'Signature-Version: 1.0\r\nCreated-By: 1.0 (Android)\r\nSHA1-Digest-Manifest: '+h(mf).encode()+b'\r\nX-Android-APK-Signed: 2\r\n\r\n'+b''.join(line('Name',n)+line('SHA1-Digest',h(e))+b'\r\n' for n,e in ents.items())
open('sf','wb').write(sf)
rsa=subprocess.run(['openssl','smime','-sign','-binary','-noattr','-md','sha1','-signer',S+'chave/testkey.x509.pem','-inkey','k.pem','-in','sf','-outform','DER'],capture_output=True,check=True).stdout
with zipfile.ZipFile('u.apk','w') as z:
    def w(n,c,ct,dt):
        zi_=zipfile.ZipInfo(n,dt); zi_.compress_type=ct; zi_.external_attr=0
        if ct==0:
            off=z.fp.tell()+30+len(n.encode()); zi_.extra=b'\0'*((-off)%4)
        z.writestr(zi_,c,compresslevel=9 if ct else None)
    dt=(2009,1,1,0,0,0)
    for n,c in (('META-INF/MANIFEST.MF',mf),('META-INF/CERT.SF',sf),('META-INF/CERT.RSA',rsa)): w(n,c,8,dt)
    for i in order: w(i.filename,new[i.filename],i.compress_type,i.date_time)
d=open('u.apk','rb').read(); dg,s,cd=digest(d)
sd=lp(lp(struct.pack('<I',0x103)+lp(dg)))+lp(lp(der))+lp(b''); open('sd.bin','wb').write(sd)
sig=subprocess.run(['openssl','dgst','-sha256','-sign','k.pem','sd.bin'],capture_output=True,check=True).stdout
val=lp(lp(lp(sd)+lp(lp(struct.pack('<I',0x103)+lp(sig)))+lp(pubder)))
pair=struct.pack('<QI',len(val)+4,0x7109871a)+val; n=len(pair)+24
blk=struct.pack('<Q',n)+pair+struct.pack('<Q',n)+b'APK Sig Block 42'
e=bytearray(d[cd:]); struct.pack_into('<I',e,eocd(d)-cd+16,cd+len(blk))
f=d[:cd]+blk+bytes(e); assert not os.path.exists(OUT); open(OUT,'wb').write(f); verify(f,'novo')
a,b=zipfile.ZipFile(SRC),zipfile.ZipFile(OUT); assert b.testzip() is None
A={i.filename:i.CRC for i in a.infolist()};B={i.filename:i.CRC for i in b.infolist()}
print('arquivos iguais em lista:',set(A)==set(B),'| diferentes:',[k for k in A if A[k]!=B.get(k)])
