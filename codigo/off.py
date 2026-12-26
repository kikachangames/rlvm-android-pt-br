import zipfile,sys,struct
z=zipfile.ZipFile(sys.argv[1]); f=open(sys.argv[1],'rb').read(); bad=[]
for i in z.infolist():
    if i.compress_type==0:
        n,e=struct.unpack_from('<HH',f,i.header_offset+26)
        if (i.header_offset+30+n+e)%4: bad.append(i.filename)
print('desalinhados:',bad)
