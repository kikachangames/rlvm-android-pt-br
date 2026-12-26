import zipfile,struct,hashlib,zlib,sys,subprocess,os,io
S=os.path.dirname(os.path.abspath(__file__))+'/'; sys.path.insert(0,S); import info
R=S+'originais/'; AIR=R+'rlvm_target_27_air.apk'; CLA=R+'rlvm_target27w_clannad.apk'; KAN=R+'rlvm_target23_kanon.apk'
g,base,data,name,zn=dict(kanon=('kanon',CLA,KAN,'RLVM Kanon',b'kano.zip'),air=('air',AIR,AIR,'RLVM Air',b'aira.zip'),clannad=('clannad',CLA,CLA,'RLVM Clannad',b'clan.zip'),unico=('unico',CLA,KAN,'RLVM PT-BR',b'trio.zip'))[sys.argv[1]]
rd=lambda a,n: zipfile.ZipFile(a).read(n)
# mesmos arquivos fora o que e do jogo
b=zipfile.ZipFile(base); assert rd(base,'lib/armeabi-v7a/libapplication.so')==rd(AIR,'lib/armeabi-v7a/libapplication.so') and rd(base,'AndroidManifest.xml')==rd(AIR,'AndroidManifest.xml')
dex=bytearray(rd(base,'classes.dex')); assert dex.count(b'!Gamedata|data.zip')==1; p=dex.index(b'|data.zip')+1; dex[p:p+8]=zn
dex[12:32]=hashlib.sha1(dex[32:]).digest(); struct.pack_into('<I',dex,8,zlib.adler32(bytes(dex[12:])))
ar=bytearray(rd(base,'resources.arsc')); l=info.label(bytes(ar)); assert len(l)==1; cur=l[0][1]
if cur!=name:
    fl=struct.unpack_from('<I',ar,12+16)[0]; assert len(name)<=len(cur)
    if fl&256:
        o=bytes([len(cur),len(cur)])+cur.encode()+b'\0'; n=bytes([len(name),len(name)])+name.encode()+b'\0'
    else:
        f=lambda s: struct.pack('<H',len(s))+s.encode('utf-16le')+b'\0\0'; o,n=f(cur),f(name)
    assert ar.count(o)==1; q=ar.index(o); ar[q:q+len(o)]=n+bytes(len(o)-len(n))
assert info.label(bytes(ar))[0][1]==name
A=info.pool(rd(base,'resources.arsc'),12)[0]; B=info.pool(bytes(ar),12)[0]; assert [(x,y) for x,y in zip(A,B) if x!=y]==([(cur,name)] if cur!=name else [])
W=S+'saida/'+g; os.makedirs(W,exist_ok=True); os.chdir(W); tmp='base.apk'
sub={'classes.dex':bytes(dex),'resources.arsc':bytes(ar),'assets/data.zip':rd(data,'assets/data.zip'),'AndroidManifest.xml':open(S+'AndroidManifest.xml','rb').read()}
ft=lambda a: zipfile.ZipFile(io.BytesIO(rd(a,'assets/data.zip')))
bio=io.BytesIO(); k=ft(KAN)
with zipfile.ZipFile(bio,'w') as y:
    for nm,c in (('DroidSansFallbackFull.ttf',k.read('DroidSansFallbackFull.ttf')),('FonteClannad.ttf',ft(CLA).read('DroidSansFallbackFull.ttf')),('readme.txt',k.read('readme.txt'))):
        zi=zipfile.ZipInfo(nm,(2026,12,26,12,0,0)); zi.compress_type=8 if nm.endswith('ttf') else 0; zi.create_system=0; y.writestr(zi,c,compresslevel=9 if zi.compress_type else None)
if g=='unico': sub['assets/data.zip']=bio.getvalue()
with zipfile.ZipFile(tmp,'w') as z:
    for i in b.infolist():
        if i.filename.startswith('META-INF/'): continue
        n='assets/'+zn.decode() if i.filename=='assets/data.zip' else i.filename; zi=zipfile.ZipInfo(n,i.date_time); zi.compress_type=i.compress_type; z.writestr(zi,sub.get(i.filename) or b.read(i))
open('libapplication.so','wb').write(open(S+'saida/lib_%s/libapplication.so'%('unico' if g=='unico' else 'separados'),'rb').read())
OUT=S+'saida/rlvm_target27_%s.apk'%g
subprocess.run([sys.executable,S+'assinar.py',OUT,os.path.abspath(tmp)],check=True)
