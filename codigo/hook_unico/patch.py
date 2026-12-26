import struct,sys
import os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
b=bytearray(open('in/libapplication.so','rb').read()); orig=bytes(b); code=open('hook.bin','rb').read()
VA=0x3be000; H={'std':int(sys.argv[1],16)&~1,'rec':int(sys.argv[2],16)&~1,'main':int(sys.argv[3],16)&~1,'white':int(sys.argv[4],16)&~1,'font':int(sys.argv[5],16)&~1}
def enc(p,t,link):
    o=t-(p+4); assert -(1<<24)<=o<(1<<24)
    s=(o>>24)&1;i1=(o>>23)&1;i2=(o>>22)&1
    return struct.pack('<HH',0xf000|s<<10|(o>>12)&0x3ff,(0xd000 if link else 0x9000)|(1^i1^s)<<13|(1^i2^s)<<11|(o>>1)&0x7ff)
for p,old,new,l in ((0x29efba,0x29e714,H['std'],1),(0x2a538e,0x29f0e8,H['rec'],0),(0x29ff40,0x29f6bc,H['main'],1),(0x2a7f4e,0x2a8a6c,H['white'],1),(0x20533a,0x24e848,H['font'],1),(0x29d48c,0x24e848,H['font'],1)):
    assert b[p:p+4]==enc(p,old,l),hex(p); b[p:p+4]=enc(p,new,l)
def mw(rd,imm,t):
    return struct.pack('<HH',(0xf2c0 if t else 0xf240)|(imm>>11&1)<<10|imm>>12,(imm>>8&7)<<12|rd<<8|imm&255)
def sub(p,old,new):
    assert bytes(b[p:p+len(old)])==old,(hex(p),bytes(b[p:p+len(old)]).hex()); b[p:p+len(new)]=new
sub(0x2a7f56,struct.pack('<HH',0xf06f,0x417f),struct.pack('<HH',0xf04f,0x3118))   # fundo 0x181818
sub(0x2a7f6e,mw(1,0xd9ff,0),mw(1,0x4a7a,0)); sub(0x2a7f76,mw(1,0xc3,1),mw(1,0x2a,1))   # selecao 0x2a4a7a
sub(0x2a0540,b'\x00\x21',b'\xff\x21')                       # botao ativo: branco
sub(0x2a0584,b'\x64\x21',b'\x82\x21'); sub(0x2a2038,b'\x64\x21',b'\x82\x21') # inativo: cinza 130
sub(0x2a5576,b'\x64\x21',b'\x82\x21')  # item inativo do menu
import glob,os
for f in sorted(glob.glob(S+'skin/escura/*.png')):
    va=int(os.path.basename(f)[:-4],16)-0x1000; old=open(S+'skin/original/'+os.path.basename(f),'rb').read(); new=open(f,'rb').read()
    assert len(new)<=len(old) and b[va:va+len(old)]==old; b[va:va+len(old)]=new+bytes(len(old)-len(new))
ph=[list(struct.unpack_from('<8I',b,52+32*i)) for i in range(7)]
assert ph[0][0]==6 and ph[1][0]==ph[2][0]==1 and ph[2][2]+ph[2][5]==0x3bd400
ph[2][5]+=0x10
fo=(len(b)+4095)&~4095; b+=bytes(fo-len(b))+code
new=[1,fo,VA,VA,len(code),len(code),5,0x1000]
ph=[ph[1],ph[2],new]+ph[3:]          # troca PT_PHDR (opcional) pelo novo segmento
for i,p in enumerate(ph): struct.pack_into('<8I',b,52+32*i,*p)
open('libapplication.so','wb').write(b)
print('bytes alterados no original:',sum(x!=y for x,y in zip(orig,b)),'novo tamanho',len(b))
