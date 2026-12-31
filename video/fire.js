// fire.js : the fires of the film. Flames are a glowing volume, drawn as many thin slices that face the camera, so logs and firedogs stand in them properly;
// embers glow in the cracks of the logs and in the bed under them, sparks rise, and the light on what stands near a hearth moves with its flames (FIRELIGHT, put into the page's shader by shoot.mjs)
const NOISE = `
float hh(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=p-i;f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}`
const VS = `#version 300 es
precision highp float;layout(location=0) in vec3 aP;layout(location=1) in vec3 aQ;uniform mat4 uVP;out vec3 q;void main(){q=aQ;gl_Position=uVP*vec4(aP,1.);}`
// q: place in the fire in metres: x along the hearth, y up, z towards the room. uS: time, seed, height of the flames, half the width ; uG: strength, thickness of a slice, kind
const FS = `#version 300 es
precision highp float;in vec3 q;uniform vec4 uS,uG;uniform vec3 uW;out vec4 o;` + NOISE + `
void main(){float t=uS.x,sd=uS.y,H=uS.z,W=uS.w;
 if(uG.z>1.5){float d=length(q.xy);o=vec4(vec3(1.,.42,.10)*exp(-d*d*5.)*q.z*uG.x*uW,0.);return;}
 if(uG.z>.5){ // embers: a net of glowing cracks, breathing slowly
  vec3 p=q*vec3(34.,34.,34.)+sd*7.;float a=vn(p*.55),b=vn(p+a*2.5),r=1.-abs(2.*b-1.),c=pow(r,7.)*1.5+pow(max(vn(p*.42+3.)*1.5-.62,0.),2.)*1.6;
  float br=.55+.75*vn(vec3(q.xz*7.,t*.7+sd))+.25*vn(vec3(q.xz*16.,t*2.6+sd)),m=smoothstep(1.,.45,abs(q.x)/W);c*=br*m*smoothstep(.21,.03,q.y)*uG.w;
  o=vec4(mix(vec3(1.,.13,.012),vec3(1.,.42,.07),clamp(c*.8,0.,1.))*c*uG.x*uW,0.);return;}
 vec3 p=q/H;float y=p.y,w=W/H;if(y<0.||y>1.25||abs(p.x)>w*1.35)discard;
 float lift=smoothstep(.02,.7,y);vec3 a=p*vec3(2.6,1.5,2.6)-vec3(0.,t*1.75,0.)+sd*13.;vec2 bend=vec2(vn(a),vn(a+31.7))-.5;vec3 b=p*vec3(6.,3.2,6.)-vec3(0.,t*2.7,0.)+sd*5.;vec2 curl=vec2(vn(b),vn(b+17.3))-.5;p.xz+=bend*.50*lift+curl*.17*smoothstep(0.,.35,y);
 float s=0.,top=0.;for(int i=0;i<7;i++){float k=float(i),e=(k/6.-.5)*2.,h1=vn(vec3(k*9.1,t*.95+sd*3.,sd)),h2=vn(vec3(k*5.3+40.,t*2.6,sd)),h=(.42+.62*h1+.16*h2)*(1.-.42*e*e);vec2 c=vec2(e*w*.80+(vn(vec3(k,t*.4,sd+9.))-.5)*.10,(mod(k,2.)-.5)*.13);float v=y/h;if(v>1.)continue;float r=(.070+.085*sqrt(clamp(v*5.,0.,1.)))*pow(1.-v,.62)+.012;vec2 d=(p.xz-c)/r;float g=exp(-dot(d,d)*1.1);s+=g;top=max(top,g*v);}
 if(s<.03)discard;
 vec3 f=p*vec3(9.,3.6,9.)-vec3(0.,t*3.3,0.)+sd;float n=vn(f)*.55+vn(f*vec3(2.1,1.9,2.1)-vec3(0.,t*2.,0.))*.29+vn(f*vec3(4.3,3.4,4.3)-vec3(0.,t*3.,0.))*.16;
 float x=min(s,1.15)-n*(.42+.95*smoothstep(.1,1.,y));float d=smoothstep(.0,.50,x);if(d<=0.)discard;
 float heat=clamp(d*1.05-y*.42+.10,0.,1.);vec3 c=mix(vec3(1.,.085,.004),vec3(1.,.23,.014),smoothstep(.05,.45,heat));c=mix(c,vec3(1.,.42,.055),smoothstep(.45,1.,heat));
 float I=d*(.22+1.5*heat*heat)*(.35+1.3*smoothstep(.62,.30,n));I*=smoothstep(0.,.07,y)*.85+.15;c+=vec3(.02,.05,.16)*smoothstep(.12,0.,y)*(1.-heat); // a breath of blue at the foot
 o=vec4(c*I*uG.x*uG.y/H*uW,0.);}`
export const FIRELIGHT = `
 for(int i=0;i<6;i++){if(uFire[i].w==0.)break;vec3 fl=uFire[i].xyz-vW;float fd=dot(fl,fl);if(fd>30.)continue;float fc=max(dot(n,fl)*inversesqrt(fd),0.)*.85+.15,fs=clamp(uFireS[i].x*fc/(fd+.2)/max(dot(E,vec3(.25,.5,.25)),1e-4),0.,.85)*smoothstep(30.,8.,fd);E*=(1.+fs*uFire[i].w*vec3(1.,.94,.86))*mix(vec3(1.),uFireS[i].yzw,fs);}`
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) }, sm = (t, s) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return hash(i * 1.7 + s * 57) * (1 - u) + hash((i + 1) * 1.7 + s * 57) * u }
export class Fires {
  constructor (E) { this.E = E; this.t = 0; this.k = 1; const g = E.g; this.all = []
    for (const z of E.zones) for (const i of z.inst) { const L = E.libs[i.h]; if (L && L.key.startsWith('xlogs|')) this.all.push({ z, m: i.m, w: +L.key.split('|')[1], s: this.all.length + 1 }) }
    for (const f of this.all) { f.H = f.w > .8 ? (f.w > 1.1 ? 1.3 : 1.05) : .62; f.W = f.w * .5; const m = f.m; f.at = (x, y, z) => [0, 1, 2].map(k => m[k] * x + m[3 + k] * y + m[6 + k] * z + m[9 + k]); f.c = f.at(0, .32, .1) }
    this.p = E.prog(VS, FS); this.va = g.createVertexArray(); this.vb = g.createBuffer(); g.bindVertexArray(this.va); g.bindBuffer(g.ARRAY_BUFFER, this.vb); for (const i of [0, 1]) { g.enableVertexAttribArray(i); g.vertexAttribPointer(i, 3, g.FLOAT, false, 24, i * 12) } g.bindVertexArray(null)
    // the shells of the three logs and the bed, once for each fire: the same places as in xmas.js, logs()
    for (const f of this.all) { const v = [], w = f.w; for (const [y, z, a, r0] of [[.09, .08, .06, .075], [.1, -.12, -.1, .08], [.22, -.01, .16, .065]]) { const r = r0 * 1.07, n = 14, P = (u, k) => { const q = u * w / 2 * .97, t = k / n * Math.PI * 2, b = Math.cos(t) * r + (1 - u * u) * .012, c = Math.sin(t) * r + (1 - u * u) * .01; return [q * Math.cos(a) + c * Math.sin(a), y + b, z - q * Math.sin(a) + c * Math.cos(a)] }; for (let i = 0; i < 6; i++) for (let k = 0; k < n; k++) { const A = P(i / 3 - 1, k), B = P((i + 1) / 3 - 1, k), C = P((i + 1) / 3 - 1, k + 1), D = P(i / 3 - 1, k + 1); for (const q of [A, B, C, A, C, D]) v.push(...f.at(...q), ...q) } }
      for (let i = 0; i < 24; i++) { const e = k => [Math.cos(k / 24 * 6.2832) * w * .47, .014, Math.sin(k / 24 * 6.2832) * .2]; for (const q of [[0, .036, 0], e(i), e(i + 1)]) v.push(...f.at(...q), ...q) } f.em = new Float32Array(v) } }
  // how bright a fire is at a moment, 1 on average
  flick (f, t) { const s = f.s; return 1 + .34 * (sm(t * 2.3, s) - .5) + .30 * (sm(t * 5.1, s + 40) - .5) + .16 * (sm(t * 11, s + 80) - .5) }
  lights (eye) { const L = this.all.map(f => [f, Math.hypot(...f.c.map((v, k) => v - eye[k]))]).filter(a => a[1] < 24).sort((a, b) => a[1] - b[1]).slice(0, 6), a = new Float32Array(24), b = new Float32Array(24); L.forEach(([f], i) => { const j = .012 * Math.sin(this.t * 9 + f.s), k = this.flick(f, this.t) - 1; a.set([f.c[0] + j, f.c[1], f.c[2] + j, k * this.k || 1e-6], i * 4); b.set([this.glow * f.w, ...(this.E.wb || [1, 1, 1]).map(v => 1 / v)], i * 4) }); /* by the fire things keep its warm colour */ return [a, b] }
  draw (VP, eye, set, exp, cap) { const g = this.E.g, u = this.p.u, L = this.all.filter(f => set.includes(f.z) && f.z.state === 2 && Math.hypot(...f.c.map((v, k) => v - eye[k])) < 60); if (!L.length) return
    g.useProgram(this.p.p); g.uniformMatrix4fv(u.uVP, false, VP); { const w = this.E.wb || [1, 1, 1]; g.uniform3f(u.uW, 1 / w[0], 1 / w[1], 1 / w[2]) } /* the picture's white balance must not take the red out of the fire */ g.bindVertexArray(this.va); g.bindBuffer(g.ARRAY_BUFFER, this.vb); g.enable(g.DEPTH_TEST); g.depthMask(false); g.disable(g.CULL_FACE); g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE); const t = this.t, S = cap ? .4 : 1
    const go = (v, f, k, th, kind, heat = 1) => { g.bufferData(g.ARRAY_BUFFER, v, g.DYNAMIC_DRAW); g.uniform4f(u.uS, t + f.s * 17.3, f.s, f.H, f.W); g.uniform4f(u.uG, k * S, th, kind, heat); g.drawArrays(g.TRIANGLES, 0, v.length / 6) }
    for (const f of L) { const F = this.flick(f, t); go(f.em, f, 1.7, 0, 1, .75 + .35 * F)
      let d = [f.c[0] - eye[0], f.c[2] - eye[2]]; const l = Math.hypot(...d) || 1; d = d.map(v => v / l); const s = [-d[1], d[0]], m = f.m, R = Math.hypot(f.W * 1.35, .3), hw = R, N = cap ? 10 : Math.round(Math.max(20, Math.min(44, 130 / l))), v = [], c = f.at(0, .06, 0), inv = p => { const x = p.map((q, k) => q - m[9 + k]); return [0, 3, 6].map(o => m[o] * x[0] + m[o + 1] * x[1] + m[o + 2] * x[2]) }
      for (let i = N - 1; i >= 0; i--) { const z = ((i + .5) / N * 2 - 1) * R, P = (a, y) => [c[0] + d[0] * z + s[0] * a * hw, c[1] + y, c[2] + d[1] * z + s[1] * a * hw], A = [P(-1, 0), P(1, 0), P(1, f.H * 1.25), P(-1, f.H * 1.25)]; for (const k of [0, 1, 2, 0, 2, 3]) { const q = inv(A[k]); q[1] -= .06; v.push(...A[k], ...q) } }
      go(new Float32Array(v), f, 7 * (.8 + .2 * F), 2 * R / N, 0)
      if (!cap) { const w = []; for (let i = 0; i < 12; i++) { const T = .9 + hash(i * 3.1 + f.s) * .9, n = Math.floor(t / T + hash(i + f.s * 9)), a = (t / T + hash(i + f.s * 9)) - n, r = k => hash(n * 7.7 + i * 13 + k * 3.3 + f.s); if (r(0) > .38) continue; const x = (r(1) - .5) * f.W * 1.3 + .06 * Math.sin(a * 9 + r(2) * 6) * a, y = .15 + a * f.H * (1.1 + r(3) * .5), z = (r(4) - .5) * .14, p = f.at(x, y, z), up = .0055 + .004 * r(5), b = (1 - a) * Math.min(1, a * 8) * 9; const Q = (i, j) => [p[0] + s[0] * i * .0035, p[1] + j * up, p[2] + s[1] * i * .0035, i, j, b]; w.push(...Q(-1, -1), ...Q(1, -1), ...Q(1, 1), ...Q(-1, -1), ...Q(1, 1), ...Q(-1, 1)) } if (w.length) go(new Float32Array(w), f, 1, 0, 2) } }
    g.disable(g.BLEND); g.depthMask(true); g.enable(g.CULL_FACE); g.bindVertexArray(null) }
}
