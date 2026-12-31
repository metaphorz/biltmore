// shaders.js : GLSL for the viewer
export const SKY = `
vec3 skyBase(vec3 d,vec3 s){float h=max(d.y,0.),m=max(dot(d,s),0.);vec3 z=vec3(.52,.90,1.56),hz=vec3(1.74,2.02,2.28);vec3 c=mix(hz,z,pow(h,.42))+vec3(1.,.82,.58)*(.35*pow(m,6.)+.9*pow(m,60.))*.6;return d.y>=0.?c:mix(hz*.75,vec3(.10,.13,.06),smoothstep(0.,.12,-d.y));}`
const COMMON = `#version 300 es
precision highp float;precision highp int;precision highp sampler3D;precision highp sampler2DArray;precision highp sampler2DShadow;precision highp usampler2D;
layout(std140) uniform Frame{mat4 uVP;mat4 uSVP;vec4 uEye;vec4 uSunD;vec4 uSunC;vec4 uP0;vec4 uP1;mat4 uSVQ;vec4 uKd;};
vec3 safe(vec3 c){uvec3 b=floatBitsToUint(c)&0x7fffffffu;return clamp(vec3(b.x<0x7f800000u?c.x:0.,b.y<0x7f800000u?c.y:0.,b.z<0x7f800000u?c.z:0.),0.,180.);}`
// uP0: exposure, time, lamp, clip ; uP1: debug mode, fog, -, outside ; uKd: colour of the daylight, night
// vI carries material and kind of light. Both are the same at all three corners of a triangle (tools/flat.mjs), so they are rounded in the fragment shader instead of being "flat":
// for flat values WebGL on Apple graphics writes a new index list for every single draw, and Safari then stops the page for its memory (34 GB after seven seconds)
export const VS = COMMON + `
layout(location=0) in uvec4 aP;layout(location=1) in vec2 aN;layout(location=2) in vec2 aT;layout(location=3) in vec4 aC;layout(location=4) in uvec4 aL;
#ifdef INST
layout(location=5) in vec4 iA;layout(location=6) in vec4 iB;layout(location=7) in vec4 iC;layout(location=8) in uvec4 iS;layout(location=9) in vec4 iT0;layout(location=10) in vec4 iT1;layout(location=11) in vec4 iT2;
uniform sampler3D uProbe;uniform vec4 uPr0,uPr1,uPr2;
#endif
uniform vec4 uB0,uB1;uniform vec2 uLS;
// centroid: at the edge of a triangle the values are read inside it. Without this, multisampling reads them beyond the edge, and thin folds (curtains, fringes) sparkle
centroid out vec3 vW,vN,vC,vL;centroid out vec2 vT;centroid out vec2 vU;out vec2 vI;centroid out vec3 vB;
vec3 oct(vec2 e){vec3 v=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y);if(v.y<0.)v.xz=(1.-abs(v.zx))*vec2(v.x>=0.?1.:-1.,v.z>=0.?1.:-1.);return normalize(v);}
// light on a surface with normal n from four stored numbers; this form (after Geomerics) stays positive, so the side away from a lamp keeps its true colour
float sh1(vec4 c,vec3 n){float l=length(c.yzw),r=min(l/max(c.x,1e-6),.98),q=.5+.5*dot(c.yzw,n)/max(l,1e-6),p=1.+2.*r,a=(1.-r)/(1.+r);return c.x*(a+(1.-a)*(p+1.)*pow(max(q,1e-4),p));}
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
void main(){
 int vM,vK;vB=vec3(0.);vec3 n=oct(aN);vT=aT*uB0.w;vC=lin(aC.rgb);
#ifndef INST
 uint w=aP.w;vM=int(w&1023u);if(vM==1023)vM=0x8000;vec3 p=uB0.xyz+vec3(uvec3(aP.x|((w>>10u&7u)<<16u),aP.y,aP.z|((w>>13u&7u)<<16u)))*uB1.x;
#else
 vec3 p=uB0.xyz+vec3(aP.xyz)/65535.*uB1.xyz;vM=int(aP.w);
#endif
#ifdef INST
 vB=vec3(iA.w,iB.w,iC.w);mat3 R=mat3(vec3(iA.x,iB.x,iC.x),vec3(iA.y,iB.y,iC.y),vec3(iA.z,iB.z,iC.z));p=vec3(dot(iA.xyz,p)+iA.w,dot(iB.xyz,p)+iB.w,dot(iC.xyz,p)+iC.w);
 mat3 K=mat3(cross(R[1],R[2]),cross(R[2],R[0]),cross(R[0],R[1]));n=normalize(K*n)*(dot(R[0],K[0])<0.?-1.:1.);
 if(vM>=0xff00){int s=vM-0xff00;vM=int(s==0?iS.x:s==1?iS.y:iS.z);vC*=lin((s==0?iT0:s==1?iT1:iT2).rgb);}
 vK=2;vec3 q=clamp((p+n*.12-uPr0.xyz)/uPr1.xyz,0.,1.)*(uPr2.xyz-1.)+.5;vec3 s=vec3(q.xy/uPr2.xy,0.);vec3 E;for(int k=0;k<3;k++){vec4 c=texture(uProbe,vec3(s.xy,(q.z+float(k)*uPr2.z)/(uPr2.z*4.)));E[k]=sh1(c,n);}vL=E;vU=vec2(aC.a,0.);
#else
 vK=aC.a>.5?1:0;if(vK==1){vU=vec2(float(aL.x|(aL.y<<8u)),float(aL.z|(aL.w<<8u)))/32.*uLS;vL=vec3(0.);}else{vL=vec3(aL.xyz)/255.*exp2(float(aL.w)-128.);vU=vec2(1.);}
#endif
 vI=vec2(vM,vK);vW=p;vN=n;gl_Position=uVP*vec4(p,1.);}`
export const FS = COMMON + SKY + `
centroid in vec3 vW,vN,vC,vL;centroid in vec2 vT;centroid in vec2 vU;in vec2 vI;centroid in vec3 vB;int vM,vK;uniform vec2 uFl;uniform vec4 uFq[8];uniform vec2 uFr[8];uniform sampler2D uGl;
uniform sampler2D uMat;uniform sampler2DArray uA,uNm;uniform sampler2D uLM;uniform sampler3D uProbe;uniform vec4 uPr0,uPr1,uPr2;uniform samplerCube uCube;uniform vec4 uCb0,uCb1,uCp;uniform sampler2DShadow uSh,uSh2;uniform sampler2D uPic;uniform vec4 uPicF;uniform vec4 uSq[36];uniform float uPass;uniform highp sampler2D uPort;uniform float uClip;
layout(location=0) out vec4 o;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}
vec2 h2(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
// laid pieces: id, distance to the joint, direction to it, rotated texture coordinates
void pattern(vec4 P,vec2 uv,out vec2 id,out float e,out vec2 ed,out vec2 t,out vec4 rot){
 int k=int(P.x+.5);float a=P.y,b=P.z;vec2 q;vec2 c;rot=vec4(1.,0.,0.,1.);t=uv;
 if(k==1){float r=floor(uv.y/a),x=uv.x/b+h1(vec2(r,7.))*9.,i=floor(x),f=x-i,j0=(h1(vec2(i,r))-.5)*.36,j1=(h1(vec2(i+1.,r))-.5)*.36;if(f<j0){i-=1.;j1=j0;j0=(h1(vec2(i,r))-.5)*.36;f+=1.;j1+=1.;}else if(f>1.+j1){i+=1.;j0=j1;j1=(h1(vec2(i+1.,r))-.5)*.36;f-=1.;j1+=1.;}else j1+=1.;id=vec2(i,r);vec2 d=vec2(min(f-j0,j1-f)*b,min(uv.y-r*a,(r+1.)*a-uv.y));e=min(d.x,d.y);ed=d.x<d.y?vec2(f-j0<j1-f?-1.:1.,0.):vec2(0.,uv.y-r*a<a*.5?-1.:1.);return;}
 if(k==2){q=uv/vec2(a,b);id=floor(q);c=fract(q);}
 else if(k==6||k==7){float r=floor(uv.y/a);q=vec2(uv.x/b+mod(r,2.)*.5,uv.y/a);if(k==7)q.x+=h1(vec2(r,3.))*.3;id=floor(q);c=fract(q);vec2 d=min(c,1.-c)*vec2(b,a);e=k==7?min(d.x,c.y*a):min(d.x,d.y);ed=d.x<(k==7?c.y*a:d.y)?vec2(c.x<.5?-1.:1.,0.):vec2(0.,c.y<.5||k==7?-1.:1.);return;}
 else if(k==5){float r=floor(uv.y/a);q=vec2(uv.x/b+h1(vec2(r,11.))*7.,uv.y/a);id=floor(q);c=fract(q);vec2 d=min(c,1.-c)*vec2(b,a);e=min(d.x,d.y);ed=d.x<d.y?vec2(c.x<.5?-1.:1.,0.):vec2(0.,c.y<.5?-1.:1.);return;}
 else if(k==3){float s=.70710678;vec2 p=vec2(uv.x+uv.y,uv.y-uv.x)*s/a;float n=floor(b/a+.5);vec2 i=floor(p);float m=mod(i.x-i.y,2.*n);vec2 l;if(m<n){id=vec2(i.x-m,i.y);l=p-id;rot=vec4(s,s,-s,s);id+=.25;}else{float j0=i.y-(2.*n-1.-m);id=vec2(i.x,j0);l=vec2(p.y-j0,p.x-i.x);rot=vec4(-s,s,s,s);id+=.75;}vec2 d=min(l,vec2(n,1.)-l)*a;e=min(d.x,d.y);vec2 g=d.x<d.y?vec2(l.x<n*.5?-1.:1.,0.):vec2(0.,l.y<.5?-1.:1.);ed=g.x*rot.xy+g.y*rot.zw;t=l*a;return;}
 else{float s=.70710678,bn=floor(uv.x/b),u=uv.x-bn*b,g=mod(bn,2.)<.5?1.:-1.,v=uv.y-g*u,w=a/s,r=floor(v/w);id=vec2(bn,r);float d1=(v-r*w)*s,d2=a-d1,dx=min(u,b-u);e=min(min(d1,d2),dx);ed=dx<min(d1,d2)?vec2(u<b*.5?-1.:1.,0.):(d1<d2?-1.:1.)*vec2(-g*s,s);rot=vec4(s,g*s,-g*s,s);t=vec2(u/s+h1(id)*3.,d1);return;}
 vec2 d=min(c,1.-c)*vec2(a,b);e=min(d.x,d.y);ed=d.x<d.y?vec2(c.x<.5?-1.:1.,0.):vec2(0.,c.y<.5?-1.:1.);}
float shadow2(vec3 p,vec3 n){vec4 s=uSVQ*vec4(p+n*.12,1.);vec3 c=s.xyz*.5+.5;if(any(lessThan(c,vec3(0.)))||any(greaterThan(c,vec3(1.))))return 1.;vec2 px=vec2(1./2048.);float a=h1(gl_FragCoord.xy)*6.283,r=0.;mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));const vec2 K[4]=vec2[4](vec2(-.33,-.79),vec2(.72,-.42),vec2(-.76,.3),vec2(.35,.68));for(int i=0;i<4;i++)r+=texture(uSh2,vec3(c.xy+R*K[i]*px*1.2,c.z-.0002));return r/4.;}
float shadow(vec3 p,vec3 n){vec4 s=uSVP*vec4(p+n*.035,1.);vec3 c=s.xyz*.5+.5;if(any(lessThan(c,vec3(0.)))||any(greaterThan(c,vec3(1.))))return shadow2(p,n);float r=0.;vec2 px=vec2(1./4096.);float a=h1(gl_FragCoord.xy)*6.283;mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));const vec2 K[8]=vec2[8](vec2(-.33,-.79),vec2(.62,-.62),vec2(-.86,.0),vec2(.13,-.18),vec2(.9,.22),vec2(-.42,.62),vec2(.25,.53),vec2(.58,.86));for(int i=0;i<8;i++)r+=texture(uSh,vec3(c.xy+R*K[i]*px*1.3,c.z-.00006));return r/8.;}
vec2 dfg(float r,float nv){vec4 k=r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(k.x*k.x,exp2(-9.28*nv))*k.x+k.y;return vec2(-1.04,1.04)*a+k.zw;}
// direct sun in a room: only where the ray to the sun leaves through one of the openings (stops light creeping through hairline gaps of the shadow map)
float sunIn(vec3 p){int n=int(uPr1.w+.5);if(n<1)return 1.;vec4 q=vec4(p,1.);for(int i=0;i<n;i++){float a=dot(q,uSq[i*3]),b=dot(q,uSq[i*3+1]),c=dot(q,uSq[i*3+2]),m=c<0.?.3:0.;if(c>-.8&&a>-m&&a<1.+m&&b>-m&&b<1.+m)return 1.;}return 0.;}
vec4 shL(vec3 p,float k){vec3 q=clamp((p-uPr0.xyz)/uPr1.xyz,0.,1.)*(uPr2.xyz-1.)+.5;return texture(uProbe,vec3(q.xy/uPr2.xy,(q.z+k*uPr2.z)/(uPr2.z*4.)));}
// winter evening: lamps on the front of the house, one at the foot of each tree of the avenues (uFl.y 1), the fir in its own light (uFl.y 2), and what falls on the ground
vec3 evening(vec3 p,vec3 n,float ao,float tr){vec3 s=vec3(0.);const vec3 warm=vec3(1.,.60,.29),pale=vec3(1.,.80,.56);
 if(uFl.y>2.5)return texture(uGl,clamp(vec2((p.x+62.)/124.,(p.z-24.)/240.),0.,1.)).rgb*.15*step(abs(p.x),62.)*step(24.,p.z)*step(p.z,264.);
 if(uFl.y>1.5)return vec3(.92,.62,.20)*ao*(.55+.45*n.y*n.y);
 if(uFl.y>.5){vec3 l=vB+vec3(-sign(vB.x)*.75,.15,.95)-p;float d=dot(l,l),c=max(dot(n,l)/sqrt(d),0.);s+=warm*(c*.8+.2)*(1.3/(d+.5)+.55/(1.+d*.035));}
 else{for(int i=0;i<8;i++){vec3 l=uFq[i].xyz-p;float d=dot(l,l),c=dot(n,l);if(c<=0.)continue;s+=mix(warm,pale,uFr[i].x)*uFq[i].w*c*inversesqrt(d)/(d+6.)*smoothstep(uFr[i].y,uFr[i].y+2.,p.y);}s*=(1.-smoothstep(.3,.75,n.y))*step(-3.,p.y)*mix(1.,.5,tr);}
 vec2 g=vec2((p.x+62.)/124.,(p.z-24.)/240.);if(g.x>0.&&g.x<1.&&g.y>0.&&g.y<1.&&p.y>-2.)s+=texture(uGl,g).rgb*(.35+.65*max(n.y,0.))*exp(-max(p.y+1.05,0.)/1.4);
 return s*ao;}
void main(){vM=int(vI.x+.5);vK=int(vI.y+.5);if(uClip>.5&&gl_FragCoord.z<texelFetch(uPort,ivec2(gl_FragCoord.xy),0).r)discard;
 vec3 V=uEye.xyz-vW;float dist=length(V);V/=dist;vec3 N=normalize(vN);bool bk=dot(N,V)<0.&&!gl_FrontFacing;if(bk)N=-N;
 bool pic=vM>=0x8000;int mi=pic?int(uPicF.y):vM;vec4 m0=texelFetch(uMat,ivec2(mi,0),0),m1=texelFetch(uMat,ivec2(mi,1),0),m2=texelFetch(uMat,ivec2(mi,2),0),m3=texelFetch(uMat,ivec2(mi,3),0);float trans=max(m3.w,0.),emis=max(-m3.w,0.);
 vec3 alb=m0.rgb*vC;float rough=m1.y,metal=m1.z,occ=1.;vec2 uv=vT,dx=dFdx(vT),dy=dFdy(vT);vec2 bump=vec2(0.);float fw=max(length(dx),length(dy));
 vec3 dpx=dFdx(vW),dpy=dFdy(vW);vec3 T,B;{vec3 a=cross(dpy,N),b=cross(N,dpx);T=a*dx.x+b*dy.x;B=a*dx.y+b*dy.y;float l=max(dot(T,T),dot(B,B));l=l>0.?inversesqrt(l):0.;T*=l;B*=l;}
 float cut=1.;vec2 tu=uv;vec4 rot=vec4(1.,0.,0.,1.);
 if(m2.x>.5&&!pic){vec2 id,ed;float e;pattern(m2,uv,id,e,ed,tu,rot);float j=max(m2.w,1e-4),w=max(j,fw*.75),g=1.-smoothstep(w*.35,w,e),f=j/w;vec2 r=h2(id);float far=1.-smoothstep(.12,.5,fw/min(m2.y,m2.z));alb*=1.+(r.x-.5)*2.*m3.x*far;alb*=1.-.55*g*f;occ*=1.-.5*g*f;bump+=ed*(1.-smoothstep(j*.6,j*2.4+fw*.5,e))*.5*f*far*m1.w;tu+=r*7.;rough=clamp(rough+(r.y-.5)*.08,.02,1.);if(m0.w>6.5&&m0.w<8.5){tu=tu.yx;rot=rot.zwxy;}}
 float iv=1./m1.x;vec2 s=tu*iv;vec2 gx=vec2(dot(dx,rot.xy),dot(dx,rot.zw))*iv,gy=vec2(dot(dy,rot.xy),dot(dy,rot.zw))*iv;
 if(pic){vec4 t=texture(uPic,vT);alb=t.rgb*vC;if(uPicF.x>.5&&t.a<.5)discard;}else{vec4 t=textureGrad(uA,vec3(s,m0.w),gx,gy);if(m2.x<-.5){cut=clamp((t.a-.42)/max(fwidth(t.a),.004)+.5,0.,1.);if(cut<.03)discard;}alb*=t.rgb*2.;}
 vec3 nt=textureGrad(uNm,vec3(pic?vT*uPicF.zw*iv:s,m0.w),gx,gy).rgb;vec2 nb=(nt.xy*2.-1.)*m1.w;nb=rot.xy*nb.x+rot.zw*nb.y;bump+=nb;rough=clamp(rough+(nt.z-.5)*.7,.03,1.);
 if(bk)bump=-bump;vec3 n=normalize(N+T*bump.x+B*bump.y);float nv=max(dot(n,V),.02);
 // baked light, bent by the bump through the probe grid
 vec3 E;float ao=1.;vec4 sl=shL(vW+N*.15,3.);if(vK==1)E=texture(uLM,vU).rgb;else{E=vL;if(vK==2){float a=max(vU.x,.05);ao=trans>0.?mix(1.,a,.4):a;/* light goes to and fro between petals, folds and mouldings: a / (1 - colour (1 - a)) */E*=a/(1.-min(alb*(1.-metal)*(1.+trans*.6),vec3(.88))*(1.-a));/* a sheet seen from behind takes the light of that side */if(bk){float q=2.*dot(sl.yzw,N);E*=clamp((sl.x+q)/max(sl.x-q,sl.x*.15),.4,2.5);}}}float e0=sl.x+2.*dot(sl.yzw,N),e1=max(sl.x+2.*dot(sl.yzw,n),sl.x*.1),kb=smoothstep(.15,.6,e0/max(sl.x,1e-6));e0=max(e0,sl.x*.15);E*=mix(1.,clamp(e1/max(e0,1e-6),.35,1.9),kb);E*=occ;
 if(uFl.x>0.){float oc=vK==2?ao:pow(clamp(dot(E,vec3(.25,.5,.25))/max(e0,1e-5),.25,1.1),.7);E*=1.-.62*uFl.x;E+=evening(vW,n,oc*occ,trans)*uFl.x;}/* by lamplight the rest looks darker to a camera */
 vec3 dif=E;float lum=dot(E,vec3(.25,.5,.25));
 // direct sun
 vec3 sunS=vec3(0.);float nl=dot(n,uSunD.xyz);float snl=trans>0.?abs(nl):max(nl,0.);if(uSunC.w>0.&&uPr0.w>0.&&snl>0.&&(dot(N,uSunD.xyz)>0.||trans>0.)){float sh=sunIn(vW);if(sh>0.)sh=shadow(vW,N);if(trans>0.&&vK==2)sh*=mix(.3,1.,smoothstep(.2,.7,ao));vec3 ls=uSunC.rgb*sh*snl*(uKd.w>.5?1.-.8*uFl.x:1.)/* the moon steps back behind the lamps */;dif+=ls*.3183*(nl<0.?trans:1.);vec3 H=normalize(V+uSunD.xyz);float a=max(rough*rough,.004),nh=max(dot(n,H),0.),d=nh*nh*(a*a-1.)+1.;sunS=ls*min(a*a/(3.14159*d*d)*.25/max(.1,max(snl,nv)),40.);}
 if(trans>0.){float eb=max(sl.x-2.*dot(sl.yzw,n),0.);dif+=E*trans*eb/max(e0,1e-6)*.7;if(trans>.45)dif=mix(dif,vec3(lum),.5)+(uPass>1.5?vec3(.60,.70,.78)*(.35+.45*nv):vec3(.84,.79,.70)*(.32+.36*nv))*uKd.rgb;}
 vec3 F0=mix(vec3(.08*m3.y),alb,metal);vec2 ab=dfg(rough,nv);vec3 F=F0*ab.x+ab.y;
 // room reflections, box corrected
 vec3 R=reflect(-V,n);R=normalize(mix(R,n,rough*rough*.6));vec3 cr=R;if(uCp.w>0.){vec3 a=(uCb1.xyz-vW)/R,b=(uCb0.xyz-vW)/R,mx=max(a,b);float d=min(min(mx.x,mx.y),mx.z);cr=vW+R*max(d,.2)-uCp.xyz;}
 vec3 rf=textureLod(uCube,cr,rough<.045&&metal>.9?0.:sqrt(rough)*5.5).rgb;float ro=clamp(lum/max(uCb0.w,1e-5),.06,2.2);ro=mix(ro,1.,.35*(1.-rough));rf*=mix(1.,ro,smoothstep(.08,.5,rough))*mix(1.,ao*occ,.8);
 vec3 c=alb*(1.-metal)*dif+rf*F+sunS*F0*(1.+4.*pow(1.-nv,5.));c+=alb*dif*m3.z*pow(1.-nv,3.)*1.4;
 if(emis>0.)c+=alb*emis*uP0.z*(vK==2||true?1.:0.);
 float alpha=cut;
 if(uPass>1.5){if(m1.z<.5&&trans<=0.){float f=.04+.96*pow(1.-nv,5.);bool outd=uP1.w>.5;c=rf*f*1.6+sunS*.04;alpha=clamp(f*1.6+(outd?.12:.02),0.,1.);if(outd){vec3 sk=skyBase(R,uSunD.xyz)*uKd.rgb;c=mix(c,sk*(f*1.5+.05)+vec3(.012,.014,.015)*uKd.rgb,.85);alpha=.62;}o=vec4(safe(c*uP0.x),alpha);return;}alpha=.56;c*=alpha;}
 if(uP1.y>0.){float f=1.-exp(-dist*uP1.y);vec3 hz=vec3(1.02,1.26,1.50)*uKd.rgb*(1.-.8*uP0.w);c=mix(c,hz*alpha,f*f*(3.-2.*f)*.9);}
 int dbg=int(uP1.x+.5);if(dbg==1)c=(n*.5+.5)*.8/uP0.x;else if(dbg==2)c=E;else if(dbg==3)c=alb*max(.2,nv)/uP0.x;else if(dbg==4)c=rf;else if(dbg==5)c=vec3(float(vK==0),float(vK==1),float(vK==2))*max(.2,nv)*.5/uP0.x;else if(dbg==6)c=(bk?vec3(1.,0.,1.):vec3(.5))*max(.2,nv)/uP0.x;
 o=vec4(safe(c*uP0.x),alpha);}`
export const VSD = COMMON + `
layout(location=0) in uvec4 aP;
#ifdef INST
layout(location=2) in vec2 aT;layout(location=8) in uvec4 iS;out vec2 vT;out float vI;
layout(location=5) in vec4 iA;layout(location=6) in vec4 iB;layout(location=7) in vec4 iC;
#endif
uniform vec4 uB0,uB1;void main(){
#ifndef INST
uint w=aP.w;vec3 p=uB0.xyz+vec3(uvec3(aP.x|((w>>10u&7u)<<16u),aP.y,aP.z|((w>>13u&7u)<<16u)))*uB1.x;
#else
vec3 p=uB0.xyz+vec3(aP.xyz)/65535.*uB1.xyz;
vT=aT*uB0.w;int vM=int(aP.w);if(vM>=0xff00){int s=vM-0xff00;vM=int(s==0?iS.x:s==1?iS.y:iS.z);}vI=float(vM);p=vec3(dot(iA.xyz,p)+iA.w,dot(iB.xyz,p)+iB.w,dot(iC.xyz,p)+iC.w);
#endif
gl_Position=uSVP*vec4(p,1.);}`
export const VQ3 = COMMON + `layout(location=0) in vec3 aQ;void main(){gl_Position=uVP*vec4(aQ,1.);}`
// the picture of what lies behind a window, drawn in it as long as the room itself is not
export const VW = COMMON + `layout(location=0) in vec3 aQ;layout(location=1) in vec2 aU;layout(location=2) in vec4 aR;out vec2 u;out vec3 w;out vec4 r;void main(){u=aU;r=aR;w=aQ;gl_Position=uVP*vec4(aQ,1.);}`
export const FW = COMMON + `in vec2 u;in vec3 w;in vec4 r;uniform sampler2D uW;uniform highp sampler2D uPort;uniform float uClip;layout(location=0) out vec4 o;
void main(){if(uClip>.5&&gl_FragCoord.z<texelFetch(uPort,ivec2(gl_FragCoord.xy),0).r)discard;vec2 s=vec2(textureSize(uW,0)),q=clamp(u,r.xy+1.,r.zw-1.);vec3 c=texture(uW,q/s).rgb*uKd.rgb+texture(uW,(q+vec2(0.,s.y*.5))/s).rgb*uP0.z;
if(uP1.y>0.){float f=1.-exp(-length(uEye.xyz-w)*uP1.y);c=mix(c,vec3(1.02,1.26,1.50)*uKd.rgb,f*f*(3.-2.*f)*.9);}o=vec4(safe(c*uP0.x),1.);}`
export const VQS = COMMON + `layout(location=0) in vec3 aQ;void main(){gl_Position=uSVP*vec4(aQ,1.);}`
export const FSD = COMMON + `
#ifdef INST
in vec2 vT;in float vI;uniform sampler2D uMat;uniform sampler2DArray uA;
#endif
void main(){
#ifdef INST
int vM=int(vI+.5);if(vM<0x8000){vec4 m0=texelFetch(uMat,ivec2(vM,0),0),m1=texelFetch(uMat,ivec2(vM,1),0),m2=texelFetch(uMat,ivec2(vM,2),0);if(m2.x<-.5&&texture(uA,vec3(vT/m1.x,m0.w)).a<.4)discard;}
#endif
}`
export const VQ = `#version 300 es
out vec2 u;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);u=p*.5+.5;gl_Position=vec4(p,1.,1.);}`
export const FSKY = COMMON + SKY + `
in vec2 u;uniform mat4 uIVP;layout(location=0) out vec4 o;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*37.);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=0.,w=.5;for(int i=0;i<6;i++){a+=w*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;w*=.5;}return a;}
void main(){vec4 a=uIVP*vec4(u*2.-1.,1.,1.);vec3 d=normalize(a.xyz/a.w-uEye.xyz);vec3 c=skyBase(d,uSunD.xyz);if(uKd.w<.5)/* the picture of the sky is deeper than its light, as a camera shows it */c*=mix(vec3(.86,.93,1.),vec3(.30,.50,.84),smoothstep(-.02,.75,d.y));if(d.y>.01){vec2 p=d.xz/(d.y+.12)*1.5+uP0.y*.002;float f=fb(p+3.),k=smoothstep(.50,.78,f)*smoothstep(.01,.16,d.y),g=fb(p*1.9+vec2(f)*.6-uSunD.xz*.35);vec3 cl=mix(vec3(3.9,3.8,3.65),vec3(1.95,2.06,2.2),smoothstep(.42,.75,g));c=mix(c,cl,k*.88*(1.-.93*uP0.w));}float m=max(dot(d,uSunD.xyz),0.);if(uKd.w<.5)c+=vec3(1.,.9,.7)*smoothstep(.99991,.99996,m)*60.;
 else{c*=.55+.45*smoothstep(-.1,.5,1.-d.y);vec3 a=abs(d);vec2 q=a.x>a.y&&a.x>a.z?d.yz/a.x:a.y>a.z?d.xz/a.y:d.xy/a.z;q=(q+3.)*90.;vec2 i=floor(q),f=fract(q)-.5;float s=h(i+17.3),z=h(i*1.7+5.1);f-=(vec2(h(i+3.3),h(i+9.7))-.5)*.7;c+=vec3(.9,.95,1.)*step(.93,s)*pow(z,5.)*smoothstep(.09,.02,length(f))*30.*smoothstep(.0,.25,d.y);
  float r=acos(min(m,1.))/.0125;if(r<1.2){vec3 e=normalize(cross(uSunD.xyz,vec3(0.,1.,0.))),v=cross(e,uSunD.xyz);vec2 k=vec2(dot(d,e),dot(d,v))/.0125;float sea=smoothstep(.42,.68,fb(k*1.7+4.));c=mix(c,vec3(26.,25.,22.)*(1.-.42*sea)*(1.-.25*r*r),smoothstep(1.03,.97,r));}c+=vec3(1.6,1.7,1.9)*exp(-r*.55)*.8;}c=mix(c,vec3(1.62,1.86,2.08),smoothstep(.10,-.01,d.y)*.7*(1.-uP0.w));
 // evening sky of the photograph: deep blue, long dark banks of cloud, almost black over the hills
 if(uP0.w>0.){vec2 az=normalize(d.xz+1e-5);float f=fb(vec2(az.x*2.3+uP0.y*.0006,d.y*13.+az.y*1.3+az.x*az.y*.6)+5.),b=smoothstep(.40,.66,f)*smoothstep(.75,.25,d.y);vec3 e=c*mix(vec3(.44,.46,.54),vec3(.46,.55,.80),smoothstep(.0,.5,d.y))*mix(1.,.30,b)*mix(.38,1.,smoothstep(-.02,.20,d.y));c=mix(c,e,uP0.w);}c*=uKd.rgb;if(int(uP1.x+.5)>0&&int(uP1.x+.5)!=2)c=vec3(.25)/uP0.x;o=vec4(min(c*uP0.x,vec3(180.)),1.);}`
export const FDOWN = `#version 300 es
precision highp float;in vec2 u;uniform sampler2D t;uniform vec4 k;out vec4 o;vec3 g(vec2 p){vec3 c=texture(t,p).rgb;if(k.z>0.){uvec3 b=floatBitsToUint(c)&0x7fffffffu;if(b.x>=0x7f800000u||b.y>=0x7f800000u||b.z>=0x7f800000u)return vec3(0.);c=clamp(c,0.,200.);float l=max(c.r,max(c.g,c.b));c*=smoothstep(k.z,k.z*3.5,l)/(1.+l*.03);}return c;}void main(){vec2 p=k.xy;vec3 a=g(u+p*vec2(-1,-1))+g(u+p*vec2(1,-1))+g(u+p*vec2(-1,1))+g(u+p*vec2(1,1));vec3 b=g(u)*4.+g(u+p*vec2(-2,0))+g(u+p*vec2(2,0))+g(u+p*vec2(0,-2))+g(u+p*vec2(0,2));o=vec4(a*.125+b*.0625,1.);}`
export const FUP = `#version 300 es
precision highp float;in vec2 u;uniform sampler2D t;uniform vec4 k;out vec4 o;void main(){vec2 p=k.xy;vec3 c=texture(t,u).rgb*4.;c+=(texture(t,u+vec2(p.x,0)).rgb+texture(t,u-vec2(p.x,0)).rgb+texture(t,u+vec2(0,p.y)).rgb+texture(t,u-vec2(0,p.y)).rgb)*2.;c+=texture(t,u+p).rgb+texture(t,u-p).rgb+texture(t,u+vec2(p.x,-p.y)).rgb+texture(t,u+vec2(-p.x,p.y)).rgb;o=vec4(c/16.*k.z,1.);}`
// one side (f) of a cube of reflections drawn over another one: see fade in engine.js
export const FCUBE = `#version 300 es
precision highp float;in vec2 u;uniform highp samplerCube uCube;uniform int f;out vec4 o;void main(){vec2 p=u*2.-1.;vec3 d=f==0?vec3(1.,-p.y,-p.x):f==1?vec3(-1.,-p.y,p.x):f==2?vec3(p.x,1.,p.y):f==3?vec3(p.x,-1.,-p.y):f==4?vec3(p.x,-p.y,1.):vec3(-p.x,-p.y,-1.);o=textureLod(uCube,d,0.);}`
// smooths the edges of the finished picture (after FXAA by T. Lottes). Multisampling averages before the tone curve, so an edge against a lamp or a window stays jagged without it
export const FAA = `#version 300 es
precision highp float;in vec2 u;uniform sampler2D t;uniform vec4 k;out vec4 o;float L(vec3 c){return dot(c,vec3(.299,.587,.114));}
void main(){vec2 p=k.xy;vec3 m=texture(t,u).rgb;float a=L(texture(t,u+p*vec2(-1,-1)).rgb),b=L(texture(t,u+p*vec2(1,-1)).rgb),c=L(texture(t,u+p*vec2(-1,1)).rgb),d=L(texture(t,u+p).rgb),e=L(m),lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d)));
 if(hi-lo<max(.03,hi*.09)){o=vec4(m,1.);return;}
 vec2 r=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float q=max((a+b+c+d)*.03125,.0078125);r=clamp(r/(min(abs(r.x),abs(r.y))+q),-8.,8.)*p;
 vec3 A=.5*(texture(t,u-r/6.).rgb+texture(t,u+r/6.).rgb),B=A*.5+.25*(texture(t,u-r*.5).rgb+texture(t,u+r*.5).rgb);float l=L(B);o=vec4(l<lo||l>hi?A:B,1.);}`
export const FTONE = `#version 300 es
precision highp float;in vec2 u;uniform sampler2D t,b;uniform vec3 w;uniform vec4 k;out vec4 o;
vec3 agx(vec3 v){const mat3 A=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);v=A*max(v,vec3(1e-7));v=clamp((log2(v)+12.47393)/(4.026069+12.47393),0.,1.);vec3 x2=v*v,x4=x2*x2;v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
 float l=dot(v,vec3(.2126,.7152,.0722));v=pow(max(v,vec3(0.)),vec3(1.2+k.x));v=l+(v-l)*(1.26+k.y);const mat3 I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);return I*v;}
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
void main(){vec3 c=texture(t,u).rgb;if(k.w<.5){c+=texture(b,u).rgb*.055;vec2 d=u-.5;c*=1.-.32*dot(d,d);c=agx(c*w);}c=clamp(c,0.,1.);if(k.w>.5)c=pow(c,vec3(1./2.2));c+=(h(gl_FragCoord.xy+k.z)-.5)/255.*1.5;o=vec4(c,1.);}`
