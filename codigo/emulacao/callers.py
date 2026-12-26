import sys,struct,importlib.util
s=importlib.util.spec_from_file_location('d',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'dis.py')); d=importlib.util.module_from_spec(s); s.loader.exec_module(d)
want={int(x,16) for x in sys.argv[1:]}
starts=sorted(a for a in d.sy if 0x1a0c60<=a<0x320084)
import bisect
b=d.b
for p in range(0x1a0c60,0x320080,2):
    h1,h2=struct.unpack_from('<HH',b,p)
    if h1&0xf800==0xf000 and h2&0xc000 in(0xc000,0x8000) and (h2&0x1000 or h2&0xd000==0xc000):
        S=h1>>10&1;j1=h2>>13&1;j2=h2>>11&1
        if h2&0xd000==0x8000: continue
        i1=1-(j1^S);i2=1-(j2^S)
        o=(S<<24|i1<<23|i2<<22|(h1&0x3ff)<<12|(h2&0x7ff)<<1); o-= (S<<25)
        t=p+4+o
        if h2&0xd000==0xc000: t&=~3
        if t in want:
            f=starts[bisect.bisect_right(starts,p)-1]; print(hex(t),d.name(t),'<-',hex(p),d.name(f))
