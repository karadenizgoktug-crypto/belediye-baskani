/* Belediye Başkanı – izometrik şehir motoru (WebGL2).
   Resimler sanat/ klasöründeki Blender modellerinden pişirilir. Oyun kuralı içermez; yalnız çizer ve dokunuşu arsaya çevirir. */
window.SehirMotor = function (canvas, opt) {
'use strict';
const gl = canvas.getContext('webgl2', { alpha:false, antialias:false, premultipliedAlpha:true, powerPreference:'low-power', preserveDrawingBuffer:!!opt.capture });
if (!gl) return null;
/* kalite: 2 Yüksek (HDR, zamansal kenar yumuşatma, hareket bulanıklığı, yansıma, yüzey verisi) · 1 Orta (HDR, parlama, sinema tonu, yansıma) · 0 Sade (tek geçiş) */
const fbf = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'); const maxQ = fbf ? 2 : 0; let ql = Math.min(maxQ, opt.quality ?? 2);
const G = 32, ZH = .61237, PX = 256;
const hash = (x, y, s = 0) => { let h = (Math.imul(x + 4096, 374761393) + Math.imul(y + 4096, 668265263) + Math.imul(s, 2147483629)) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const riverC = x => -3.45 + .55 * Math.sin(x * .42 + .6) + .22 * Math.sin(x * 1.05 + 1.4), riverW = x => .78 + .14 * Math.sin(x * .7 + 2);
const HWX = -2;                       // çevre yolu sütunu

/* ------------------------------------------------------------ gölgelendiriciler */
const COMMON = `
uniform sampler2D uNoise; uniform float uT, uCloud; uniform vec4 uView; uniform float uTile, uSz, uNight; uniform vec3 uAmb, uHaze; uniform float uSat, uPoll, uShK, uRain; uniform sampler2D uGrid;
uniform float uFc, uHK, uAer; uniform vec2 uJit, uRes; uniform sampler2D uShadow;
vec2 PX(){ vec2 q=gl_FragCoord.xy*uFc; return vec2(q.x,uRes.y-q.y)-uJit; }
vec2 SUV(vec2 p){ return vec2(p.x,uRes.y-p.y)/uRes; }
vec3 shade(vec2 su, float k){ vec2 s=texture(uShadow,su).rg; return (1.-s.r*uShK*k*vec3(.96,.93,.87))*(1.-s.g*.42*vec3(1.,.97,.90)); }   // güneş gölgesi + temas gölgesi
vec3 tone(vec3 c){ float x=min(c.r,min(c.g,c.b)), of=x<.036?x-13.9*x*x:.018; c-=of; float p=max(c.r,max(c.g,c.b)); const float S=.74; if(p<S) return c; float d=1.-S, n=1.-d*d/(p+d-S); c*=n/p; float g=1.-1./(.15*(p-n)+1.); return mix(c,vec3(n),g); }   // omuzlu film eğrisi, orta tonlar korunur
vec4 outp(vec3 c, float a){   // c: algısal uzayda renk (1'i aşabilir)
#if HDR
  return vec4(c*c*a,a);
#else
  return vec4(sqrt(max(tone(c*c),0.))*a,a);
#endif
}
vec4 outl(vec3 c){ 
#if HDR
  return vec4(c*c*1.7+c*.03,0.);
#else
  return vec4(c,0.);
#endif
}
vec2 toWorld(vec2 p){ vec2 q=(p-uView.zw*.5)/uTile+uView.xy; return vec2(q.x+2.*q.y, 2.*q.y-q.x); }
float cloud(vec2 w){ float n=texture(uNoise,w*.021+vec2(uT*.0021,-uT*.0009)).r*.65+texture(uNoise,w*.053+vec2(uT*.003,0.)).g*.35; return 1.-uCloud*smoothstep(.50,.68,n); }
vec3 heat(vec3 c, vec2 w){ if(uPoll<.01) return c; float g=texture(uGrid,(w+24.)/64.).g; vec3 h=g<.33?mix(vec3(.35,.78,.45),vec3(.98,.86,.35),g*3.):g<.66?mix(vec3(.98,.86,.35),vec3(.93,.45,.22),g*3.-1.):mix(vec3(.93,.45,.22),vec3(.50,.16,.22),g*3.-2.); float l=dot(c,vec3(.3,.59,.11)); vec2 q=step(vec2(0.),w)*step(w,vec2(uSz)); return mix(c,h*(.45+l*.85),uPoll*.72*q.x*q.y); }
float outside(vec2 w){ vec2 d=max(max(-w-vec2(2.5,1.5),w-vec2(uSz)),0.); return length(d); }
vec3 grade(vec3 c, vec2 w){ float o=outside(w); float h=smoothstep(1.5,15.,o); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,uSat*(1.-.25*h)); c=mix(c,uHaze,h*.42); float py=((w.x+w.y)*.25-uView.y)*uTile/uView.w+.5; c=mix(c,uHaze*1.04,smoothstep(.46,-.12,py)*uAer); return c; }   // uzaklaştıkça hava tabakası
`;
const VS_FULL = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0.,1.); }`;
const FS_GROUND = `#version 300 es
precision highp float; layout(location=0) out vec4 o; layout(location=1) out vec4 o1; ${COMMON}
uniform sampler2D uGrass, uRf; uniform vec4 uSea; uniform float uGridK;
float rc(float x){ return -3.45+.55*sin(x*.42+.6)+.22*sin(x*1.05+1.4); }
float rcd(float x){ return .231*cos(x*.42+.6)+.231*cos(x*1.05+1.4); }
float rw(float x){ return .78+.14*sin(x*.7+2.); }
vec3 season(vec4 s, float n, float n2, float d){   // s: ilkbahar,yaz,sonbahar,kış ağırlıkları
  vec3 a=vec3(.435,.600,.225), b=vec3(.575,.690,.290), c=vec3(.480,.575,.235), dd=vec3(.640,.640,.310), e=vec3(.545,.545,.265), f=vec3(.690,.585,.300);
  vec3 g=s.x*mix(a,b,n)+s.y*mix(c,dd,n)+s.z*mix(e,f,n)+s.w*mix(vec3(.47,.48,.30),vec3(.56,.52,.35),n);
  return g; }
void main(){
  vec2 px=PX(), w=toWorld(px); float act=0.;
  vec4 n1=texture(uNoise,w*.043), n2=texture(uNoise,w*.17+.3), n3=texture(uNoise,w*.61);
  vec4 g=texture(uGrid,(w+24.)/64.);
  float macro=smoothstep(.30,.70,n1.r*.6+n2.g*.4);
  vec3 det=texture(uGrass,w*.5).rgb*2.*.6+texture(uGrass,mat2(.8,.6,-.6,.8)*w*.36+.37).rgb*2.*.4;
  float fade=clamp(uTile/170.,.25,1.); det=mix(vec3(1.),det,.62*fade);
  vec3 c=season(uSea,macro,n2.r,0.);
  float dirt=smoothstep(.60,.72,n2.b*.55+n1.g*.45)*(1.-.8*g.r); vec3 dc=vec3(.66,.57,.40)*(.86+.28*n3.r);
  c=mix(c,dc,dirt*.55);
  c=mix(c,c*vec3(.90,1.04,.84),g.r*.75*(1.-uSea.w));          // bakımlı çim
  // uzak orman zemini
  c*=det;
  // kar
  float sn=uSea.w; if(sn>.001){ float k=smoothstep(.30,.42,n2.r*.45+n3.g*.25+n1.b*.42+.09); vec3 sc=vec3(.915,.945,.99)*(.94+.09*n3.b)*mix(vec3(1.),det,.22); c=mix(c,sc,sn*k*.96); }
  // dere
  float dy=w.y-rc(w.x), sl=1./sqrt(1.+rcd(w.x)*rcd(w.x)); float hw=rw(w.x)+(n2.a-.5)*.22; float d=(abs(dy)-hw)*sl;
  if(d<.5){
    float bw=.10+.52*smoothstep(.30,.72,n1.g*.6+n2.r*.4); float bank=smoothstep(bw,bw*.25,d+(n3.r-.5)*.16); vec3 sand=mix(vec3(.74,.66,.49),vec3(.60,.55,.44),n3.g)*(.84+.32*n3.b); float peb=smoothstep(.62,.70,texture(uNoise,w*1.9).b); sand=mix(sand,vec3(.72,.71,.68)*(.8+.4*n3.r),peb*.55); sand=mix(sand,sand*vec3(.60,.59,.58),smoothstep(.09,.0,d));
    if(sn>.001) sand=mix(sand,vec3(.86,.90,.96)*(.95+.08*n3.b),sn*smoothstep(.0,.07,d+(n3.g-.5)*.08)*.95);
    c=mix(c,sand,bank);
    float wm=smoothstep(.018,-.018,d);
    if(wm>0.){
      float dep=smoothstep(.02,.60,-d+(n2.g-.5)*.16); vec2 fl=vec2(1.,rcd(w.x));
      float ph=fract(uT*.11), ph2=fract(uT*.11+.5), bl=abs(ph*2.-1.); float sp=mix(.45,1.,dep); vec2 a1=w-fl*ph*1.2*sp, a2=w-fl*ph2*1.2*sp+.37;
      vec3 r1=texture(uNoise,a1*vec2(.30,.62)).rgb*.65+texture(uNoise,a1*vec2(.9,1.8)).gbr*.35, r2=texture(uNoise,a2*vec2(.30,.62)).rgb*.65+texture(uNoise,a2*vec2(.9,1.8)).gbr*.35;
      vec3 r=mix(r1,r2,bl); vec2 nn=(r.xy-.5)*2.;
      vec3 bed=mix(sand*vec3(.62,.80,.74),vec3(.36,.60,.56),.55), mid=vec3(.20,.50,.545), deep=vec3(.115,.355,.450); vec3 wc=mix(bed,mid,smoothstep(.0,.42,dep)); wc=mix(wc,deep,smoothstep(.40,1.,dep));   // sığda taban görünür, ortada koyulaşır
      float ck=smoothstep(.46,.66,texture(uNoise,w*.035+nn*.03+vec2(uT*.0034,-uT*.0015)).r*.65+texture(uNoise,w*.09+nn*.05+uT*.004).g*.35); vec3 skyc=mix(vec3(.42,.66,.86),vec3(.93,.96,.99),ck*.85);
      wc=mix(wc,skyc,clamp(.17+nn.x*.42+nn.y*.22,0.,.46)*(1.-sn*.5));                      // gökyüzü ve bulutların yansıması
      act=.55; vec4 rf=texture(uRf,SUV(px)+nn*vec2(.020,.028)*uTile/uRes*(.4+dep)); if(rf.a>.004) wc=mix(wc,rf.rgb/rf.a*uHK*vec3(.60,.72,.70),rf.a*(.62-.18*dep)*(1.-sn*.8));   // kıyıdaki ağaçların yansıması
      wc*=.95+.16*(r.z-.5);
      vec2 fw=w-fl*uT*.09; float g1=texture(uNoise,fw*vec2(1.0,3.6)+vec2(uT*.010,0.)).r, g2=texture(uNoise,fw*vec2(1.7,5.2)-vec2(0.,uT*.013)).g; wc+=vec3(1.,.99,.94)*smoothstep(.66,.80,g1*.55+g2*.55)*smoothstep(.50,.66,n1.b*.5+r.x*.5)*.42*(1.-uNight*.8)*fade;   // seyrek, akıntı boyunca uzayan pırıltı
      float fo=smoothstep(.075,.0,-d-.008+(r.y-.5)*.12)*smoothstep(.50,.62,r.x*.6+n3.r*.4); wc=mix(wc,vec3(.93,.97,.97),fo*.55);
      if(uRain>.01){ vec2 cell=floor(w*7.), f=fract(w*7.)-.5; float h=texture(uNoise,(cell+.5)/256.*9.).r; float rt=fract(uT*1.3+h*7.); float rr=length(f); wc+=uRain*.35*smoothstep(.06,.0,abs(rr-rt*.45))*(1.-rt); }
      if(sn>.001) wc=mix(wc,mix(vec3(.72,.83,.90),vec3(.86,.92,.96),r1.x),sn*smoothstep(.34,.24,-d+(n2.r-.5)*.5+(n3.r-.5)*.12)*.92); if(sn>.001) wc=mix(wc,wc*vec3(.80,.90,.98),sn*.5);
      c=mix(c,wc,wm);
    }
  }
  // gölge
  c*=shade(SUV(px),1.);
  c*=cloud(w); 
  if(uRain>.01) c*=1.-.14*uRain;
  c=grade(c*uAmb,w); c=heat(c,w);
  // ızgara + yer önerisi
  if(uGridK>.001){ vec2 f=abs(fract(w)-.5); vec2 inb=step(vec2(0.),w)*step(w,vec2(uSz)); float in_=inb.x*inb.y; float px1=1.6/uTile; float ln=smoothstep(.5-px1*2.,.5-px1,max(f.x,f.y));
    float code=floor(texelFetch(uGrid,ivec2(floor(w)+24.),0).b*255.+.5); float e=max(f.x,f.y); float inn=smoothstep(.47,.455,e), rim=inn*smoothstep(.405,.42,e);
    if(in_>.5){ c=mix(c,vec3(1.),ln*.30*uGridK);
      vec3 hc=code<1.5?vec3(1.):code<2.5?vec3(.15,.78,.42):code<3.5?vec3(.90,.25,.20):vec3(.25,.27,.32); float ha=code<.5?0.:code<1.5?.16:code<3.5?.36:.22; c=mix(c,hc,inn*ha*uGridK); if(code>.5&&code<3.5) c=mix(c,mix(hc,vec3(1.),.25),rim*.85*uGridK); }
    else c=mix(c,c*.72,uGridK*.75); }
  o=outp(max(c,0.),1.); o1=vec4(.5,.5,act,1.); }`;
const VS_SPR = `#version 300 es
in vec2 aP; in vec2 aUV; in vec4 aC; in vec4 aK; in vec2 aW; in vec2 aV; uniform vec4 uView; uniform vec2 uJit; out vec2 v; out vec4 c; out vec4 k; out vec2 wpos; out vec2 vel;
void main(){ v=aUV; c=aC; k=aK; wpos=aW; vel=aV; vec2 P=aP+uJit; gl_Position=vec4(P.x/uView.z*2.-1.,1.-P.y/uView.w*2.,0.,1.); }`;
const FS_SPR = `#version 300 es
precision highp float; in vec2 v; in vec4 c; in vec4 k; in vec2 wpos; in vec2 vel; layout(location=0) out vec4 o; layout(location=1) out vec4 o1; ${COMMON}
precision mediump sampler2DArray; uniform sampler2DArray uA,uB,uL,uN; uniform float uSharp, uLod; uniform sampler2D uV,uVL,uP,uPL,uFX,uSpl,uRf,uLB; uniform float uMix,uLit,uDay,uDusk;
vec3 skyEnv(vec3 R, vec2 at){ float z=abs(R.z)+.14; vec2 q=R.xy/z*.055+at*.05+vec2(uT*.0045,-uT*.002); float n=texture(uNoise,q).r*.62+texture(uNoise,q*2.7+.31).g*.38; vec3 s=mix(vec3(.80,.89,.95),vec3(.27,.50,.80),smoothstep(0.,.85,abs(R.z))); s=mix(s,vec3(1.18,1.14,1.08),smoothstep(.47,.64,n)); return mix(s,s*vec3(1.35,.92,.66),uDusk); }
void main(){ int t=int(k.x+.5); vec2 dx=dFdx(v)*uLod, dy=dFdy(v)*uLod; vec4 a; vec3 L=vec3(0.); float hk=1.; vec3 N=vec3(0.,.78,.16);
  if(t>=10){ float pg=float(t-10); vec3 q=vec3(v,pg); a=textureGrad(uA,q,dx,dy); if(uSharp>0.) a=clamp(a+(a-textureLod(uA,q,1.2))*uSharp,vec4(0.),vec4(1.)); if(uMix>0.) a=mix(a,textureGrad(uB,q,dx,dy),uMix); a.rgb=min(a.rgb,a.a); if(uLit>0.) L=textureGrad(uL,q,dx,dy).rgb; L*=uHK; hk=uHK;
#if GBUF
    N=textureGrad(uN,q,dx,dy).rgb; N.xy=N.xy*2.-1.;
#endif
  }
  else if(t==2){ a=textureGrad(uV,v,dx,dy); if(uLit>0.) L=textureGrad(uVL,v,dx,dy).rgb; }
  else if(t==3){ a=textureGrad(uP,v,dx,dy); if(uLit>0.) L=textureGrad(uPL,v,dx,dy).rgb; }
  else if(t==4){ a=texture(uFX,v); }
  else { vec3 q=texture(uSpl,v).rgb*uHK; o=outl(q*c.rgb*uLit*1.5); o1=vec4(0.); return; }
  if(t==2||t==3) hk=uHK;
  if(t==4&&k.y>1.5){ o=outl(a.rgb*c.rgb*c.a); o1=vec4(0.); return; }               // toplamalı ışık
  if(a.a<.004) discard;
  vec2 px=PX(), su=SUV(px); vec3 col=a.rgb*c.rgb*hk; vec2 w=toWorld(px); vec3 al=col/a.a;
  if(k.y>.5&&k.y<1.5) col*=shade(su,1.);
  float l=dot(col,vec3(.3,.59,.11)); col=mix(col,vec3(l)*vec3(.80,.84,.92),k.z);
  vec2 q0=k.y>.5&&k.y<1.5?w:wpos; float cl=cloud(q0); vec3 un=a.a>0.?col/a.a:col; un*=uAmb*cl;
#if GBUF
  if(t>=10){ float nz=sqrt(max(0.,1.-dot(N.xy,N.xy))); vec3 n=vec3(N.xy,nz), R=2.*nz*n-vec3(0.,0.,1.); vec3 Rw=vec3(-.70711*R.x-.35355*R.y+.61237*R.z,.70711*R.x-.35355*R.y+.61237*R.z,.86603*R.y+.5*R.z);
    float up=smoothstep(.80,.95,N.y*.86603+nz*.5), rf=smoothstep(.52,.62,N.b), gls=clamp(N.b*2.-1.,0.,1.);
    if(rf>0.){ vec3 e=skyEnv(Rw,wpos); float fr=.22+.55*pow(1.-nz,3.); un+=rf*gls*fr*uDay*(e-vec3(.62,.72,.80))*(1.-.35*uRain); }      // camlarda kayan bulutlar
    if(uRain>.01&&!(k.y>.5&&k.y<1.5)) un=mix(un,un*.80+vec3(.60,.66,.72)*uAmb*.16,up*uRain*.8);                                  // ıslak çatı
    if(uLit>0.){ vec4 lb=texture(uLB,su); float nl=max(0.,N.x*(lb.r-lb.g)+N.y*(lb.b-.10*lb.a))*1.5+lb.a*.16; un+=al*vec3(1.,.70,.40)*nl*uLit*(k.y>.5&&k.y<1.5?.25:.95); } }   // sokak lambası ve farlar duvarları yönüne göre aydınlatır
#endif
  if(k.y>1.1&&k.y<1.5&&uRain>.01){ float pn=texture(uNoise,w*.31).r*.6+texture(uNoise,w*.93).g*.4, pud=smoothstep(.50,.68,pn); vec2 rp=(texture(uNoise,w*1.3+uT*.21).rg-.5)*.006*(1.+pud); vec4 rf=texture(uRf,su+rp); vec3 sk=vec3(.66,.72,.78)*uAmb; vec3 rc=mix(sk,rf.a>.01?rf.rgb/rf.a*uHK*uAmb*.8:sk,rf.a); un=mix(un*(1.-.22*uRain),rc,uRain*(.15+.34*pud)); }   // ıslak asfalt ve su birikintileri
  un=heat(grade(un,q0),wpos); col=un*a.a;
  float lm=max(L.r,max(L.g,L.b))+.001, wh=smoothstep(.45,.95,min(L.r,min(L.g,L.b))/lm); L*=mix(vec3(1.),vec3(1.,.80,.47),wh*.9); col*=1.-.75*lm*uLit*k.w; col+=L*uLit*k.w*a.a*c.rgb*(.94+.42*HDRF*lm);   // sıcak pencere ışığı
  o=outp(max(col/a.a,0.),a.a)*c.a; o1=vec4(vel*.5+.5,t==4?.8:t==3||t==2?.25:0.,1.)*a.a*c.a; }`;
const FS_SH = `#version 300 es
precision mediump float; in vec2 v; in vec4 c; in vec4 k; in vec2 wpos; out vec4 o; uniform sampler2D uS0,uVS,uPS,uFX;
void main(){ int t=int(k.x+.5); vec2 s=t==0?texture(uS0,v).rg:t==2?texture(uVS,v).rr*vec2(1.,.55):t==3?texture(uPS,v).rr*vec2(1.,.3):vec2(texture(uFX,v).a,0.); o=vec4(s*c.a,0.,0.); }`;
/* ışık yönü tamponu: lambaların çevresine yön + şiddet yazar */
const FS_LB = `#version 300 es
precision mediump float; in vec2 v; in vec4 c; in vec4 k; in vec2 wpos; out vec4 o;
void main(){ vec2 q=v*2.-1.; float d=dot(q,q); if(d>1.) discard; float f=(1.-d)*(1.-d)*c.a; vec2 n=-q/max(.18,length(q)); o=vec4(max(n.x,0.),max(-n.x,0.),max(-n.y,0.),1.)*f; }`;
/* yansıma tamponu: su ve ıslak yol için ters çevrilmiş nesneler */
const FS_RF = `#version 300 es
precision mediump float; precision mediump sampler2DArray; in vec2 v; in vec4 c; in vec4 k; in vec2 wpos; out vec4 o; uniform sampler2DArray uA; void main(){ o=texture(uA,vec3(v,k.x-10.))*c.a; }`;
/* ------------------------------------------------------------ görüntü sonrası */
const POST = `#version 300 es
precision highp float; layout(location=0) out vec4 o; uniform sampler2D uC,uV,uH,uB0; uniform vec2 uS,uIn; `;
const TON = COMMON.slice(COMMON.indexOf('vec3 tone('), COMMON.indexOf('vec4 outp('));
const FS_TAA = POST + `uniform vec2 uJ, uOff; uniform float uRz, uK, uAl, uSt;   // zamansal birikim: konum tam olarak geri izlenir, komşuluk dışı renk kırpılır
vec3 w_(vec3 c){ return c/(1.+max(c.r,max(c.g,c.b))); } vec3 iw(vec3 c){ return c/max(1e-3,1.-max(c.r,max(c.g,c.b))); }
void main(){ vec2 p=gl_FragCoord.xy, uv=p/uS; vec2 cu=uv+vec2(uJ.x,-uJ.y)/uS; ivec2 ip=ivec2(cu*uIn), mx=ivec2(uIn)-1; vec3 m=vec3(0.),q=vec3(0.),mn=vec3(9.),mxc=vec3(0.),cur=vec3(0.); vec4 vv=vec4(0.); float ws=0.; vec2 fp=cu*uIn;
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ ivec2 t=clamp(ip+ivec2(x,y),ivec2(0),mx); vec3 c=w_(texelFetch(uC,t,0).rgb); m+=c; q+=c*c; mn=min(mn,c); mxc=max(mxc,c); vec2 d=vec2(t)+.5-fp; float w=exp(-2.2*dot(d,d)); cur+=c*w; ws+=w; vec4 e=texelFetch(uV,t,0); if(length(e.xy-.5)>length(vv.xy-.5)||x==0&&y==0&&vv.z==0.) vv.xy=e.xy; vv.z=max(vv.z,e.z*(x==0&&y==0?1.:.6)); }
  cur/=ws; m/=9.; vec3 sg=sqrt(max(q/9.-m*m,0.)); vec2 vl=(vv.xy-.5)*2.; if(dot(vl,vl)<.0002) vl=vec2(0.);
  vec2 sp=vec2(p.x,uS.y-p.y)-uS*.5; vec2 pp=sp*uRz+uOff-vl*24.; vec2 hu=vec2(pp.x+uS.x*.5,uS.y*.5-pp.y)/uS;
  vec3 ex=(mxc-mn)*.30*uSt+.004, lo=max(mn-ex,m-mix(1.35,3.2,uSt)*sg-ex), hi=min(mxc+ex,m+mix(1.35,3.2,uSt)*sg+ex);
  vec2 hp=hu*uS, h0=floor(hp-.5)+.5, f=hp-h0; vec2 a0=f*(-.5+f*(1.-.5*f)), a1=1.+f*f*(-2.5+1.5*f), a2=f*(.5+f*(2.-1.5*f)), a3=f*f*(-.5+.5*f), a12=a1+a2, t0=(h0-1.)/uS, t3=(h0+2.)/uS, t12=(h0+a2/a12)/uS;
  vec4 hs=vec4(texture(uH,vec2(t12.x,t0.y)).rgb,1.)*a12.x*a0.y+vec4(texture(uH,vec2(t0.x,t12.y)).rgb,1.)*a0.x*a12.y+vec4(texture(uH,t12).rgb,1.)*a12.x*a12.y+vec4(texture(uH,vec2(t3.x,t12.y)).rgb,1.)*a3.x*a12.y+vec4(texture(uH,vec2(t12.x,t3.y)).rgb,1.)*a12.x*a3.y;
  vec3 h=clamp(w_(max(hs.rgb/hs.a,0.)),lo,hi); float al=mix(uAl,.42,clamp(vv.z*1.2,0.,1.)); al=max(al,min(.35,length(vl)*4.)); if(uK<.5||hu.x<0.||hu.y<0.||hu.x>1.||hu.y>1.) al=1.;
  o=vec4(iw(mix(h,cur,al)),1.); }`;
const FS_DN = POST + `uniform float uTh; void main(){ vec2 uv=gl_FragCoord.xy/uS, d=.5/uIn*2.; vec3 c=vec3(0.); for(int i=0;i<4;i++){ vec3 q=texture(uC,uv+d*vec2(i&1,i>>1)*1.-d*.5).rgb; if(uTh>0.){ float b=max(q.r,max(q.g,q.b)); q=min(q,vec3(6.)); q*=smoothstep(uTh,uTh+.55,b)/(1.+.25*b); } c+=q; } o=vec4(c*.25,1.); }`;
const FS_UP = POST + `uniform float uTh; void main(){ vec2 uv=gl_FragCoord.xy/uS, d=1./uIn; vec3 c=texture(uC,uv).rgb*4.; for(int i=0;i<4;i++){ float s=i<2?-1.:1., t=(i&1)==0?-1.:1.; c+=texture(uC,uv+d*vec2(s,t)).rgb+texture(uC,uv+(i<2?vec2(d.x*t*1.4,0.):vec2(0.,d.y*t*1.4))).rgb*2.; } o=vec4(c/16.*uTh,1.); }`;
const FS_FIN = POST + `uniform vec2 uCv; uniform float uCz, uBl, uNt, uShp, uMB; ${TON}
float h1(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
void main(){ vec2 uv=gl_FragCoord.xy/uS; vec3 c=texture(uC,uv).rgb; vec2 sp=vec2(gl_FragCoord.x,uS.y-gl_FragCoord.y)-uS*.5;
#if MB
  { vec2 v=vec2(0.); for(int i=0;i<5;i++){ vec2 q=(texture(uV,uv+(i==0?vec2(0.):vec2(i==1?-3.:i==2?3.:0.,i==3?-3.:i==4?3.:0.)/uS)).xy-.5)*2.; if(dot(q,q)>dot(v,v)) v=q; } if(dot(v,v)<.0002) v=vec2(0.);
    vec2 mv=(v*24.+(uCv+sp*uCz))*uMB; float l=length(mv); mv*=min(1.,18./max(l,.001)); if(l>.8){ vec2 st=vec2(mv.x,-mv.y)/uS; float j=h1(gl_FragCoord.xy)-.5; vec3 a=vec3(0.); for(int i=0;i<8;i++) a+=texture(uC,uv+st*((float(i)+.5+j*.9)/8.-.5)).rgb; c=a/8.; }
    else if(uShp>0.){ vec2 d=1./uS; vec3 n=texture(uC,uv+vec2(d.x,0.)).rgb+texture(uC,uv-vec2(d.x,0.)).rgb+texture(uC,uv+vec2(0.,d.y)).rgb+texture(uC,uv-vec2(0.,d.y)).rgb; vec3 e=c-n*.25; c=max(c+clamp(e,-.12,.12)*uShp,0.); } }
#endif
  c+=texture(uB0,uv).rgb*uBl; float l=dot(c,vec3(.25,.64,.11)); c*=mix(vec3(1.),mix(vec3(.965,.99,1.045),vec3(1.025,1.004,.965),smoothstep(.04,.55,l)),.8*(1.-uNt*.6));   // gölgeler hafif serin, ışıklar hafif sıcak
  vec2 g=uv-.5; c*=1.-dot(g,g)*(.22+.18*uNt); c=sqrt(max(tone(c),0.)); o=vec4(c+(h1(gl_FragCoord.xy)-.5)/255.,1.); }`;
function prog(vs, fs, def = {}) { fs = fs.replace('#version 300 es', '#version 300 es\n' + Object.entries({ HDR:0, HDRF:'0.', GBUF:0, MB:0, ...def }).map(([a, b]) => `#define ${a} ${b}`).join('\n'));
  const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
  ['aP', 'aUV', 'aC', 'aK', 'aW', 'aV'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); if (vs === VS_FULL) gl.bindAttribLocation(p, 0, 'p');
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
  const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); } return { p, u };
}
const pSh = prog(VS_SPR, FS_SH), pRf = prog(VS_SPR, FS_RF), pLB = prog(VS_SPR, FS_LB); const PC_ = {}, havaProg = () => (PC_[0] || (PC_[0] = { g:prog(VS_FULL, FS_GROUND), s:prog(VS_SPR, FS_SPR), f:null })).s; let pGround, pSpr, pTAA, pDn, pUp, pFin;
function programs() {
  const d = { HDR:ql ? 1 : 0, HDRF:ql ? '1.' : '0.', GBUF:ql > 1 ? 1 : 0, MB:ql > 1 ? 1 : 0 }, P = PC_[ql] || (PC_[ql] = { g:prog(VS_FULL, FS_GROUND, d), s:prog(VS_SPR, FS_SPR, d), f:ql ? prog(VS_FULL, FS_FIN, d) : null }); pGround = P.g; pSpr = P.s; pFin = P.f;
  if (ql && !pDn) { pDn = prog(VS_FULL, FS_DN); pUp = prog(VS_FULL, FS_UP); } if (ql > 1 && !pTAA) pTAA = prog(VS_FULL, FS_TAA);
}
for (;;) { try { programs(); break; } catch (e) { if (!ql) throw e; console.warn('görüntü kademesi açılamadı', ql, e.message); ql--; } }   // sürücü bir gölgelendiriciyi derleyemezse bir alt kademe
/* ------------------------------------------------------------ dokular */
const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
function tex(src, o = {}) {
  const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!o.pre); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  if (src.data) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, src.w, src.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, src.data); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
  const mip = o.mip !== false; if (mip) gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mip ? gl.LINEAR_MIPMAP_LINEAR : o.near ? gl.NEAREST : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, o.near ? gl.NEAREST : gl.LINEAR);
  const wr = o.rep ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wr); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wr);
  if (aniso && o.rep) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4); return t;
}
function texArr(L, pre) {   // atlas sayfaları tek dizi dokuda
  const t = gl.createTexture(), w = L[0].width, h = L[0].height, lev = Math.floor(Math.log2(w)) + 1; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!pre); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
  gl.texStorage3D(gl.TEXTURE_2D_ARRAY, lev, gl.RGBA8, w, h, L.length); L.forEach((im, i) => gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, w, h, 1, gl.RGBA, gl.UNSIGNED_BYTE, im)); gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v); t.arr = true; return t;
}
const sakin = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)');   // telefonda "hareketi azalt" açıksa bulanıklık yok
const blankA = (() => { const c = document.createElement('canvas'); c.width = c.height = 1; return texArr([c]); })();
const blank = tex({ data:new Uint8Array(4), w:1, h:1 }, { mip:false });
function noiseTex() {
  const N = 256, out = new Uint8Array(N * N * 4); let sd = 7; const rnd = () => (sd = Math.imul(sd, 48271) % 2147483647, (sd & 0x7fffffff) / 2147483647);
  for (let ch = 0; ch < 4; ch++) {
    const acc = new Float32Array(N * N); let amp = 1, tot = 0;
    for (let f = 8; f <= 128; f *= 2) { const g = new Float32Array(f * f).map(rnd); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const fx = x / N * f, fy = y / N * f, x0 = fx | 0, y0 = fy | 0; let tx = fx - x0, ty = fy - y0; tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty); const x1 = (x0 + 1) % f, y1 = (y0 + 1) % f; acc[y * N + x] += amp * lerp(lerp(g[y0 * f + x0], g[y0 * f + x1], tx), lerp(g[y1 * f + x0], g[y1 * f + x1], tx), ty); } tot += amp; amp *= .55; }
    let mn = 9, mx = -9; for (const v of acc) { if (v < mn) mn = v; if (v > mx) mx = v; } for (let i = 0; i < N * N; i++) out[i * 4 + ch] = (acc[i] - mn) / (mx - mn) * 255;
  }
  return tex({ data:out, w:N, h:N }, { rep:true });
}
const tNoise = noiseTex();
/* efekt atlası (512²): 0 duman, 1 parıltı, 2 pervane, 3 far, 4.. kuş, damla, kar */
const FX = { smoke:[0, 0, 128, 128], glow:[128, 0, 128, 128], beam:[256, 0, 128, 64], rotor:[0, 128, 256, 256], bird0:[256, 128, 48, 32], bird1:[304, 128, 48, 32], bird2:[352, 128, 48, 32], rain:[256, 176, 8, 64], flake:[272, 176, 24, 24], dot:[304, 176, 64, 64], leaf:[384, 176, 24, 24], kite:[256, 256, 128, 128], sail:[384, 256, 64, 64], fire:[384, 64, 64, 64], petal:[416, 176, 24, 24], flag:[4, 392, 180, 118] };
const tFX = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d'); let g; const rg = (cx, cy, r, st) => { g = x.createRadialGradient(cx, cy, 0, cx, cy, r); st.forEach(s => g.addColorStop(...s)); x.fillStyle = g; };
  { const q = document.createElement('canvas'); q.width = q.height = 128; const y = q.getContext('2d'), B = []; for (let i = 0; i < 26; i++) { const a = i * 2.4, r = 6.6 * Math.sqrt(i); B.push([64 + Math.cos(a) * r, 64 + Math.sin(a) * r * .92, 21 - i * .32]); }   // pamuk gibi topaklar: üstü aydınlık, altı gölgeli
    B.sort((a, b) => a[1] - b[1]); for (const [bx, by, R] of B) { const g2 = y.createRadialGradient(bx - R * .25, by - R * .35, R * .1, bx, by, R), k = 1 - .13 * clamp((by - 30) / 70, 0, 1), v = f => Math.round(255 * k * f); g2.addColorStop(0, `rgba(${v(1)},${v(1)},${v(1)},.62)`); g2.addColorStop(.55, `rgba(${v(.965)},${v(.97)},${v(.985)},.40)`); g2.addColorStop(1, `rgba(${v(.93)},${v(.94)},${v(.965)},0)`); y.fillStyle = g2; y.fillRect(0, 0, 128, 128); } x.drawImage(q, 0, 0); }
  rg(192, 64, 62, [[0, 'rgba(255,255,255,1)'], [.12, 'rgba(255,255,255,.62)'], [.4, 'rgba(255,255,255,.16)'], [1, 'rgba(255,255,255,0)']]); x.fillRect(128, 0, 128, 128);
  { const im = x.createImageData(128, 64); for (let j = 0; j < 64; j++) for (let i = 0; i < 128; i++) { const u = i / 128, v = (j - 32) / 32, w = .16 + u * .8, e = Math.exp(-(v / w) * (v / w) * 2.4) * Math.pow(1 - u, 1.5) * smooth(0, .05, u); im.data.set([255, 255, 255, e * 235], (j * 128 + i) * 4); } x.putImageData(im, 256, 0); }
  x.save(); x.translate(128, 256); for (let i = 0; i < 3; i++) { x.rotate(Math.PI * 2 / 3); const q = x.createLinearGradient(-7, 0, 8, 0); q.addColorStop(0, '#ffffff'); q.addColorStop(1, '#c3ccd6'); x.fillStyle = q; x.beginPath(); x.moveTo(-3, 0); x.bezierCurveTo(-10, -24, -5, -70, -1.4, -122); x.lineTo(1.6, -122); x.bezierCurveTo(4, -70, 6, -24, 4, 0); x.fill(); } x.fillStyle = '#e9edf1'; x.beginPath(); x.arc(0, 0, 8, 0, 7); x.fill(); x.fillStyle = '#b4bdc7'; x.beginPath(); x.arc(1.5, 1.5, 4, 0, 7); x.fill(); x.restore();
  [[-9, 0], [0, 0], [8, 0]].forEach(([up], i) => { const ox = 256 + i * 48 + 24, oy = 144; x.strokeStyle = '#f4f6f8'; x.lineWidth = 4; x.lineCap = 'round'; x.beginPath(); x.moveTo(ox - 19, oy + up); x.quadraticCurveTo(ox - 9, oy - 5 + up * .4, ox, oy); x.quadraticCurveTo(ox + 9, oy - 5 + up * .4, ox + 19, oy + up); x.stroke(); x.strokeStyle = '#59616b'; x.lineWidth = 3; for (const s of [-1, 1]) { x.beginPath(); x.moveTo(ox + s * 15, oy + up * .8); x.lineTo(ox + s * 19, oy + up); x.stroke(); } x.fillStyle = '#fff'; x.beginPath(); x.ellipse(ox, oy + 1, 4, 5, 0, 0, 7); x.fill(); });
  g = x.createLinearGradient(0, 176, 0, 240); g.addColorStop(0, 'rgba(225,236,248,0)'); g.addColorStop(1, 'rgba(225,236,248,.85)'); x.fillStyle = g; x.fillRect(258.5, 176, 3, 64);
  rg(284, 188, 11, [[0, 'rgba(255,255,255,1)'], [.45, 'rgba(255,255,255,.85)'], [1, 'rgba(255,255,255,0)']]); x.fillRect(272, 176, 24, 24);
  rg(336, 208, 31, [[0, 'rgba(255,255,255,1)'], [.55, 'rgba(255,255,255,.75)'], [1, 'rgba(255,255,255,0)']]); x.fillRect(304, 176, 64, 64);
  x.fillStyle = '#d98a2c'; x.beginPath(); x.ellipse(396, 188, 9, 4.5, .6, 0, 7); x.fill(); x.strokeStyle = '#9c5a1c'; x.lineWidth = 1; x.beginPath(); x.moveTo(389, 183); x.lineTo(403, 193); x.stroke();
  x.fillStyle = '#ffd9e4'; x.beginPath(); x.ellipse(428, 188, 6, 4, .5, 0, 7); x.fill();
  // uçurtma
  x.save(); x.translate(320, 300); x.rotate(.35); const kc = ['#e23b34', '#ffcf3a', '#2f86d0', '#f4f1e8']; [[0, -34], [24, 0], [0, 36], [-24, 0]].forEach((p, i, A) => { const q = A[(i + 1) % 4]; x.fillStyle = kc[i]; x.beginPath(); x.moveTo(0, 0); x.lineTo(...p); x.lineTo(...q); x.fill(); }); x.strokeStyle = '#e23b34'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(0, 36); x.bezierCurveTo(14, 46, -12, 54, 4, 70); x.stroke(); x.restore();
  for (let i = 0; i < 7; i++) { rg(416 + Math.sin(i * 2) * 5, 118 - i * 7, 18 - i * 2, [[0, `rgba(255,${120 + i * 20},40,.8)`], [1, 'rgba(255,90,20,0)']]); x.fillRect(384, 64, 64, 64); }
  { const [X, Y, w, h] = [4, 392, 180, 118]; x.fillStyle = '#d8101c'; x.fillRect(X, Y, w, h); x.fillStyle = '#fff'; x.beginPath(); x.arc(X + .5 * h, Y + h / 2, h * .25, 0, 7); x.fill(); x.fillStyle = '#d8101c'; x.beginPath(); x.arc(X + .5625 * h, Y + h / 2, h * .2, 0, 7); x.fill();
    x.fillStyle = '#fff'; x.beginPath(); for (let i = 0; i < 10; i++) { const a = Math.PI + i * Math.PI / 5, q = h * (i % 2 ? .0478 : .125), cx = X + .8208 * h, cy = Y + h / 2; x[i ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * q, cy + Math.sin(a) * q); } x.fill(); }
  return tex(c, { pre:true });
})();
const T = { A:blankA, B:blankA, L:blankA, V:blank, VL:blank, VS:blank, P:blank, PL:blank, PS:blank, S0:blank, SPL:blank, grass:blank, N:blankA };
let AT = null, seasonNow = null, seasonNext = null, mixK = 0, ready = false;
const img = u => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().catch(() => {}) : Promise.resolve()).then(() => ok(i)); i.onerror = () => no(new Error('resim: ' + u)); i.src = u; });
const base = opt.base || 'sehir/', SN = { spring:'ilkbahar', summer:'yaz', autumn:'sonbahar', winter:'kis' };
const cache = {};
/* mevsim sayfaları ekran kartına kare kare gider: geçişte oyun takılmaz */
const kare = () => new Promise(r => document.hidden ? setTimeout(r, 0) : requestAnimationFrame(() => r()));
async function texArrYavas(L, pre) {
  const t = gl.createTexture(), w = L[0].width, h = L[0].height, P = 512, on = () => { gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D_ARRAY, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!pre); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); };
  on(); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.floor(Math.log2(w)) + 1, gl.RGBA8, w, h, L.length);
  const cv = document.createElement('canvas'); cv.width = w; cv.height = P; const cx = cv.getContext('2d', { willReadFrequently:true });
  for (let i = 0; i < L.length; i++) for (let y = 0; y < h; y += P) { cx.clearRect(0, 0, w, P); cx.drawImage(L[i], 0, -y); on(); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, y, i, w, Math.min(P, h - y), 1, gl.RGBA, gl.UNSIGNED_BYTE, cv); await kare(); }
  on(); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D_ARRAY, k, v); t.arr = true; return t;
}
const loadSeason = s => cache[s] || (cache[s] = Promise.all(Array.from({ length:AT.pages }, (_, i) => img(`${base}${SN[s]}-${i}.webp`))).then(a => ready && !opt.capture ? texArrYavas(a, true) : texArr(a, true)).catch(e => { delete cache[s]; throw e; }));
const freeSeason = keep => { for (const s of Object.keys(cache)) if (!keep.includes(s)) { const p = cache[s]; delete cache[s]; p.then(t => gl.deleteTexture(t)).catch(() => {}); } };
/* ------------------------------------------------------------ durum */
let st = { grid:[], lvl:{}, size:8, season:'spring', night:0, tool:null, tier:0, off:new Set(), disc:new Set(), score:null, poll:null, pop:0, city:false, weather:'', crisis:[], happy:60 };
const cam = { x:0, y:4, T:80, vx:0, vy:0 }; let W = 1, H = 1, dpr = 1, time = 0, night = 0, rainK = 0, snowK = 0, gridK = 0, pollK = 0, hover = -1, dirty = true, quality = 1;
const seaW = { spring:0, summer:0, autumn:0, winter:0 };
let statics = [], grounds = [], roads = new Map(), cars = [], peds = [], anims = new Map(), runs = [], smokes = [], rotors = [], flags = [], lampsN = 0, junk = [];
const rk = (x, y) => (x + 64) * 256 + y + 64;
const M = () => AT.m;
const scr = (wx, wy, z = 0) => [((wx - wy) * .5 - cam.x) * cam.T * dpr + W / 2, ((wx + wy) * .25 - z * ZH - cam.y) * cam.T * dpr + H / 2];
const toWorld = (sx, sy) => { const qx = (sx * dpr - W / 2) / (cam.T * dpr) + cam.x, qy = (sy * dpr - H / 2) / (cam.T * dpr) + cam.y; return [qx + 2 * qy, 2 * qy - qx]; };
const VAR = { house:4, apartment:3, residence:5, park:3, finance:3, techpark:2 };
const variant = (t, i) => { const V = VAR[t] || 1, x = i % G, y = (i / G) | 0; return V > 1 ? (x + y * 2 + Math.floor(hash(x >> 2, y >> 2, 3) * V)) % V : 0; };   // yan yana aynı görünüş gelmesin
/* köprünün kamburu: araçlar da onunla yükselir */
const BRY = -3.5, bridgeZ = (x, y) => { const d = Math.abs(y - BRY); return Math.abs(x - HWX - .5) < .5 && d < 1.25 ? .105 * (1 + Math.cos(Math.PI * d / 1.25)) : 0; };
const LV = new Set(['house', 'apartment', 'residence', 'market', 'factory', 'power', 'mall', 'wind', 'techpark', 'finance']);
const nameOf = (t, i, lv) => `${t}_${variant(t, i)}_${LV.has(t) ? lv : 1}`;

/* çevre + şehir yerleşimini kur */
function rebuild() {
  dirty = false; statics = []; grounds = []; smokes = []; rotors = []; flags = []; roads = new Map(); junk = [];
  const sz = st.size, R = 15, at = (x, y) => x >= 0 && y >= 0 && x < sz && y < sz ? st.grid[y * G + x] : null, city = st.city;
  const isR = (x, y) => at(x, y) === 'road';
  for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) if (isR(x, y)) roads.set(rk(x, y), { x, y, m:(isR(x, y - 1) ? 1 : 0) | (isR(x + 1, y) ? 2 : 0) | (isR(x, y + 1) ? 4 : 0) | (isR(x - 1, y) ? 8 : 0), c:city });
  // çevre yolu ve şehre bağlantılar
  for (let y = -R - 6; y < sz + R; y++) roads.set(rk(HWX, y), { x:HWX, y, m:5, c:false, hw:true });
  for (let y = 0; y < sz; y++) if (isR(0, y) && !(isR(0, y - 1) && isR(0, y + 1) && !isR(1, y))) { const v = roads.get(rk(0, y)); if (!(isR(0, y - 1) || isR(0, y + 1)) || isR(1, y)) { if (roads.has(rk(-1, y - 1))) continue; v.m |= 8; roads.set(rk(-1, y), { x:-1, y, m:10, c:false, link:true }); roads.get(rk(HWX, y)).m |= 2; } }
  const S_ = (n, wx, wy, o = {}) => { const m = M()[n]; if (!m) return; statics.push({ m, n, x:wx, y:wy, k:wx + wy + (o.dk || 0), s:o.s || 1, a:o.a || 1, sw:o.sw || 0, ph:o.ph || 0, tint:o.tint || 1, i:o.i ?? -1, off:o.off ? 1 : 0, lit:o.lit ?? 1, tall:o.tall || 0, fade:o.fade || 0, flat:0, tr:o.tr || 0, low:/^(d_ot|d_cicek|d_tas)$/.test(n) ? 1 : 0, rv:wy < 0 && Math.abs(wy - riverC(wx)) < riverW(wx) + 1.1 && !/^kopru/.test(n) ? 1 : 0 }); };
  const G_ = (n, wx, wy, o = {}) => { const m = M()[n]; if (m && (m.g || m.i)) grounds.push({ m, n, tint:o.tint || 1, x:wx, y:wy, k:wx + wy, i:o.i ?? -1, off:o.off ? 1 : 0, lit:o.lit ?? 1 }); };
  const tr = (n, wx, wy, h, o = {}) => S_('d_' + n, wx, wy, { s:(.86 + h * .3) * (o.s || 1), sw:o.sw ?? 1, ph:h * 40, tint:.92 + ((h * 7.3) % 1) * .16, fade:o.fade || 0, tr:1 });
  for (const r of roads.values()) {
    if (!(r.hw && Math.abs(r.y + .5 - BRY) < 1.4)) G_(`yol${r.c ? 1 : 0}_${r.m}`, r.x + .5, r.y + .5);
    const h = hash(r.x, r.y, 9), str = r.m === 5 || r.m === 10;
    if (r.c && str) { const odd = (r.x + r.y) % 2 === 0; if (odd) { const s = h < .5 ? 1 : -1; if (r.m === 10) S_(s > 0 ? 'p_lamba1' : 'p_lamba0', r.x + .5, r.y + .5 + s * .325, { lamp:1 }); else S_(s > 0 ? 'p_lamba3' : 'p_lamba2', r.x + .5 + s * .325, r.y + .5, {}); }
      else if (h > .35) { const s = hash(r.x, r.y, 4) < .5 ? 1 : -1; const [a, b] = r.m === 10 ? [r.x + .5, r.y + .5 + s * .42] : [r.x + .5 + s * .42, r.y + .5]; tr('cadde', a, b, h, { s:.74, sw:.7 }); } }
    else if (!r.c && str && r.y % 2 === 0 && r.hw && Math.abs(r.y + .5 - riverC(r.x)) > 1.5) S_('p_direk', r.x + .02, r.y + .5, {});
    else if (!r.c && !r.hw && str && h < .3) { const [a, b] = r.m === 10 ? [r.x + .5, r.y + .82] : [r.x + .18, r.y + .5]; tr('kavak2', a, b, h, { s:.7 }); }
    if (r.m === 1 || r.m === 2 || r.m === 4 || r.m === 8 ? 0 : 0) junk.push(r);
  }
  // şehir
  for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) {
    const i = y * G + x, t = at(x, y), cx = x + .5, cy = y + .5, h = hash(x, y, 1);
    if (t === 'road') continue;
    if (t) {
      const lv = st.lvl[i] || 1, n = nameOf(t, i, lv), m = M()[n]; if (!m) continue; const off = st.off.has(i), an = anims.get(i);
      if (an && an.scaf) { G_('p_insaat', cx, cy); S_('p_insaat', cx, cy, { i }); continue; }
      G_(n, cx, cy, { i, off, lit:off ? 0 : 1 }); S_(n, cx, cy, { i, off, lit:off ? 0 : 1, tall:m.o ? -m.o[1] / PX : 0 });
      if (m.c && !off) for (const c of m.c) smokes.push({ x:cx + c[1], y:cy + c[0], z:c[2], k:cx + cy + .3, big:t === 'power' && c[2] < .52 && lv > 1 ? 1.75 : t === 'geo' ? 1.3 : 1, w:t === 'factory' ? 0 : 1, ph:h * 9 });
      if (m.h) for (const c of m.h) rotors.push({ x:cx + c[1], y:cy + c[0], z:c[2], k:cx + cy + .02, ph:h * 6 + c[2] * 9, off });
      if (m.f) for (const c of m.f) flags.push({ x:cx + c[1], y:cy + c[0], z:c[2], w:c[3], k:cx + cy + c[0] + c[1] + .02, ph:h * 6, off });
      if (t === 'house' && !off && h < .8) smokes.push({ x:cx - .1, y:cy - .17, z:.42 + (lv - 1) * .15, k:cx + cy + .3, big:.42, w:1, ph:h * 9, winter:1 });
      continue;
    }
    if (h < .16) tr(['mese', 'meyve', 'cinar', 'cam2'][Math.floor(hash(x, y, 5) * 4)], cx + (hash(x, y, 6) - .5) * .4, cy + (hash(x, y, 7) - .5) * .4, h * 6, { fade:1 });
    else if (h < .26) { tr('meyve2', cx - .22, cy + .1, hash(x, y, 6), { fade:1 }); tr(h < .21 ? 'mese' : 'kavak2', cx + .2, cy - .15, hash(x, y, 7), { fade:1, s:.85 }); }
    else if (h < .36) tr('cali', cx + (hash(x, y, 6) - .5) * .5, cy + (hash(x, y, 7) - .5) * .5, h, { sw:.4, fade:1 });
    else if (h < .42) S_('d_tas', cx + (hash(x, y, 6) - .5) * .6, cy + (hash(x, y, 7) - .5) * .6, { fade:1 });
    for (let q = 0; q < 2; q++) if (hash(x, y, 20 + q) < .55) S_(hash(x, y, 30 + q) < .4 ? 'd_cicek' : 'd_ot', x + .12 + hash(x, y, 40 + q) * .76, y + .12 + hash(x, y, 50 + q) * .76, { fade:1, sw:.3, ph:q * 3 + x });
  }
  // çevre
  const FT = ['bugday', 'aycicegi', 'sebze', 'nadas', 'zeytin', 'bugday'];
  for (let y = -R; y < sz + R; y++) for (let x = -R; x < sz + R; x++) {
    if (x >= 0 && y >= 0 && x < sz && y < sz) continue; if (roads.has(rk(x, y))) continue;
    const cx = x + .5, cy = y + .5, h = hash(x, y, 2), dr = Math.abs(cy - riverC(cx)) - riverW(cx); const jx = (hash(x, y, 11) - .5) * .6, jy = (hash(x, y, 12) - .5) * .6;
    if (dr < 1.05 && y < 0) {      // dere kenarı
      const side = cy > riverC(cx) ? 1 : -1, by = riverC(cx + jx) + side * (riverW(cx + jx) + .06 + h * .1); if (Math.abs(cx - HWX - .5) < 1.1) continue;
      if (Math.abs(by - cy) < .9 && dr > -.8) { if (h < .42) { const n = 2 + Math.floor(hash(x, y, 61) * 4); for (let q = 0; q < n; q++) { const bx = cx + jx + (hash(x, y, 62 + q) - .5) * .7; S_('d_saz', bx, riverC(bx) + side * (riverW(bx) + (hash(x, y, 72 + q) - .5) * .16), { sw:.8, ph:h * 20 + q, s:.7 + hash(x, y, 82 + q) * .45 }); } } else if (h < .62) S_('d_tas', cx + jx, by - side * .08); if (dr > .55 && h > .55) tr(h > .8 ? 'kavak' : 'mese', cx + jx, cy + side * .15, h, {}); }
      continue; }
    if (x === -1 || (x === HWX - 1)) { if (h < .3) tr(h < .15 ? 'cali' : 'meyve', cx + jx * .5 + (x === -1 ? .15 : -.15), cy + jy, h, {}); else if (h < .6) S_('d_ot', cx + jx * .5, cy + jy); continue; }
    if (y < 0 || x < 0) {          // orman ve yayla
      const f = hash(x >> 2, y >> 2, 8) * .6 + h * .4 + (Math.max(-x - 3, -y - 5, 0)) * .035;
      if (y >= -2 && x >= 0) { if (h < .28) tr(['meyve', 'cali', 'mese'][Math.floor(h * 10.7)], cx + jx, cy + jy * .4, h * 3, { s:.85 }); else if (h < .7) S_('d_ot', cx + jx, cy + jy); continue; }
      const nT = f > .62 ? 3 : f > .45 ? 2 : f > .34 ? 1 : 0; const kinds = hash(x >> 3, y >> 3, 14) < .5 ? ['cam', 'cam2', 'cam', 'mese'] : ['mese', 'cinar', 'cam2', 'kavak2'];
      for (let q = 0; q < nT; q++) { const a = hash(x, y, 60 + q), b = hash(x, y, 70 + q); tr(kinds[Math.floor(hash(x, y, 80 + q) * 4)], x + .12 + a * .76, y + (q + .15 + b * .7) / nT, a, {}); }
      if (!nT) { if (h < .04) S_('p_koyevi', cx, cy); else { S_('d_ot', cx + jx, cy + jy); if (h < .4) S_('d_cicek', cx - jx, cy + jy); if (h > .9) S_('d_tas', cx, cy); } }
      continue; }
    // tarlalar: 3x3 parseller, aralarında otlu ve ağaçlı sınırlar
    const mod = (v, n) => ((v % n) + n) % n, lx = mod(x - sz - 1, 4), ly = mod(y - sz - 1, 4), px = x - lx, py = y - ly, inCity = px < sz + 1 && py < sz + 1, fh = inCity ? .9 + hash(px, py, 15) * .1 : hash(px, py, 15);
    if (fh < .74) { const f = 'tarla_' + FT[Math.floor(hash(px, py, 16) * 6)]; if (ly === 3 || lx === 3) { if (h < .35) tr(h < .2 ? 'kavak' : 'cali', cx, cy + .2, h * 3, { s:.8 }); else S_('d_ot', cx + jx, cy + jy); } else { G_(f, cx, cy); S_(f, cx, cy, { sw:.25, ph:x * .7 + y * .4 }); if (f === 'tarla_nadas' && h < .3) S_(h < .13 ? 'd_balya' : 'd_balya2', cx + jx * .5, cy + jy * .5);
      for (const [on, ex, ey, vx, vy] of [[lx === 0, x, cy, 0, 1], [lx === 2, x + 1, cy, 0, 1], [ly === 0, cx, y, 1, 0], [ly === 2, cx, y + 1, 1, 0]]) if (on) for (let q = 0; q < 3; q++) { const e = (q + .5) / 3 - .5 + (hash(x, y, 90 + q) - .5) * .25, n = (hash(x, y, 95 + q) - .5) * .12; S_(hash(x, y, 99 + q) < .10 ? 'd_cali' : 'd_ot', ex + vx * e + vy * n, ey + vy * e + vx * n, { s:.75, sw:.3 }); } } }
    else if (fh < .80 && lx === 1 && ly === 1) { S_('p_koyevi', cx, cy); smokes.push({ x:cx - .05 + .02, y:cy - .05, z:.36, k:cx + cy + .3, big:.42, w:1, ph:h * 9, winter:1 }); }
    else { if (h < .30) tr(['mese', 'cinar', 'kavak', 'cam2', 'meyve'][Math.floor(h * 16.6)], cx + jx, cy + jy, h * 3, { s:x - sz < 2 && y - sz < 2 ? .75 : 1 }); else { S_('d_ot', cx + jx, cy + jy); if (h > .8) S_('d_cicek', cx - jx, cy - jy); if (h < .36) S_('d_tas', cx, cy); } }
  }
  S_('kopru', HWX + .5, BRY, { dk:-1.7 }); S_('kopruon', HWX + .5, BRY, { dk:1.6 });
  S_('p_kayik', 3.4, riverC(3.4) + .25, { sw:-1 });
  statics.sort((a, b) => a.k - b.k); grounds.sort((a, b) => a.k - b.k);
  uploadGrid(); buildRuns(); trimAgents();
}
/* küçük veri dokusu: bakım / kirlilik / öneri kodu */
const gridData = new Uint8Array(64 * 64 * 4); const tGrid = tex({ data:gridData, w:64, h:64 }, { mip:false });
function uploadGrid() {
  gridData.fill(0); const sz = st.size;
  for (let y = 0; y < sz; y++) for (let x = 0; x < sz; x++) { const i = y * G + x, o = ((y + 24) * 64 + x + 24) * 4; gridData[o] = st.grid[i] ? 255 : 0; gridData[o + 1] = st.poll ? clamp(st.poll[i] / 4, 0, 1) * 255 : 0; gridData[o + 2] = st.score ? st.score[i] || 0 : 0; }
  gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, tGrid); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 64, 64, gl.RGBA, gl.UNSIGNED_BYTE, gridData);
}
/* ------------------------------------------------------------ trafik */
const DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0], BIT = [1, 2, 4, 8];
const VEH = ['taxi', 'kirmizi', 'beyaz', 'mavi', 'gri', 'yesil', 'dolmus', 'dolmus2', 'bus', 'truck', 'pickup', 'tractor', 'ambulance'];
const HL = [.093, .093, .093, .093, .08, .08, .115, .115, .18, .15, .10, .09, .11];
const MIX = [[1, 2, 3, 4, 5, 6, 10, 10, 11, 11, 11], [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11], [0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 2, 4], [0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 8, 9, 12, 2, 4]];
const rnd = Math.random;
function nextDir(r, din) { const o = []; for (let d = 0; d < 4; d++) if (r.m & BIT[d] && d !== (din + 2) % 4 && roads.has(rk(r.x + DX[d], r.y + DY[d]))) o.push(d, ...(r.hw && d !== din ? [d, d] : [])); return o.length ? o[Math.floor(rnd() * o.length)] : (din + 2) % 4; }
function setPath(c) {   // karo içi eğri
  const r = c.r, cx = r.x + .5, cy = r.y + .5, o0 = c.o ?? (r.c ? .135 : .1), o1 = r.c ? .135 : .1; const di = c.di, dd = c.dd; const rx = d => -DY[d], ry = d => DX[d];
  const nr = roads.get(rk(r.x + DX[dd], r.y + DY[dd])), o2 = nr && !nr.c ? Math.min(o1, .1) : o1; c.o = o2;
  const p0 = [cx - DX[di] * .5 + rx(di) * o0, cy - DY[di] * .5 + ry(di) * o0], p3 = [cx + DX[dd] * .5 + rx(dd) * o2, cy + DY[dd] * .5 + ry(dd) * o2];
  if (di === dd) c.P = [p0, [lerp(p0[0], p3[0], .33), lerp(p0[1], p3[1], .33)], [lerp(p0[0], p3[0], .67), lerp(p0[1], p3[1], .67)], p3];
  else if ((di + 2) % 4 === dd) { const q = .78; c.P = [p0, [p0[0] + DX[di] * q, p0[1] + DY[di] * q], [p3[0] + DX[di] * q, p3[1] + DY[di] * q], p3]; }
  else { const m = [cx + rx(di) * o0 + rx(dd) * o2, cy + ry(di) * o0 + ry(dd) * o2], b = .6; c.P = [p0, [lerp(p0[0], m[0], b), lerp(p0[1], m[1], b)], [lerp(p3[0], m[0], b), lerp(p3[1], m[1], b)], p3]; }
  let L = 0, a = p0; for (let i = 1; i <= 8; i++) { const b = bez(c.P, i / 8); L += Math.hypot(b[0] - a[0], b[1] - a[1]); a = b; } c.L = L; c.turn = di !== dd;
}
const bez = (P, t) => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * P[0][0] + b * P[1][0] + c * P[2][0] + d * P[3][0], a * P[0][1] + b * P[1][1] + c * P[2][1] + d * P[3][1]]; };
const bezD = (P, t) => { const u = 1 - t, a = 3 * u * u, b = 6 * u * t, c = 3 * t * t; return [a * (P[1][0] - P[0][0]) + b * (P[2][0] - P[1][0]) + c * (P[3][0] - P[2][0]), a * (P[1][1] - P[0][1]) + b * (P[2][1] - P[1][1]) + c * (P[3][1] - P[2][1])]; };
function wantCars() { const n = [...roads.values()].filter(r => !r.hw).length; return n < 2 ? 3 : Math.round(clamp(3 + st.pop / 45, 3, 44) < n * .55 + 3 ? clamp(3 + st.pop / 45, 3, 44) : n * .55 + 3); }
function place(c) { const p = bez(c.P, c.s), d = bezD(c.P, c.s); c.x = p[0]; c.y = p[1]; const a = Math.atan2(d[1], d[0]); c.hx = Math.cos(a); c.hy = Math.sin(a); }
function spawnCar(first) {
  const L = [...roads.values()]; let r, di;
  if (first && rnd() < .75) { const cc = L.filter(q => !q.hw); r = cc.length ? cc[Math.floor(rnd() * cc.length)] : L[Math.floor(rnd() * L.length)]; const ds = [0, 1, 2, 3].filter(d => r.m & BIT[d]); if (!ds.length) return; di = (ds[Math.floor(rnd() * ds.length)] + 2) % 4; }
  else { const hw = L.filter(q => q.hw).sort((a, b) => a.y - b.y), top = rnd() < .5; r = top ? hw[0] : hw[hw.length - 1]; di = top ? 2 : 0; }
  const mx = MIX[clamp(st.tier, 0, 3)]; const c = { t:mx[Math.floor(rnd() * mx.length)], r, di, dd:0, s:first ? rnd() * .8 : 0, v:0, wait:0, sp:.30 + rnd() * .12, a:0 }; if (c.t === 11) c.sp = .2; if (c.t === 8 || c.t === 9) c.sp = .27;
  if (c.t === 8 && !st.city) c.t = 6;
  c.dd = nextDir(r, di); setPath(c); place(c); for (const b of cars) if (Math.hypot(b.x - c.x, b.y - c.y) < .45) return; cars.push(c);
}
function trimAgents() {
  cars = cars.filter(c => { const r = roads.get(rk(c.r.x, c.r.y)); if (!r) return false; if (!(r.m & BIT[c.dd]) && !((c.di + 2) % 4 === c.dd)) { c.r = r; c.dd = nextDir(r, c.di); const ko = c.o; c.o = undefined; setPath(c); } c.r = r; return true; });
  peds = peds.filter(p => runs.some(q => q.key === p.run.key && (p.run = q)));
}
function stepCars(dt) {
  const want = wantCars(); if (cars.length < want && rnd() < dt * 1.2) spawnCar(false); 
  const occ = new Map(); for (const c of cars) { const n = bits(c.r.m); if (n > 2) { const k = rk(c.r.x, c.r.y); (occ.get(k) || occ.set(k, []).get(k)).push(c); } }
  for (const c of cars) {
    let tv = c.sp * (c.turn ? (((c.di + 2) % 4 === c.dd) ? .38 : .62) : 1); const hl = HL[c.t]; let gap = 9;
    for (const b of cars) { if (b === c) continue;
      if (b.dd === c.dd && b.r !== c.r ? b.r.x === c.r.x + DX[c.dd] && b.r.y === c.r.y + DY[c.dd] && b.s < .5 && b.di === c.dd : b.r === c.r && b.dd === c.dd && b.di !== c.di) {   // aynı çıkışa birleşenler sıraya girer
        const d = b.r === c.r ? (1 - c.s) * c.L - (1 - b.s) * b.L : (1 - c.s) * c.L + b.s * b.L; if (d > 0 || (d === 0 && b.t < c.t)) gap = Math.min(gap, d - hl - HL[b.t]); if (b.r === c.r) continue; }
      const dx = b.x - c.x, dy = b.y - c.y, f = dx * c.hx + dy * c.hy; if (f <= 0 || f > .95) continue; const l = Math.abs(-dx * c.hy + dy * c.hx); if (l > .085) continue; if (b.hx * c.hx + b.hy * c.hy < -.3) continue; gap = Math.min(gap, f - hl - HL[b.t]); }
    if (gap < .3) tv = Math.min(tv, Math.max(0, (gap - .05) * 1.6));
    const nx = roads.get(rk(c.r.x + DX[c.dd], c.r.y + DY[c.dd])), left = (1 - c.s) * c.L - hl;   // kavşakta yol ver
    if (nx && bits(nx.m) > 2 && bits(c.r.m) <= 2 && left < .16) { const q = occ.get(rk(nx.x, nx.y)); const block = q && q.some(b => b !== c && !(b.di === c.dd && !b.turn && b.s > .35)); if (block && c.wait < 3.5) { tv = Math.min(tv, Math.max(0, (left - .015) * 2.2)); } else if (left < .05) { const k = rk(nx.x, nx.y); (occ.get(k) || occ.set(k, []).get(k)).push(c); } }
    if (tv < .02) c.wait += dt; else if (c.wait > 0) c.wait = Math.max(0, c.wait - dt * .6);
    if (c.wait > 6) { tv = c.sp * .5; if (c.wait > 8) c.wait = 0; }
    c.v += clamp(tv - c.v, -dt * 1.1, dt * .32); c.s += Math.max(0, c.v) * dt / c.L;
    if (c.s >= 1) {
      const n = nx; if (!n) { c.dead = 1; continue; } const rest = (c.s - 1) * c.L; c.r = n; c.di = c.dd; c.dd = nextDir(n, c.di); if (n.hw && c.dd === (c.di + 2) % 4) { c.dead = 1; continue; } setPath(c); c.s = rest / c.L; }
    place(c);
  }
  cars = cars.filter(c => !c.dead); if (cars.length > want + 3) { const k = cars.findIndex(c => c.r.hw && Math.abs(c.r.y - st.size / 2) > st.size / 2 + 9); if (k >= 0) cars.splice(k, 1); }
}
const bits = m => (m & 1) + (m >> 1 & 1) + (m >> 2 & 1) + (m >> 3 & 1);
/* yayalar: düz kaldırım boyunca yürür, uçta durup döner */
function buildRuns() {
  runs = []; const seen = new Set(), sz = st.size;
  for (const r of roads.values()) { if (r.hw || r.link) continue; for (const [m, dx, dy] of [[10, 1, 0], [5, 0, 1]]) { if (r.m !== m) continue; const p = roads.get(rk(r.x - dx, r.y - dy)); if (p && p.m === m && !p.link) continue; let n = 1; while (true) { const q = roads.get(rk(r.x + dx * n, r.y + dy * n)); if (q && q.m === m && !q.link && !q.hw) n++; else break; } runs.push({ x:r.x, y:r.y, dx, dy, n, off:r.c ? .385 : .33, key:`${r.x},${r.y},${dx},${n},${r.c}` }); } }
}
function stepPeds(dt) {
  const tot = runs.reduce((a, r) => a + r.n, 0), want = tot ? Math.min(70, Math.round(Math.min(tot * 1.3, 3 + st.pop / 22) * (1 - night * .55) * (rainK > .5 ? .5 : 1))) : 0;
  if (peds.length < want && rnd() < dt * 6) { let q = rnd() * tot, run = runs[0]; for (const r of runs) { q -= r.n; if (q <= 0) { run = r; break; } } peds.push({ run, side:rnd() < .5 ? 1 : -1, s:rnd() * run.n, d:rnd() < .5 ? 1 : -1, t:Math.floor(rnd() * 8), v:.055 + rnd() * .03, w:0, ph:rnd() * 6, al:0, o:(rnd() - .5) * .09, lane:0 }); }
  if (peds.length > want + 2) { const p = peds[0]; p.out = 1; }
  for (const p of peds) { p.al = clamp(p.al + (p.out ? -dt : dt) * 1.5, 0, 1); if (p.w > 0) { p.w -= dt; continue; } p.s += p.d * p.v * dt; p.ph += dt * p.v * 62; if (p.s < .12 || p.s > p.run.n - .12) { p.s = clamp(p.s, .12, p.run.n - .12); p.d *= -1; p.w = .6 + rnd() * 3; } else if (rnd() < dt * .02) p.w = 1 + rnd() * 3; }
  peds = peds.filter(p => !(p.out && p.al <= 0));
}
/* ------------------------------------------------------------ çizim tamponu */
const FL = 16, MAXQ = 9000, buf = new Float32Array(MAXQ * 4 * FL); let nq = 0;
const vbo = gl.createBuffer(), ibo = gl.createBuffer(), vao = gl.createVertexArray(), fvao = gl.createVertexArray(), fvbo = gl.createBuffer();
gl.bindVertexArray(vao); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, buf.byteLength, gl.DYNAMIC_DRAW);
{ const ix = new Uint16Array(MAXQ * 6); for (let i = 0; i < MAXQ; i++) ix.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, ix, gl.STATIC_DRAW); }
[[0, 2, 0], [1, 2, 2], [2, 4, 4], [3, 4, 8], [4, 2, 12], [5, 2, 14]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, FL * 4, o * 4); });
gl.bindVertexArray(fvao); gl.bindBuffer(gl.ARRAY_BUFFER, fvbo); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null);
/* q: 4 köşe (x,y), uv kutusu, renk, tür paketi, dünya konumu */
let QV = null; const QV0 = [0, 0, 0, 0, 0, 0, 0, 0];   // köşelerin ekran hızı (piksel/kare ÷ 24)
function quad(x0, y0, x1, y1, x2, y2, x3, y3, u0, v0, u1, v1, r, g, b, a, k0, k1, k2, k3, wx, wy) {
  if (nq >= MAXQ) return; let o = nq * 4 * FL; nq++;
  const X = [x0, x1, x2, x3], Y = [y0, y1, y2, y3], Q = QV || QV0;
  for (let i = 0; i < 4; i++) { buf[o] = X[i]; buf[o + 1] = Y[i]; buf[o + 2] = i === 1 || i === 2 ? u1 : u0; buf[o + 3] = i > 1 ? v1 : v0; buf[o + 4] = r; buf[o + 5] = g; buf[o + 6] = b; buf[o + 7] = a; buf[o + 8] = k0; buf[o + 9] = k1; buf[o + 10] = k2; buf[o + 11] = k3; buf[o + 12] = wx; buf[o + 13] = wy; buf[o + 14] = Q[i * 2]; buf[o + 15] = Q[i * 2 + 1]; o += FL; }
}
function flush() { if (!nq) return; gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferSubData(gl.ARRAY_BUFFER, 0, buf.subarray(0, nq * 4 * FL)); gl.drawElements(gl.TRIANGLES, nq * 6, gl.UNSIGNED_SHORT, 0); nq = 0; }
const fxq = (n, cx, cy, w, h, r, g, b, a, mode = 0, rot = 0, wx = 0, wy = 0) => { const f = FX[n], c = Math.cos(rot) * w / 2, s = Math.sin(rot) * w / 2, c2 = Math.cos(rot) * h / 2, s2 = Math.sin(rot) * h / 2; quad(cx - c + s2, cy - s - c2, cx + c + s2, cy + s - c2, cx + c - s2, cy + s + c2, cx - c - s2, cy - s + c2, f[0] / 512, f[1] / 512, (f[0] + f[2]) / 512, (f[1] + f[3]) / 512, r, g, b, a, 4, mode, 0, 0, wx, wy); };
function spr(e, K, layer) {   // atlas parçası
  const A = e.m[layer]; if (!A) return; const [sx, sy] = scr(e.x, e.y); const s = K * (e.s || 1), x = sx + A[0] * s, y = sy + A[1] * s, w = A[5] * s, h = A[6] * s;
  if (x > W || y > H || x + w < 0 || y + h < 0) return; let yy = y, hh = h, xx = x, ww = w, al = 1, sh = 0;
  if (e.sw) { if (e.sw > 0) sh = (Math.sin(time * 1.15 + e.ph + e.x * .8) + .5 * Math.sin(time * 2.3 + e.ph * 1.7)) * .010 * e.sw * h * (1 + rainK); else { yy += Math.sin(time * 1.3) * s * 1.6; } }
  if (e.i >= 0) { const an = anims.get(e.i); if (an && an.pop) { const q = an.q; const el = 1 + Math.pow(2, -9 * q) * Math.sin((q * 9 - .75) * 2.1) * (q < 1 ? 1 : 0); const ky = clamp(el, .02, 1.3), foot = sy + 40 * K; hh = h * ky; yy = foot - (foot - y) * ky; } }
  const tr_ = e.fade ? 1 - .62 * gridK : e.tall > .55 && gridK > 0 ? 1 - .5 * gridK * clamp((e.tall - .55) * 2, 0, 1) : 1; al *= tr_;
  const pg = A[2], u0 = A[3] / 2048, v0 = A[4] / 2048, u1 = (A[3] + A[5]) / 2048, v1 = (A[4] + A[6]) / 2048, t = e.tint || 1;
  const hv = e.i >= 0 ? hash(e.i, 77) : .5, hw = e.i >= 0 ? hash(e.i, 78) : .5, tr1 = t * (.955 + .075 * hv), tg1 = t * (.965 + .05 * hw), tb1 = t * (1.03 - .085 * hv);   // komşu aynı binalar birebir kopya durmasın
  quad(xx + sh, yy, xx + ww + sh, yy, xx + ww, yy + hh, xx, yy + hh, u0, v0, u1, v1, tr1, tg1, tb1, al, 10 + pg, layer === 'g' ? (e.n && e.n.startsWith('yol') ? 1.25 : 1) : e.low ? 1 : 0, e.off * .5, e.lit ?? 1, e.x, e.y);
}
function shq(e, K, al = 1) { const A = e.m.s; if (!A || !al) return; const [sx, sy] = scr(e.x, e.y), s = K * (e.s || 1), x = sx + A[0] * s, y = sy + A[1] * s, w = A[2] * s, h = A[3] * s; if (x > W || y > H || x + w < 0 || y + h < 0) return; const an = e.i >= 0 && anims.get(e.i); quad(x, y, x + w, y, x + w, y + h, x, y + h, A[5] / 2048, A[6] / AT.sh, (A[5] + A[7]) / 2048, (A[6] + A[8]) / AT.sh, 1, 1, 1, al * (e.fade ? 1 - .6 * gridK : 1) * (an && an.pop ? clamp(an.q * 2, 0, 1) : 1), 0, 0, 0, 0, 0, 0); }
function splq(e, K) { const A = e.m.i; if (!A || !e.lit) return; const [sx, sy] = scr(e.x, e.y), x = sx + A[0] * K, y = sy + A[1] * K, w = A[2] * K, h = A[3] * K; if (x > W || y > H || x + w < 0 || y + h < 0) return; quad(x, y, x + w, y, x + w, y + h, x, y + h, A[5] / 2048, A[6] / AT.sh, (A[5] + A[7]) / 2048, (A[6] + A[8]) / AT.sh, 1, 1, 1, 1, 5, 0, 0, 0, e.x, e.y); }
function mirror(e, K) {   // yere göre ayna: ince nesneler ayak çizgisinden, binalar iki cephenin taban çizgisinden katlanır
  const A = e.m.o; if (!A || e.low || /^kopru/.test(e.n)) return; const [sx, sy] = scr(e.x, e.y), s = K * (e.s || 1), x = sx + A[0] * s, y = sy + A[1] * s, w = A[5] * s, h = A[6] * s; if (x > W || x + w < 0 || y > H || 2 * sy - y < 0) return;
  const pg = 10 + A[2], u0 = A[3] / 2048, v0 = A[4] / 2048, u1 = (A[3] + A[5]) / 2048, v1 = (A[4] + A[6]) / 2048;
  if (e.i < 0) { const b = sy * 2; quad(x, b - y, x + w, b - y, x + w, b - y - h, x, b - y - h, u0, v0, u1, v1, 1, 1, 1, 1, pg, 0, 0, 0, 0, 0); return; }
  const cy = sy + 40 * K, B = X => 2 * (cy - .5 * Math.abs(X - sx)), um = lerp(u0, u1, clamp((sx - x) / w, 0, 1)), mx = clamp(sx, x, x + w);
  for (const [a, b, ua, ub] of [[x, mx, u0, um], [mx, x + w, um, u1]]) if (b > a) quad(a, B(a) - y, b, B(b) - y, b, B(b) - y - h, a, B(a) - y - h, ua, v0, ub, v1, 1, 1, 1, 1, pg, 0, 0, 0, 0, 0);
}
const VC = [88, 76, 28, 1408, 988], PC = [22, 26, 7, 1056, 208];
const angIdx = (hx, hy, n) => { let a = Math.atan2(hx, hy) / (2 * Math.PI) * n; return ((Math.round(a) % n) + n) % n; };
let vdt = 1; const velOf = (c, x, y, z) => { const k = cam.T * dpr / 24, q = c._f === fno ? c._v : c._x === undefined || c._f !== fno - 1 ? QV0 : (() => { const a = clamp(((x - c._x) - (y - c._y)) * .5 * k, -1, 1), b = clamp(((x - c._x + y - c._y) * .25 - (z - c._z) * ZH) * k, -1, 1); return [a, b, a, b, a, b, a, b]; })(); c._x = x; c._y = y; c._z = z; c._v = q; c._f = fno; return q; }; let fno = 0;
function carq(c, K, shadow) { const bz = bridgeZ(c.x, c.y); if (shadow && bz > .02) return; const [sx, sy] = scr(c.x, c.y, bz), k = K * 1.0; if (bz > .02) fxq('dot', sx + 4 * K, sy, 58 * K, 27 * K, .04, .05, .08, .42); const x = sx - 44 * k, y = sy - (76 - 28) * k; if (x > W || y > H || x + 88 * k < 0 || y + 76 * k < 0) return; QV = shadow ? null : velOf(c, c.x, c.y, bz); const d = angIdx(c.hx, c.hy, 16), u = d * 88 / VC[3], v = c.t * 76 / VC[4]; quad(x, y, x + 88 * k, y, x + 88 * k, y + 76 * k, x, y + 76 * k, u, v, u + 88 / VC[3], v + 76 / VC[4], 1, 1, 1, 1, 2, 0, 0, 1.2, c.x, c.y); QV = null; }
function pedq(p, K) { const r = p.run, side = p.side * r.off + p.o * .6, wx = r.x + .5 * r.dy + r.dx * p.s + (r.dy ? side : 0), wy = r.y + .5 * r.dx + r.dy * p.s + (r.dx ? side : 0); p.x = wx; p.y = wy; const [sx, sy] = scr(wx, wy), k = K, x = sx - 11 * k, y = sy - 19 * k; if (x > W || y > H || x + 22 * k < 0 || y + 26 * k < 0) return; QV = velOf(p, wx, wy, 0); const d = angIdx(r.dx * p.d, r.dy * p.d, 8), f = p.w > 0 ? 0 : ((p.ph % 6) + 6) % 6 | 0, u = (d * 6 + f) * 22 / PC[3], v = p.t * 26 / PC[4]; quad(x, y, x + 22 * k, y, x + 22 * k, y + 26 * k, x, y + 26 * k, u, v, u + 22 / PC[3], v + 26 / PC[4], 1, 1, 1, p.al, 3, 0, 0, 0, wx, wy); QV = null; }
/* gölge tamponu */
const sFB = gl.createFramebuffer(); let sT = null, sW = 0, sH = 0;
function sizeShadow() { const w = Math.max(2, W >> 1), h = Math.max(2, H >> 1); if (w === sW && h === sH) return; sW = w; sH = h; if (sT) gl.deleteTexture(sT); sT = gl.createTexture(); gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, sT); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.bindFramebuffer(gl.FRAMEBUFFER, sFB); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, sT, 0); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
/* HDR hedefleri */
const RT = {}; let rtKey = '', stillN = 0, hist = 0, histOk = 0, pcam = null, rs = 1;
function rt(n, w, h, half, near) { const o = RT[n] || (RT[n] = { f:gl.createFramebuffer() }); if (o.t && o.w === w && o.h === h) return o; if (o.t) gl.deleteTexture(o.t); o.t = gl.createTexture(); o.w = w; o.h = h; gl.activeTexture(gl.TEXTURE15); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.texStorage2D(gl.TEXTURE_2D, 1, half ? gl.RGBA16F : gl.RGBA8, w, h); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, near ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); gl.bindFramebuffer(gl.FRAMEBUFFER, o.f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, o.t, 0); return o; }
function dropRT() { for (const n of Object.keys(RT)) { gl.deleteTexture(RT[n].t); gl.deleteFramebuffer(RT[n].f); delete RT[n]; } rtKey = ''; histOk = 0; }
function targets() {
  const w = Math.max(2, Math.round(W * rs)), h = Math.max(2, Math.round(H * rs)), key = `${W},${H},${w},${h},${ql}`; if (key === rtKey) return; rtKey = key; histOk = 0;
  rt('rf', Math.max(2, W >> 1), Math.max(2, H >> 1)); if (!ql) return; const c = rt('c', w, h, 1), v = rt('v', w, h); gl.bindFramebuffer(gl.FRAMEBUFFER, c.f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1, gl.TEXTURE_2D, v.t, 0); gl.drawBuffers([gl.COLOR_ATTACHMENT0, gl.COLOR_ATTACHMENT1]);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { ql = 0; programs(); dropRT(); targets(); return; }
  for (let i = 0; i < 4; i++) rt('b' + i, Math.max(2, W >> (2 + i)), Math.max(2, H >> (2 + i)), 1); if (ql > 1) { rt('h0', W, H, 1); rt('h1', W, H, 1); rt('lb', Math.max(2, W >> 2), Math.max(2, H >> 2)); }
}
function pass(P, to, src, set) { gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : null); gl.viewport(0, 0, to ? to.w : W, to ? to.h : H); gl.useProgram(P.p); gl.uniform2f(P.u.uS, to ? to.w : W, to ? to.h : H); if (P.u.uIn && src.uC_) gl.uniform2f(P.u.uIn, src.uC_.w, src.uC_.h); const m = {}; for (const k in src) if (k !== 'uC_') m[k] = src[k].t || src[k]; bind(P, m); set && set(P.u); gl.drawArrays(gl.TRIANGLES, 0, 3); }
function post(n) {
  gl.disable(gl.BLEND); gl.bindVertexArray(fvao); let c = RT.c; const pc = pcam || { x:cam.x, y:cam.y, T:cam.T }, still = pc.x === cam.x && pc.y === cam.y && pc.T === cam.T, ox = (cam.x - pc.x) * pc.T * dpr, oy = (cam.y - pc.y) * pc.T * dpr, rz = pc.T / cam.T;
  stillN = still && histOk ? stillN + 1 : histOk ? Math.min(stillN, 8) : 0;
  if (ql > 1) { const a = RT['h' + hist], b = RT['h' + (1 - hist)]; pass(pTAA, b, { uC:c, uV:RT.v, uH:a, uC_:c }, u => { gl.uniform2f(u.uJ, jit[0], jit[1]); gl.uniform2f(u.uOff, ox, oy); gl.uniform1f(u.uRz, rz); gl.uniform1f(u.uK, histOk); gl.uniform1f(u.uAl, Math.max(still ? .035 : .10, 1 / (1 + stillN))); gl.uniform1f(u.uSt, still ? 1 : 0); }); hist = 1 - hist; histOk = 1; c = b; }
  let s = c; for (let i = 0; i < 4; i++) { pass(pDn, RT['b' + i], { uC:s, uC_:s }, u => gl.uniform1f(u.uTh, i ? 0 : lerp(.96, .50, n))); s = RT['b' + i]; }
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (let i = 3; i > 0; i--) pass(pUp, RT['b' + (i - 1)], { uC:RT['b' + i], uC_:RT['b' + i] }, u => gl.uniform1f(u.uTh, .85)); gl.disable(gl.BLEND);
  pass(pFin, null, { uC:c, uV:RT.v, uB0:RT.b0 }, u => { gl.uniform1f(u.uBl, lerp(.16, .30, n)); gl.uniform1f(u.uNt, n); gl.uniform1f(u.uShp, .35); gl.uniform1f(u.uMB, sakin && sakin.matches ? 0 : .5); gl.uniform2f(u.uCv, still ? 0 : -ox * .55, still ? 0 : -oy * .55); gl.uniform1f(u.uCz, still ? 0 : (1 - rz) * .55); });
  pcam = { x:cam.x, y:cam.y, T:cam.T };
}
const HAL = (i, b) => { let f = 1, v = 0; while (i > 0) { f /= b; v += f * (i % b); i = Math.floor(i / b); } return v; }; const jit = [0, 0];
const bind = (P, map) => { let u = 0; for (const k in map) { if (P.u[k] === undefined) continue; gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(map[k].arr ? gl.TEXTURE_2D_ARRAY : gl.TEXTURE_2D, map[k]); gl.uniform1i(P.u[k], u++); } };
/* kuşlar ve uçurtma */
const birds = []; let birdT = 6;
function stepSky(dt) { birdT -= dt; if (birdT < 0 && night < .5 && rainK < .3) { birdT = 26 + rnd() * 30; const y0 = rnd() * st.size, n = 5 + Math.floor(rnd() * 5); for (let i = 0; i < n; i++) birds.push({ x:-13 - i * .28 + rnd() * .1, y:y0 + st.size * .5 + (i % 2 ? 1 : -1) * i * .20, z:2.0 + rnd() * .15, ph:rnd() * 6 }); } for (const b of birds) { b.x += dt * 1.0; b.y -= dt * .62; } for (let i = birds.length; i--;) if (birds[i].x > st.size + 14) birds.splice(i, 1); }
const flakes = Array.from({ length:420 }, () => ({ x:rnd(), y:rnd(), z:.5 + rnd() * .5, p:rnd() * 6.3 }));
/* ------------------------------------------------------------ kare */
function frame(dt) {
  time += dt; if (!ready) { gl.viewport(0, 0, W, H); gl.clearColor(.55, .66, .33, 1); gl.clear(gl.COLOR_BUFFER_BIT); return; }
  if (dirty) rebuild(); const kf = (a, b, r) => a + (b - a) * (1 - Math.exp(-dt * r));
  night = Math.abs(night - st.night) < .004 ? st.night : kf(night, st.night, 1.4); rainK = kf(rainK, st.weather === 'rain' ? 1 : 0, .9); snowK = kf(snowK, st.season === 'winter' ? 1 : 0, .8); gridK = Math.abs(gridK - (st.tool ? 1 : 0)) < .01 ? (st.tool ? 1 : 0) : kf(gridK, st.tool ? 1 : 0, 9);
  pollK = kf(pollK, st.poll ? 1 : 0, 8);
  for (const s in seaW) seaW[s] = kf(seaW[s], s === (mixK > 0 ? seasonNext : seasonNow) ? 1 : 0, 1.8);
  if (seasonNext && mixK >= 0 && T.B !== blankA) { mixK = Math.min(1, mixK + dt / 1.6); if (mixK >= 1) { T.A = T.B; T.B = blankA; seasonNow = seasonNext; seasonNext = null; mixK = 0; freeSeason([seasonNow]); opt.onSeason && opt.onSeason(); } }
  for (const [i, a] of anims) { a.q += dt / a.d; if (a.q >= 1) { if (a.scaf) { anims.set(i, { pop:1, q:0, d:.8 }); dirty = true; dust(i, 1); } else anims.delete(i); } }
  if (dirty) rebuild(); stepCars(dt); stepPeds(dt); stepSky(dt); stepParts(dt);
  const K = cam.T * dpr / PX; sizeShadow(); targets(); fno++; vdt = dt; if (ql > 1) { const i = fno % 8 + 1; jit[0] = (HAL(i, 2) - .5) / rs; jit[1] = (HAL(i, 3) - .5) / rs; } else jit[0] = jit[1] = 0;
  // 1) gölgeler
  gl.disable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, sFB); gl.viewport(0, 0, sW, sH); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.blendEquation(gl.MAX); gl.blendFunc(gl.ONE, gl.ONE);
  gl.useProgram(pSh.p); gl.bindVertexArray(vao); gl.uniform4f(pSh.u.uView, 0, 0, W, H); bind(pSh, { uS0:T.S0, uVS:T.VS, uPS:T.PS, uFX:tFX });
  const wn = (mixK > 0 ? seasonNext : seasonNow) === 'winter'; for (const e of statics) shq(e, K, e.low ? 0 : wn ? (/^tarla_[^z]/.test(e.n) ? 0 : e.tr && !/cam|selvi/.test(e.n) ? .5 : 1) : 1); for (const c of cars) carq(c, K, true); if (cam.T * dpr > 60) for (const p of peds) pedq(p, K);
  for (const b of birds) { const [x, y] = scr(b.x + b.z * .8, b.y - b.z * .4); fxq('dot', x, y, 16 * K, 8 * K, 1, 1, 1, .28); }
  flush();
  // 1b) yansımalar
  const lit = smooth(.25, .9, night); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindFramebuffer(gl.FRAMEBUFFER, RT.rf.f); gl.viewport(0, 0, RT.rf.w, RT.rf.h); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.useProgram(pRf.p); gl.uniform4f(pRf.u.uView, 0, 0, W, H); gl.uniform2f(pRf.u.uJit, 0, 0); bind(pRf, { uA:T.A }); for (const e of statics) if (e.rv || rainK > .02) mirror(e, K); flush();
  // 1c) lambaların ve farların yönlü ışığı
  if (ql > 1) { gl.bindFramebuffer(gl.FRAMEBUFFER, RT.lb.f); gl.viewport(0, 0, RT.lb.w, RT.lb.h); gl.clear(gl.COLOR_BUFFER_BIT); if (lit > 0) { gl.blendFunc(gl.ONE, gl.ONE); gl.useProgram(pLB.p); gl.uniform4f(pLB.u.uView, 0, 0, W, H); gl.uniform2f(pLB.u.uJit, 0, 0); const w = cam.T * dpr, L_ = (x, y, a, b, k) => { if (x > -a && y > -b && x < W + a && y < H + b) quad(x - a, y - b, x + a, y - b, x + a, y + b, x - a, y + b, 0, 0, 1, 1, 1, 1, 1, k, 0, 0, 0, 0, 0, 0); };
    for (const e of statics) if (e.n.startsWith('p_lamba')) { const d = LAMP[e.n[7]], [x, y] = scr(e.x + d[0], e.y + d[1], .16); L_(x, y, w * .60, w * .46, .55); } for (const c of cars) { const [x, y] = scr(c.x + c.hx * .42, c.y + c.hy * .42, .04); L_(x, y, w * .26, w * .16, .35); } flush(); } }
  // 2) zemin
  if (ql) { gl.bindFramebuffer(gl.FRAMEBUFFER, RT.c.f); gl.viewport(0, 0, RT.c.w, RT.c.h); } else { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); } gl.blendEquation(gl.FUNC_ADD); gl.disable(gl.BLEND);
  const n = night, dusk = st.dusk || 0; const amb = [lerp(1, .37, n), lerp(1, .43, n), lerp(1, .69, n)]; amb[0] *= 1 + .05 * dusk * (1 - n); amb[1] *= 1 - .07 * dusk * (1 - n); amb[2] *= 1 - .22 * dusk * (1 - n); const rk_ = rainK * (1 - .3 * n); for (let i = 0; i < 3; i++) amb[i] *= 1 - [.20, .15, .09][i] * rk_;
  const haze = [lerp(.80, .10, n), lerp(.85, .13, n), lerp(.86, .25, n)], sat = 1 - .22 * rainK, com = P => { gl.uniform1f(P.u.uT, time % 10000); gl.uniform1f(P.u.uCloud, .20 * (1 - n * .8) * (1 - .5 * rainK)); gl.uniform4f(P.u.uView, cam.x, cam.y, W, H); gl.uniform1f(P.u.uTile, cam.T * dpr); gl.uniform1f(P.u.uSz, st.size); P.u.uNight && gl.uniform1f(P.u.uNight, n); gl.uniform3fv(P.u.uAmb, amb); gl.uniform3fv(P.u.uHaze, haze); gl.uniform1f(P.u.uSat, sat); gl.uniform1f(P.u.uPoll, pollK); gl.uniform1f(P.u.uShK, lerp(.80, .34, n) * (1 - .55 * rainK)); gl.uniform2f(P.u.uRes, W, H); gl.uniform1f(P.u.uFc, ql ? W / RT.c.w : 1); gl.uniform2f(P.u.uJit, jit[0], jit[1]); gl.uniform1f(P.u.uHK, 1 / Math.sqrt(AT.hr || 1)); gl.uniform1f(P.u.uAer, lerp(.20, .10, n) * clamp(1.25 - cam.T / 190, .25, 1) * (1 + rainK)); gl.uniform1f(P.u.uRain, rainK); };
  gl.useProgram(pGround.p); gl.bindVertexArray(fvao); com(pGround); gl.uniform4f(pGround.u.uSea, seaW.spring, seaW.summer, seaW.autumn, seaW.winter); gl.uniform1f(pGround.u.uGridK, gridK);
  bind(pGround, { uNoise:tNoise, uGrass:T.grass, uShadow:sT, uGrid:tGrid, uRf:RT.rf.t }); gl.drawArrays(gl.TRIANGLES, 0, 3);
  // 3) zemin parçaları, ışık lekeleri, nesneler
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.useProgram(pSpr.p); gl.bindVertexArray(vao); com(pSpr); gl.uniform1f(pSpr.u.uLit, lit); gl.uniform1f(pSpr.u.uLod, ql > 1 ? .74 : .82); gl.uniform1f(pSpr.u.uDay, 1 - n * .85); gl.uniform1f(pSpr.u.uDusk, dusk * (1 - n)); gl.uniform1f(pSpr.u.uMix, mixK); gl.uniform1f(pSpr.u.uSharp, clamp((cam.T * dpr - 230) / 130, 0, 1) * .55);
  bind(pSpr, { uNoise:tNoise, uA:T.A, uB:T.B, uL:T.L, uV:T.V, uVL:T.VL, uP:T.P, uPL:T.PL, uFX:tFX, uShadow:sT, uSpl:T.SPL, uGrid:tGrid, uRf:RT.rf.t, uN:T.N, uLB:ql > 1 ? RT.lb.t : blank });
  const wt = lerp(1, .985, seaW.winter); for (const e of grounds) { if (e.n.startsWith('tarla')) e.tint = wt; spr(e, K, 'g'); }
  if (st.tool && hover >= 0 && !st.grid[hover]) ghost(K, true);
  if (lit > 0) for (const e of statics) if (e.n.startsWith('p_lamba')) { const d = LAMP[e.n[7]], [x, y] = scr(e.x + d[0] * 2.6, e.y + d[1] * 2.6), w = cam.T * dpr; if (x > -w && y > -w && x < W + w && y < H + w) { fxq('glow', x, y, w * 1.25, w * .625, 1, .74, .40, .30 * lit, 2, 0, e.x, e.y); fxq('glow', x, y, w * .7, w * .35, 1, .80, .50, .22 * lit, 2, 0, e.x, e.y); } }
  if (lit > 0) { for (const e of grounds) splq(e, K); for (const e of statics) if (e.i < 0) splq(e, K); for (const c of cars) beam(c, lit); }
  const dyn = []; for (const c of cars) dyn.push({ k:c.x + c.y, f:0, c }); if (cam.T * dpr > 44) for (const p of peds) { dyn.push({ k:(p.x ?? p.run.x) + (p.y ?? p.run.y), f:1, c:p }); }
  for (const s of smokes) if (!s.winter || snowK > .4) dyn.push({ k:s.k, f:2, c:s }); for (const r of rotors) dyn.push({ k:r.k, f:3, c:r }); for (const f of flags) dyn.push({ k:f.k, f:5, c:f }); if (snowK < .5 && cam.T * dpr > 90) for (const e of statics) if (e.n === 'park_0_1') dyn.push({ k:e.k + .01, f:4, c:e }); dyn.sort((a, b) => a.k - b.k);
  let j = 0; const D = d => { if (d.f === 0) carq(d.c, K); else if (d.f === 1) pedq(d.c, K); else if (d.f === 2) smoke(d.c, K); else if (d.f === 3) rotor(d.c); else if (d.f === 5) flagq(d.c, K); else fountain(d.c); };
  for (const e of statics) { while (j < dyn.length && dyn[j].k < e.k) D(dyn[j++]); spr(e, K, 'o'); } while (j < dyn.length) D(dyn[j++]);
  if (lit > 0) for (const e of statics) if (e.n.startsWith('p_lamba')) { const d = LAMP[e.n[7]], [x, y] = scr(e.x + d[0], e.y + d[1], .232), w = cam.T * dpr; if (x > -w && y > -w && x < W + w && y < H + w) fxq('glow', x, y, w * .22, w * .22, 1, .82, .52, .85 * lit, 2, 0, e.x, e.y); }
  if (st.tool && hover >= 0 && !st.grid[hover]) ghost(K, false);
  for (const p of parts) { const [x, y] = scr(p.x, p.y, p.z), q = p.t / p.l; fxq(p.k, x, y, p.s * (1 + q * p.g) * cam.T * dpr, p.s * (1 + q * p.g) * cam.T * dpr, p.r, p.gg, p.b, p.a * (1 - q) * Math.min(1, q * 8), p.m || 0, p.rot || 0, p.x, p.y); }
  for (const c of st.crisis) crisisFx(c, K);
  for (const b of birds) { const [x, y] = scr(b.x, b.y, b.z), f = Math.sin(time * 9 + b.ph), w = 46 * K; fxq(f > .4 ? 'bird0' : f > -.4 ? 'bird1' : 'bird2', x, y, w, w * .667, 1, 1, 1, 1, 0, 0, b.x, b.y); }
  flush(); let wp = pSpr; if (ql) { post(n); if (rainK > .02 || snowK > .02) { wp = havaProg(); jit[0] = jit[1] = 0; gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.useProgram(wp.p); gl.bindVertexArray(vao); com(wp); gl.uniform1f(wp.u.uFc, 1); gl.uniform1f(wp.u.uLit, 0); gl.uniform1f(wp.u.uMix, 0); gl.uniform1f(wp.u.uSharp, 0); gl.uniform1f(wp.u.uLod, 1); bind(wp, { uNoise:tNoise, uA:T.A, uB:T.B, uL:T.L, uV:T.V, uVL:T.VL, uP:T.P, uPL:T.PL, uFX:tFX, uShadow:sT, uSpl:T.SPL, uGrid:tGrid, uRf:RT.rf.t }); } }
  // hava: yağmur ve kar görüntü sonrası işlemlerin üstüne düşer, iz bırakmaz
  if (rainK > .02) { const N = 260 * rainK; for (let i = 0; i < N; i++) { const f = flakes[i], sp = 1.9 + f.z; const y = ((f.y + time * sp * .8) % 1.15) - .08, x = ((f.x - time * .10 + y * -.10) % 1 + 1) % 1; fxq('rain', x * W, y * H, 8 * dpr * f.z, 34 * dpr * f.z, .9, .94, 1, .42 * f.z * rainK, 0, .13, cam.x, cam.y); } }
  if (snowK > .02) { const N = 230 * snowK; for (let i = 0; i < N; i++) { const f = flakes[i]; const y = ((f.y + time * .055 * (f.z + .4)) % 1.05) - .03, x = ((f.x + Math.sin(time * .5 + f.p) * .015 + time * .008) % 1 + 1) % 1, s = (3 + 5 * f.z * f.z) * dpr; const g = 1 / Math.max(.45, amb[0]); fxq('flake', x * W, y * H, s, s, g, g, g, .8 * f.z * snowK, 0, 0, st.size / 2, st.size / 2); } }
  flush();
}
const LAMP = [[0, .07], [0, -.07], [.07, 0], [-.07, 0]];   // lamba kolu yönleri
function ghost(K, g) { const t = st.tool; if (t === 'demolish') return; const x = hover % G, y = (hover / G) | 0; const n = t === 'road' ? `yol${st.city ? 1 : 0}_10` : nameOf(t, hover, 1), m = M()[n]; if (!m) return; const e = { m, x:x + .5, y:y + .5, s:1, i:-1, tint:1.08, off:0, lit:1, tall:0 }; const a = nq; spr(e, K, g ? 'g' : 'o'); for (let q = a; q < nq; q++) for (let i = 0; i < 4; i++) buf[(q * 4 + i) * FL + 7] = .72; }
function beam(c, lit) { const hl = HL[c.t] * .95, L = .62, w = .17; for (const s of [-1, 1]) { const rx = -c.hy, ry = c.hx, ox = c.x + c.hx * hl + rx * .024 * s, oy = c.y + c.hy * hl + ry * .024 * s; const p = (a, b) => scr(ox + c.hx * a + rx * b, oy + c.hy * a + ry * b); const A = p(0, -w), B = p(L, -w), C = p(L, w), D = p(0, w), f = FX.beam; quad(...A, ...B, ...C, ...D, f[0] / 512, f[1] / 512 + .001, (f[0] + f[2]) / 512, (f[1] + f[3]) / 512 - .001, 1, .86, .58, .30 * lit, 4, 2, 0, 0, c.x, c.y); } }
function smoke(s, K) {   // bacadan sıkı çıkan, yükseldikçe açılıp dağılan topaklar
  const N = s.w && s.big > 1 ? 9 : 8, col = s.w ? 1 : .80; for (let i = N - 1; i >= 0; i--) { const u = time * .075 + s.ph + i / N, q = u % 1, id = Math.floor(u) * N + i, j1 = hash(id, 3) - .5, j2 = hash(id, 5) - .5;
    const a = smooth(0, .06, q) * (1 - smooth(.38, 1, q)) * (s.big > 1 ? .62 : .50), lift = 1 - Math.pow(1 - q, 1.6), z = (.085 + .15 * Math.pow(q, .8)) * s.big * cam.T * dpr;
    const [x, y] = scr(s.x + q * q * .24 * s.big + j1 * .03 * s.big, s.y - q * q * .12 * s.big + j2 * .03 * s.big, s.z + lift * .40 * s.big); fxq('smoke', x + j2 * .18 * z, y, z * (1.1 + j1 * .25), z * (1 + j2 * .2), col, col, col, a, 0, (j1 * .7), s.x, s.y); } }
function fountain(e) {   // fıskiye: ortadan yükselip kenara düşen damlalar
  for (let i = 0; i < 18; i++) { const q = (time * .95 + i / 18) % 1, a = i * 2.4 + e.x, r = .058 * q, z = .115 + .30 * q - .345 * q * q; const [x, y] = scr(e.x + Math.cos(a) * r, e.y + Math.sin(a) * r, z), s = (.020 + .010 * q) * cam.T * dpr; fxq('dot', x, y, s, s * 1.25, .93, .98, 1, .85 * (1 - q * .5), 0, 0, e.x, e.y); }
}
function rotor(r) { const a = time * (r.off ? .22 : 1.15) + r.ph, R = .36, f = FX.rotor, c = Math.cos(a) * R, s = Math.sin(a) * R; const p = (u, v) => scr(r.x + u, r.y, r.z + v); const A = p(-c - s, c - s), B = p(c - s, c + s), C = p(c + s, -c + s), D = p(-c + s, -c - s); { const w = (r.off ? .22 : 1.15) * vdt, V = []; for (const [u, v] of [[-c - s, c - s], [c - s, c + s], [c + s, -c + s], [-c + s, -c - s]]) V.push(clamp(-v * w * .5 * cam.T * dpr / 24, -1, 1), clamp((-v * w * .25 - u * w * ZH) * cam.T * dpr / 24, -1, 1)); QV = V; } quad(...A, ...B, ...C, ...D, f[0] / 512, f[1] / 512, (f[0] + f[2]) / 512, (f[1] + f[3]) / 512, 1, 1, 1, 1, 4, 0, 0, 0, r.x, r.y); QV = null; }
function flagq(f, K) {   // dalgalanan bayrak: 12 dilim, uçta büyüyen salınım
  const N = 12, F = FX.flag, h = f.w * .66, am = f.off ? .5 : 1; let P = null;
  for (let i = 0; i <= N; i++) { const u = i / N, ph = time * 4.2 + f.ph - u * 6.2, wv = Math.sin(ph) * .5 + Math.sin(ph * 1.7 + 1) * .2, d = f.w * u * (.97 - .02 * wv), z = f.z - .035 * u * f.w / .16 + wv * .016 * u * am, side = wv * .030 * u;
    const A = scr(f.x + d * .7071 + side, f.y - d * .7071 + side, z), B = scr(f.x + d * .7071 + side, f.y - d * .7071 + side, z - h), sh = .92 + .20 * Math.cos(ph) * Math.min(1, u * 2.5);
    if (P) quad(...P[0], ...A, ...B, ...P[1], (F[0] + F[2] * (i - 1) / N) / 512, F[1] / 512, (F[0] + F[2] * u) / 512, (F[1] + F[3]) / 512, sh, sh, sh, 1, 4, 0, 0, 0, f.x, f.y); P = [A, B]; }
}
/* tek seferlik parçacıklar */
let parts = [];
function stepParts(dt) { for (const p of parts) { p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z = Math.max(.01, p.z + p.vz * dt); p.vz += (p.gr || 0) * dt; if (p.spin) p.rot = (p.rot || 0) + p.spin * dt; } parts = parts.filter(p => p.t < p.l);
  const amb_ = seasonNow === 'autumn' ? 'leaf' : seasonNow === 'spring' ? 'petal' : null; if (amb_ && parts.length < 60 && rnd() < dt * 5) { const [a, b] = toWorld(rnd() * W / dpr, rnd() * H / dpr); parts.push({ k:amb_, x:a, y:b, z:.6, vx:.22, vy:-.05, vz:-.10, t:0, l:5, s:.035, g:0, r:1, gg:1, b:1, a:.9, spin:2 * (rnd() - .5) }); } }
function dust(i, k = 1) { const x = i % G + .5, y = ((i / G) | 0) + .5; for (let q = 0; q < 14; q++) { const a = q / 14 * 6.28 + rnd() * .4; parts.push({ k:'smoke', x:x + Math.cos(a) * .36, y:y + Math.sin(a) * .36, z:.04, vx:Math.cos(a) * .22 * k, vy:Math.sin(a) * .22 * k, vz:.10, t:0, l:.7 + rnd() * .5, s:.2, g:1.2, r:.90, gg:.84, b:.72, a:.9 }); } }
function crisisFx(c, K) { if (c.i < 0) return; const x = c.i % G + .5, y = ((c.i / G) | 0) + .5, z = .25; if (/fire|gas|trafo|pipe|flood/.test(c.k) || c.k === 'heat') { const fire = /fire|gas|trafo/.test(c.k); for (let i = 0; i < 6; i++) { const q = ((time * (fire ? .45 : .6) + i / 6) % 1); const [a, b] = scr(x + (hash(i, 1) - .5) * .4 + q * .2, y + (hash(i, 2) - .5) * .4, z + q * .8); const s = (.16 + q * .3) * cam.T * dpr; if (fire) { fxq('smoke', a, b, s * 1.4, s * 1.4, .32, .30, .30, (1 - q) * .8, 0, i, x, y); if (q < .45) fxq('fire', a, b, s, s, 1, 1, 1, 1 - q * 2.2, 2, 0, x, y); } else fxq('smoke', a, b, s, s, .75, .88, 1, (1 - q) * .8, 0, i, x, y); } } }
/* ------------------------------------------------------------ dışa açık */
async function loadN() { if (AT.yz && T.N === blankA) { const a = await Promise.all(Array.from({ length:AT.pages }, (_, i) => img(`${base}yuzey-${i}.webp`))); T.N = texArr(a); } }
const api = {
  get quality() { return ql; }, get maxQuality() { return maxQ; }, setQuality(q, s = 1) { q = Math.min(maxQ, q); rs = q ? s : 1; if (q !== ql) { ql = q; try { programs(); } catch (e) { ql = 0; programs(); } dropRT(); if (ql > 1 && AT) loadN().catch(() => {}); if (ql < 2 && T.N !== blankA) { gl.deleteTexture(T.N); T.N = blankA; } } histOk = 0; },
  cam, st, get cars() { return cars; }, get peds() { return peds; }, get ready() { return ready; }, get night() { return night; }, scr:(x, y, z) => { const p = scr(x, y, z); return [p[0] / dpr, p[1] / dpr]; }, toWorld,
  async load(season) {
    AT = await (await fetch(base + 'atlas.json')).json();
    const [g, v, vl, vs, p, pl, ps, s0, sp, ...L] = await Promise.all(['cimen', 'arac', 'arac-isik', 'arac-golge', 'insan', 'insan-isik', 'insan-golge', 'golge-0', 'leke-0', ...Array.from({ length:AT.pages }, (_, i) => 'isik-' + i)].map(n => img(base + n + '.webp')));
    T.grass = tex(g, { rep:true }); T.V = tex(v, { pre:true }); T.VL = tex(vl); T.VS = tex(vs); T.P = tex(p, { pre:true }); T.PL = tex(pl); T.PS = tex(ps); T.S0 = tex(s0); T.SPL = tex(sp); T.L = texArr(L); if (ql > 1) await loadN().catch(() => {});
    const a = await loadSeason(season); T.A = a; seasonNow = season; st.season = season; for (const s in seaW) seaW[s] = s === season ? 1 : 0; snowK = season === 'winter' ? 1 : 0; ready = true; dirty = true; night = st.night;
    rebuild(); for (let i = 0; i < 60; i++) if (cars.length < wantCars()) spawnCar(true); for (let i = 0; i < 400; i++) stepPeds(.1); for (const q of peds) q.al = 1; if (ql) havaProg();   // ilk yağmurda takılma olmasın
  },
  set(o) {   // oyundan gelen durum
    const need = ['grid', 'lvl', 'size', 'city', 'off'].some(k => k in o); Object.assign(st, o); if (need) dirty = true; if (('score' in o || 'poll' in o) && ready && !dirty) uploadGrid();
    if (ready && o.season && o.season !== (seasonNext || seasonNow)) { seasonNext = o.season; const s = o.season; loadSeason(s).then(a => { if (seasonNext === s) { T.B = a; mixK = 0; } }).catch(() => { seasonNext = null; }); }
  },
  build(i) { anims.set(i, st.grid[i] === 'road' ? { q:0, d:.01 } : { scaf:1, q:0, d:.65 }); dust(i, .8); dirty = true; }, upgrade(i) { anims.set(i, { pop:1, q:0, d:.8 }); dust(i); dirty = true; }, demolish(i) { dust(i, 1.5); dirty = true; },
  hover(i) { hover = i; }, resize(w, h, d) { dpr = d; W = Math.max(2, Math.round(w * d)); H = Math.max(2, Math.round(h * d)); canvas.width = W; canvas.height = H; }, frame,
  ground(sx, sy) { const [x, y] = toWorld(sx, sy), a = Math.floor(x), b = Math.floor(y); return a >= 0 && b >= 0 && a < st.size && b < st.size ? b * G + a : -1; },
  pick(sx, sy) {   // binanın gövdesine dokunmak da sayılır
    const [wx, wy] = toWorld(sx, sy); let best = -1; const X = Math.floor(wx), Y = Math.floor(wy);
    for (let q = 5; q > 0; q--) for (const [a, b] of [[q, q], [q, q - 1], [q - 1, q], [q - 1, q - 1]]) { const x = X + a, y = Y + b; if (x < 0 || y < 0 || x >= st.size || y >= st.size) continue; const i = y * G + x, t = st.grid[i]; if (!t || t === 'road') continue; const m = AT && AT.m[nameOf(t, i, st.lvl[i] || 1)]; if (!m || !m.o) continue; const [cx, cy] = scr(x + .5, y + .5), k = cam.T * dpr / PX, px = sx * dpr - cx, py = sy * dpr - cy; if (Math.abs(px) < 92 * k && py < 0 && py > m.o[1] * k * .92 && Math.abs(px) < Math.abs(m.o[0]) * k * .7 + 4) { return i; } }
    best = api.ground(sx, sy); return best;
  },
  top(i) { const t = st.grid[i], x = i % G + .5, y = ((i / G) | 0) + .5, p = scr(x, y); let h = 30; if (t && AT) { const m = AT.m[t === 'road' ? 'yol0_5' : nameOf(t, i, st.lvl[i] || 1)]; if (m && m.o) h = -m.o[1] + 8; } return [p[0] / dpr, (p[1] - h * cam.T * dpr / PX) / dpr]; },
  variant, nameOf, lost:() => gl.isContextLost()
};
return api;
};
