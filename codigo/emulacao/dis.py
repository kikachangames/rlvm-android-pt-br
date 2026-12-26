import sys,struct,glob,re,ctypes as C,bisect,subprocess
import os
SO=os.environ['RLVM_SO']  # caminho da libapplication.so original
b=open(SO,'rb').read(); D=0x1000
off=lambda v: v if v<0x3902ac else v-D
lib=sorted(glob.glob('/usr/lib/x86_64-linux-gnu/libLLVM*.so*')+glob.glob('/usr/lib/llvm*/lib/libLLVM*.so*'))[-1]
L=C.CDLL(lib)
for f in ('TargetInfo','TargetMC','Disassembler'): getattr(L,'LLVMInitializeARM'+f)()
L.LLVMCreateDisasm.restype=C.c_void_p
dc=L.LLVMCreateDisasm(b'thumbv7-linux-androideabi',None,0,None,None)
L.LLVMDisasmInstruction.argtypes=[C.c_void_p,C.c_char_p,C.c_uint64,C.c_uint64,C.c_char_p,C.c_size_t]; L.LLVMDisasmInstruction.restype=C.c_size_t
# symbols
sy={}; und={}
so,=struct.unpack_from('<I',b,0x1593e0+4)
ST=0x399d4
def nm(i):
    n,v,s,inf,_,sh=struct.unpack_from('<IIIBBH',b,0x114+16*i); e=b.index(b'\0',ST+n); return b[ST+n:e].decode(),v,s
for i in range(so):
    n,v,s=nm(i)
    if v: sy.setdefault(v&~1 if s else v,(n,s))
# plt: GOT slot -> name
got={}
for i in range(2136//8):
    o,inf=struct.unpack_from('<II',b,0x19f76c+8*i); got[o]=nm(inf>>8)[0]
for i in range(195856//8):
    o,inf=struct.unpack_from('<II',b,0x16fa5c+8*i)
    if inf>>8: got.setdefault(o,nm(inf>>8)[0])
def plt(a):
    # add ip,pc,#x ; add ip,ip,#y ; ldr pc,[ip,#z]!
    if off(a)+12>len(b): return None
    w=struct.unpack_from('<3I',b,off(a))
    if w[0]&0xfffff000!=0xe28fc000: return None
    ror=lambda i:(((i&255)>>(2*(i>>8&15)))|((i&255)<<(32-2*(i>>8&15))))&0xffffffff
    return got.get((a+8+ror(w[0]&0xfff)+ror(w[1]&0xfff)+(w[2]&0xfff))&0xffffffff)
dem={}
def name(a):
    n=plt(a) or (sy.get(a) or [None])[0]
    if n: 
        if n not in dem: dem[n]=subprocess.run(['c++filt',n],capture_output=True,text=True).stdout.strip().replace('std::basic_string<char, std::char_traits<char>, std::allocator<char> >','string')
        return dem[n]
def dis(a,size=None):
    a&=~1; s=size or sy[a][1]; print('\n==',hex(a),name(a),s); p=a; buf=C.create_string_buffer(200)
    while p<a+s:
        k=L.LLVMDisasmInstruction(dc,b[off(p):off(p)+4],4,p,buf,200)
        if not k: print(f'{p:x}: .short {b[off(p)]|b[off(p)+1]<<8:04x}'); p+=2; continue
        t=buf.value.decode().strip().replace('\t',' '); x=''
        m=re.match(r'(blx|bl|b\S*|cbn?z) (?:r\d+, )?#(-?\d+)$',t)
        if m:
            base=p+4
            if m[1]=='blx': base&=~3
            T=base+int(m[2]); x=f' -> {T:x} {name(T) or ""}'
        m=re.match(r'ldr\S* (\w+), \[pc, #(\d+)\]',t)
        if m:
            q=((p+4)&~3)+int(m[2]); x=f' ; ={struct.unpack_from("<I",b,off(q))[0]:#x}'
        print(f'{p:x}: {t}{x}'); p+=k
if __name__=='__main__':
    for a in sys.argv[1:]:
        q=a.split(':'); dis(int(q[0],16), int(q[1]) if len(q)>1 else None)
