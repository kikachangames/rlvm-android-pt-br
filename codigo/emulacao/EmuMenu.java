import ghidra.app.script.GhidraScript; import ghidra.app.emulator.EmulatorHelper; import ghidra.program.model.address.*; import ghidra.program.model.symbol.*; import ghidra.program.model.mem.*; import ghidra.program.model.lang.*;
import ghidra.pcode.memstate.*; import ghidra.pcode.emulate.*; import ghidra.pcode.pcoderaw.*; import ghidra.pcode.emulate.callother.*; import ghidra.pcode.error.LowlevelError; import java.util.*; import java.math.BigInteger;
public class EmuMenu extends GhidraScript {
  static final long B=0x10000000L, HEAP=0x40000000L, STK=0x7f000000L, RET=0x6ffffff0L;
  EmulatorHelper e; long hp=HEAP; Map<Long,String> ext=new HashMap<>(); long lastPc; TreeMap<String,Integer> calls=new TreeMap<>(); boolean bad=false; long steps; long plat,mach,snd,blk,top; ArrayDeque<Long> trail=new ArrayDeque<>(); Register ctxT; Set<Long> freed=new HashSet<>(); List<String> texts=new ArrayList<>(); int saves=0;
  Address ad(long a){return currentProgram.getAddressFactory().getDefaultAddressSpace().getAddress(a&0xffffffffL);}
  long r(String n){return e.readRegister(n).longValue()&0xffffffffL;} void w(String n,long v){e.writeRegister(n,BigInteger.valueOf(v&0xffffffffL));}
  long r32(long a){try{byte[] b=e.readMemory(ad(a),4);return (b[0]&255L)|(b[1]&255L)<<8|(b[2]&255L)<<16|(b[3]&255L)<<24;}catch(Exception x){throw new RuntimeException(x);}}
  int r8(long a){return e.readMemoryByte(ad(a))&255;}
  void w32(long a,long v){e.writeMemory(ad(a),new byte[]{(byte)v,(byte)(v>>8),(byte)(v>>16),(byte)(v>>24)});}
  long alloc(long n){long a=hp; hp+=((n+15)&~15L)+16; if(n>0)e.writeMemory(ad(a),new byte[(int)n]); return a;}
  String cs(long a){StringBuilder s=new StringBuilder();java.io.ByteArrayOutputStream o=new java.io.ByteArrayOutputStream();int c;while((c=r8(a++))!=0&&o.size()<400)o.write(c);return new String(o.toByteArray(),java.nio.charset.StandardCharsets.UTF_8);}
  long cstr(String s){byte[] b=(s+"\0").getBytes(java.nio.charset.StandardCharsets.UTF_8);long a=alloc(b.length);e.writeMemory(ad(a),b);return a;}
  void die(String m){ if(bad)return; bad=true; StringBuilder s=new StringBuilder("### FALHA: "+m+" pc="+Long.toHexString(lastPc-B)+" em "+fn(lastPc)+"\n trilha:"); for(long t:trail)s.append(" ").append(Long.toHexString(t-B)); println(s.toString()); println(" regs r0="+Long.toHexString(r("r0"))+" r1="+Long.toHexString(r("r1"))+" r2="+Long.toHexString(r("r2"))+" r3="+Long.toHexString(r("r3"))+" lr="+Long.toHexString(r("lr")-B)); }
  String fn(long a){ Symbol best=null; SymbolIterator it=currentProgram.getSymbolTable().getPrimarySymbolIterator(ad(a),false); return it.hasNext()?it.next().getName():"?"; }
  long stub(String n)throws Exception{ long a=r("r0"),b=r("r1"),c=r("r2"),d=r("r3");
    switch(n){
      case "fopen": if(cs(a).equals("FonteClannad.ttf")){ println("   fopen FonteClannad.ttf -> "+!opt("semfonte")); return opt("semfonte")?0:alloc(256); } println("   fopen("+cs(a)+","+cs(b)+") -> "+opt("rw")); return opt("rw")?alloc(256):0;
      case "stat": { String q=cs(a); boolean ok=q.endsWith("DroidSansFallbackFull.ttf"); if(ok){ e.writeMemory(ad(b),new byte[104]); w32(b+16,0x81a4);} return ok?0:-1; }
      case "__errno": { if(en==0)en=alloc(4); w32(en,2); return en; }
      case "open": println("   open("+cs(a)+")"); return -1;
      case "malloc": return alloc(a); case "calloc": return alloc(a*b);
      case "realloc": {long p=alloc(b); if(a!=0)for(long i=0;i<b;i++)if(a+i<hp)e.writeMemory(ad(p+i),e.readMemory(ad(a+i),1)); return p;}
      case "free": if(a!=0&&(a<HEAP||a>=hp))die("free invalido "+Long.toHexString(a)); else if(a!=0&&!freed.add(a))die("free duplo "+Long.toHexString(a)); return 0;
      case "memcpy": case "memmove": case "__aeabi_memcpy": case "__aeabi_memmove": if(c>0)e.writeMemory(ad(a),e.readMemory(ad(b),(int)c)); return a;
      case "memset": {byte[] z=new byte[(int)c];Arrays.fill(z,(byte)b);if(c>0)e.writeMemory(ad(a),z);return a;}
      case "strlen": {long i=0;while(r8(a+i)!=0)i++;return i;}
      case "memchr": for(long i=0;i<c;i++)if(r8(a+i)==(b&255))return a+i; return 0;
      case "memcmp": for(long i=0;i<c;i++){int x=r8(a+i)-r8(b+i);if(x!=0)return x;} return 0;
      case "strcmp": for(long i=0;;i++){int x=r8(a+i),y=r8(b+i);if(x!=y)return x-y;if(x==0)return 0;}
      case "__aeabi_idiv": return b==0?0:(int)a/(int)b; case "__aeabi_uidiv": return b==0?0:a/b;
      case "__aeabi_idivmod": w("r1",(int)a%(int)b); return (int)a/(int)b; case "__aeabi_uidivmod": w("r1",a%b); return a/b;
      case "abort": case "__assert2": case "raise": die("abort/"+n); return 0;
      case "TTF_OpenFont": return alloc(64); case "TTF_FontHeight": case "TTF_FontLineSkip": case "TTF_FontAscent": return 20;
      case "TTF_SizeUTF8": if(c!=0)w32(c,cs(b).length()*10); if(d!=0)w32(d,20); return 0;
      case "TTF_RenderUTF8_Blended": case "TTF_RenderUTF8_Solid": texts.add(cs(b)+"#"+Long.toHexString(c&0xffffff)); return surf(cs(b).length()*10,20);
      case "SDL_RWFromMem": {long p=alloc(16);w32(p,a);w32(p+4,b);return p;}
      case "IMG_LoadPNG_RW": {long p=r32(a); if(r8(p)!=0x89||r8(p+1)!='P')die("PNG invalido"); int W=r8(p+18)<<8|r8(p+19),H=r8(p+22)<<8|r8(p+23); return surf(W,H);}
      case "SDL_CreateRGBSurface": return surf(Math.max(1,(int)b),Math.max(1,(int)c)); case "SDL_ConvertSurface": return surf((int)r32(a+8),(int)r32(a+12));
      case "glGenTextures": w32(b,7); return 0; case "pthread_getspecific": return 0; case "pthread_self": return 1; case "pthread_once": return 0;
      default: if(!n.startsWith("gl")&&!n.startsWith("SDL")&&!n.startsWith("pthread")&&falta.add(n))println("   (sem simulacao: "+n+")"); return 0; } }
  long surf(int W,int H){long s=alloc(64),f=alloc(64);w32(s+4,f);w32(s+8,W);w32(s+12,H);w32(s+16,W*4);w32(s+20,alloc((long)W*H*4));return s;}
  long call(long f,long... a)throws Exception{ if(bad)return 0; f=(f<B?f+B:f); long sp=STK-0x4000; w("sp",sp); for(int i=0;i<a.length&&i<4;i++)w("r"+i,a[i]); for(int i=4;i<a.length;i++)w32(sp+4*(i-4),a[i]); w("lr",RET); return run(f); }
  void jump(long t){ boolean th=(t&1)!=0; e.writeRegister(e.getPCRegister(),BigInteger.valueOf(t&~1L)); w0("TB",0); mode=th?1:0; e.writeRegister("ISAModeSwitch",BigInteger.valueOf(th?1:0)); }
  void w0(String n,long v){ if(currentProgram.getRegister(n)!=null)e.writeRegister(n,BigInteger.valueOf(v)); }
  long run(long f)throws Exception{ jump(f); long n=0; while(!bad){ long pc=e.getExecutionAddress().getOffset(); if(pc==(RET&~1L))break; lastPc=pc; trail.add(pc); if(trail.size()>40)trail.poll(); String x=ext.get(pc);
      if(x!=null){ calls.merge(x,1,Integer::sum); long lr=r("lr"); w("r0",stub(x)); jump(lr); continue; }
      long o=pc-B;
      if(o==0x229d24){ long lr=r("lr"),out=r("r0"); long q=alloc(16),t=cstr("/x/global.sav.gz"); e.writeMemory(ad(q),new byte[16]); w32(alloc(0),0); long rep=alloc(64); byte[] z="/x/global.sav.gz\0".getBytes(); w32(rep,z.length-1); w32(rep+4,z.length-1); w32(rep+8,0); e.writeMemory(ad(rep+12),z); w32(out,rep+12); jump(lr); continue; }
      if(o==0x22ce54&&!opt("realsave")){ saves++; long lr=r("lr"); jump(lr); continue; }
      if(o==0x3060cc){ die("excecao C++ lancada (__cxa_throw), lr="+Long.toHexString(r("lr")-B)); break; }
      if(o==SYSCMD&&plat!=0){ long lr=r("lr"); println("   invokeSyscom("+r("r2")+")"); long m=r("r1"); w("r0",plat); w("r1",m); jump(B+0x29efa9); continue; }
      if(mode!=0){ int h1=r8(pc)|r8(pc+1)<<8,h2=r8(pc+2)|r8(pc+3)<<8; if((h1&0xfff0)==0xea10&&(h2&0x70f0)==0x0020&&(h2>>8&15)!=15){ long rm=r("r"+(h2&15)),res=r("r"+(h1&15))&(((int)rm)<0?0xffffffffL:0); w("r"+(h2>>8&15),res); e.writeRegister("CY",(int)rm<0?1:0); e.writeRegister("ZR",res==0?1:0); e.writeRegister("NG",(res>>31)&1); jump((pc+4)|1); continue; } }
      e.setContextRegister(ctxT,mode!=0?BigInteger.ONE:BigInteger.ZERO); if(!e.step(monitor)){ die("passo falhou: "+e.getLastError()); break; }
      if(isa>=0){ long t=e.getExecutionAddress().getOffset(); mode=isa; isa=-1; }
      steps++; if(++n>30000000L){die("laco infinito");} if(monitor.isCancelled())break; }
    return r("r0"); }
  boolean opt(String k){ return Arrays.asList(getScriptArgs()).contains(k); }
  long en=0; Set<String> falta=new TreeSet<>();
  void fonte(long hook)throws Exception{ for(String g:new String[]{"kanon","air","clannad"}){ long gx=alloc(64); call(0x247b6d,gx); int n=0;
      byte[] all=java.nio.file.Files.readAllBytes(java.nio.file.Path.of(System.getenv("RLVM_INI")+"/g_"+g+".ini")); int st=0; List<byte[]> L=new ArrayList<>(); for(int i=0;i<all.length;i++)if(all[i]==10){L.add(Arrays.copyOfRange(all,st,i));st=i+1;}
      for(byte[] l:L){ if(n++>=40)break; long c=alloc(l.length+1); if(l.length>0)e.writeMemory(ad(c),l); long q=alloc(8); call(0x2f18c0,q,c,alloc(4)); call(0x248cb1,gx,q); }
      println("mapa n="+r32(gx+20)+" strings="+(r32(gx+28)-r32(gx+24))/4); if(opt("dump")){ StringBuilder z=new StringBuilder(); ArrayDeque<Long> dq=new ArrayDeque<>(); if(r32(gx+8)!=0)dq.add(r32(gx+8)); while(!dq.isEmpty()&&z.length()<700){ long nd=dq.poll(); z.append("[").append(cs(r32(nd+16))).append("]"); for(int k=8;k<16;k+=4)if(r32(nd+k)!=0)dq.add(r32(nd+k)); } println("chaves "+z); }
      long sys=alloc(512),vt=alloc(64); w32(sys,vt); w32(vt+20,B+0x2044b5); w32(sys+196,gx); long out=alloc(8); call(hook|1,out,sys); println("FONTE "+g+" linhas="+Math.min(n,40)+" -> "+(bad?"FALHOU":cs(r32(out)))); } }
  int isa=-1,mode=0;
  long SYSCMD=0x1bb000L;
  void deque(long q){ long map=alloc(64*4),node=alloc(512); w32(q,map); w32(q+4,64); w32(map+20*4,node); for(int k=0;k<2;k++){long i=q+8+16*k; w32(i,node); w32(i+4,node); w32(i+8,node+512); w32(i+12,map+20*4);} }
  void drain()throws Exception{ for(int guard=0;guard<20&&!bad;guard++){ boolean any=false; for(int off:new int[]{28,68}){ long q=blk+off; List<Long> L=new ArrayList<>(); for(long c=r32(q+8);c!=r32(q+24);c+=16)L.add(c); if(L.isEmpty())continue; any=true; List<Long> cp=new ArrayList<>(); for(long c:L){long p=alloc(16);e.writeMemory(ad(p),e.readMemory(ad(c),16));cp.add(p);} deque(q); for(long p:cp){ if(bad)return; call(r32(p+12),p,mach); } } if(!any)return; } }
  void show()throws Exception{ long b=r32(plat+88),en=r32(plat+92); println("   janelas="+(en-b)/4+" volumes musica="+r32(snd+216)+" voz="+r32(snd+244)+" efeitos="+r32(snd+224)+" sistema="+r32(snd+232)+" saves="+saves); }
  void draw()throws Exception{ texts.clear(); long v=r32(top); call(r32(v+8),top,gfx); println("   desenhou: "+texts); }
  long gfx;
  void click(String ev)throws Exception{ if(bad)return; println("-> "+ev); long b=r32(plat+88),en=r32(plat+92); if(en==b){println("   sem janela!");bad=true;return;} long win=r32(en-4); long s=alloc(8); call(0x2f18c0,s,cstr(ev),alloc(4)); long evt=alloc(32); w32(evt+4,win); long ae=ACT; call(ae|1,evt,win,s); call(0x2a5361,win,evt); drain(); show(); draw(); }
  long ACT;
  long sym(String n){ for(Symbol s:currentProgram.getSymbolTable().getSymbols(n)){ if(!s.isExternal()&&s.getAddress().isMemoryAddress()&&s.getAddress().getOffset()>=B)return s.getAddress().getOffset()-B; } throw new RuntimeException("sem simbolo "+n); }
  public void run() throws Exception {
    e=new EmulatorHelper(currentProgram); { Object de=e.getEmulator(); var f1=de.getClass().getDeclaredField("emulator"); f1.setAccessible(true); Object em=f1.get(de); var f2=em.getClass().getDeclaredField("instructionStateModifier"); f2.setAccessible(true); Object im=f2.get(em); var f3=im.getClass().getSuperclass().getDeclaredField("pcodeOpMap"); f3.setAccessible(true); ((Map<?,?>)f3.get(im)).clear(); }
    ctxT=currentProgram.getRegister("TMode"); Memory m=currentProgram.getMemory();
    for(MemoryBlock b:m.getBlocks())println(b.getName()+" "+b.getStart()+" "+b.getEnd()+" "+b.isInitialized());
    MemoryBlock xb=m.getBlock("EXTERNAL"); SymbolIterator it=currentProgram.getSymbolTable().getPrimarySymbolIterator(new AddressSet(xb.getStart(),xb.getEnd()),true); while(it.hasNext()){Symbol s=it.next();ext.put(s.getAddress().getOffset(),s.getName());} println("externos "+ext.size());
    for(MemoryBlock b:m.getBlocks())if(!b.isInitialized()&&b!=xb&&b.getStart().isMemoryAddress()&&b.getSize()<0x100000)e.writeMemory(b.getStart(),new byte[(int)b.getSize()]);
    e.writeMemory(ad(B+0x3bd400L),new byte[0xc00]);
    e.writeMemory(ad(STK-0x10000),new byte[0x10000]);
    e.registerDefaultCallOtherCallback(new BreakCallBack(){ public boolean pcodeCallback(PcodeOpRaw op)throws LowlevelError{ return true; }});
    e.registerCallOtherCallback("hasExclusiveAccess",new BreakCallBack(){ public boolean pcodeCallback(PcodeOpRaw op)throws LowlevelError{ emulate.getMemoryState().setValue(op.getOutput(),1); return true; }});
    e.registerCallOtherCallback("setISAMode",new BreakCallBack(){ public boolean pcodeCallback(PcodeOpRaw op)throws LowlevelError{ isa=(int)emulate.getMemoryState().getValue(op.getInput(1)); return true; }});
    e.setMemoryFaultHandler(new MemoryFaultHandler(){ public boolean uninitializedRead(Address a,int s,byte[] buf,int o){ if(!a.getAddressSpace().isLoadedMemorySpace())return false; if(xb.contains(a))return true; long v=a.getOffset(); if(v>=STK-0x100000&&v<STK)return true; die("leitura invalida em "+a); return true; } public boolean unknownAddress(Address a,boolean wr){ die("endereco desconhecido "+a); return true; }});
    SYSCMD=sym("_ZN6System12invokeSyscomER9RLMachinei")&~1L; 
    { byte[] ct=new byte[257]; for(int i=0;i<128;i++){ int f=0; if(i>='A'&&i<='Z')f|=1; if(i>='a'&&i<='z')f|=2; if(i>='0'&&i<='9')f|=4; if(i==32||(i>=9&&i<=13))f|=8; if((i>32&&i<48)||(i>57&&i<65)||(i>90&&i<97)||(i>122&&i<127))f|=16; if(i<32||i==127)f|=32; if((i>='A'&&i<='F')||(i>='a'&&i<='f'))f|=64; if(i==32)f|=128; ct[i+1]=(byte)f; }
      byte[] lo=new byte[514],up=new byte[514]; lo[0]=lo[1]=up[0]=up[1]=(byte)255; for(int i=0;i<256;i++){ lo[2*i+2]=(byte)(i>='A'&&i<='Z'?i+32:i); up[2*i+2]=(byte)(i>='a'&&i<='z'?i-32:i); }
      byte[][] T={ct,lo,up}; String[] N={"_ctype_","_tolower_tab_","_toupper_tab_"}; for(int k=0;k<3;k++){ long t=alloc(600); e.writeMemory(ad(t),T[k]); for(var x:ext.entrySet())if(x.getValue().equals(N[k])){ w32(x.getKey(),t); println("tabela "+N[k]); } } }
    // construtores estaticos
    MemoryBlock ia=m.getBlock(".init_array"); if(ia!=null&&getScriptArgs().length>0){ for(long p=ia.getStart().getOffset();p<ia.getEnd().getOffset();p+=4){long f=r32(p); if(f>B){bad=false; run2(f);} } println("init_array ok passos="+steps+" falha="+bad); bad=false; }
    ACT=sym("_ZN3gcn11ActionEventC1EPNS_6WidgetERKSs")&~1L;
    plat=alloc(256); mach=alloc(512); long sys=alloc(1024); snd=alloc(1024); blk=alloc(256); w32(mach+72,sys); w32(sys+192,snd); for(int o:new int[]{216,224,232,244})w32(snd+o,255); w32(snd+100,255); for(int i=0;i<26;i++)e.writeMemory(ad(snd+104+i),new byte[]{(byte)255});
    deque(blk+28); deque(blk+68); w32(plat+44,blk); w32(plat+56,640); w32(plat+60,480);
    // fonte real do rlvm
    long font=alloc(64), s=alloc(8); call(0x2f18c0,s,cstr("fonte.ttf"),alloc(4)); call(sym("_ZN15SDLTrueTypeFontC1ERKSsi")|1,font,s,17); println("fonte ok="+!bad); call(sym("_ZN3gcn6Widget13setGlobalFontEPNS_4FontE")|1,font);
    top=alloc(512); call(sym("_ZN3gcn9ContainerC1Ev")|1,top); w32(plat+76,top); call(0x2a8831,top,640,480); 
    gfx=alloc(256); call(sym("_ZN11GCNGraphicsC1Eii")|1,gfx,640,480); long vg=r32(gfx); call(r32(vg+8),gfx); println("graficos ok="+!bad);
    for(String k:getScriptArgs())if(k.startsWith("fonte=")){ fonte(Long.parseLong(k.substring(6),16)); println("resultado: "+(bad?"FALHOU":"SEM FALHA")); return; }
    println("== abrir menu de volume"); call(0x29efa9,plat,mach,4); drain(); show(); draw();
    if(opt("curto")){ click("VOLM0"); click("VOLS02"); click("VOLX"); } else for(int c=0;c<4;c++)for(int l=0;l<7;l+=(c==0?1:3)){ click("VOLM"+c); click("VOLS"+c+l); }
    if(!opt("curto")){ click("VOLM1"); click("VOLB"); click("VOLX"); }
    println("resultado: "+(bad?"FALHOU":"SEM FALHA")+" passos="+steps); println("externas usadas: "+calls); e.dispose();
  }
  void run2(long f)throws Exception{ w("sp",STK-0x4000); w("lr",RET); run(f); }
}
