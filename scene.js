// 3Dの部屋: アクリルのレコードプレーヤー、真空管アンプ、ジャケット。index.html の bgmState() を見て動く
import * as T from 'three';
import {RoomEnvironment} from './lib/RoomEnvironment.js';
import {RoundedBoxGeometry as RB} from './lib/RoundedBoxGeometry.js';
const stage=document.getElementById('stage'),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const R=new T.WebGLRenderer({antialias:true,powerPreference:'low-power'});const room=document.createElement('div');room.id='room';room.append(R.domElement);document.body.prepend(room);
R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=.92;R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.shadowMap.autoUpdate=false;
const S=new T.Scene();S.background=new T.Color('#e8c491');S.environment=new T.PMREMGenerator(R).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.42;
const cam=new T.PerspectiveCamera(30,1.6,.4,40);
const V=(x,y,z)=>new T.Vector3(x,y,z),M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.6,...o}),P=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.12,clearcoat:1,clearcoatRoughness:.08,...o});
const add=(g,m,x=0,y=0,z=0,p=S,sh=1)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=!!sh;o.receiveShadow=true;p.add(o);return o},cyl=(a,b,h,n=64)=>new T.CylinderGeometry(a,b,h,n);
const canvas=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const gold=M('#d9a55c',{metalness:1,roughness:.24}),steel=M('#d8d4cb',{metalness:1,roughness:.28});
const acryl=(c='#ffffff',o=.36)=>P(c,{transparent:true,opacity:o,depthWrite:false,side:T.DoubleSide,envMapIntensity:1.5});
// 部屋: 壁・木の机・窓からの日差し
add(new T.PlaneGeometry(40,18),M('#e8bf87',{roughness:.95}),0,6,-5.2,S,0);
const wood=canvas(2048,2048,(g,w,h)=>{g.scale(2,2);w=h=1024;g.fillStyle='#d3a673';g.fillRect(0,0,w,h);for(let i=0;i<520;i++){const y=Math.random()*h,a=Math.random();g.strokeStyle=a<.5?`rgba(134,84,44,${.05+a*.13})`:`rgba(255,226,180,${.04+a*.07})`;g.lineWidth=.6+Math.random()*2.6;g.beginPath();for(let x=0;x<=w;x+=64)g.lineTo(x,y+Math.sin(x/170+i)*3.5);g.stroke()}});wood.wrapS=wood.wrapT=T.RepeatWrapping;wood.repeat.set(2.4,1.5);
const desk=add(new T.PlaneGeometry(30,17),M('#ffffff',{map:wood,roughness:.42}),0,0,2.8,S,0);desk.rotation.x=-Math.PI/2;
S.add(new T.HemisphereLight('#ffe9c8','#b9793f',.55));
const sun=new T.DirectionalLight('#ffc67c',4.6);sun.position.set(-7,7.5,8.5);sun.target.position.set(.6,.6,-1.6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-9,right:9,top:8,bottom:-8,near:1,far:26});sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;sun.shadow.radius=5;S.add(sun,sun.target);
{const no=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false}),w=new T.Group();w.position.copy(sun.position).lerp(sun.target.position,.24);w.lookAt(sun.position);S.add(w);
 for(const x of[-5.4,-1.9,1.6,5.1])add(new T.BoxGeometry(.2,14,.1),no,x,0,0,w);for(const y of[-3.4,.4,4.2])add(new T.BoxGeometry(16,.2,.1),no,0,y,0,w)}
// ---- プレーヤー
const deck=new T.Group();deck.position.set(-.35,0,.25);S.add(deck);
add(new RB(5.3,.42,4.2,6,.14),acryl('#ffffff',.42),.35,.46,0,deck);
const tint=add(new RB(5.0,.05,3.9,4,.02),P('#a34a2c',{transparent:true,opacity:.5}),.35,.33,0,deck);
for(const x of[-1.9,2.6])for(const z of[-1.65,1.65])add(cyl(.2,.24,.24,32),gold,x,.12,z,deck);
const C=V(-.5,0,0),top=.67;
add(cyl(1.93,1.93,.13,96),P('#fbf7ee',{roughness:.2}),C.x,top+.07,0,deck);
{const d=new T.InstancedMesh(new T.SphereGeometry(.021,8,6),gold,192),m=new T.Matrix4();for(let i=0;i<192;i++){const a=(i>>1)/96*Math.PI*2+(i%2)*.0327,r=1.934;m.setPosition(C.x+Math.cos(a)*r,top+.045+(i%2)*.05,Math.sin(a)*r);d.setMatrixAt(i,m)}deck.add(d)}
const groove=canvas(1024,1024,(g,w)=>{g.fillStyle='#fff';g.fillRect(0,0,w,w);for(let r=180;r<506;r+=2.1){g.strokeStyle=`rgba(40,20,10,${.1+.16*Math.random()})`;g.lineWidth=1;g.beginPath();g.arc(512,512,r,0,7);g.stroke()}for(const r of[182,262,348,430,500]){g.strokeStyle='rgba(255,255,255,.75)';g.lineWidth=4;g.beginPath();g.arc(512,512,r,0,7);g.stroke()}const q=g.createConicGradient(0,512,512);for(const [a,c]of[[0,'rgba(255,255,255,.2)'],[.2,'rgba(0,0,0,0)'],[.5,'rgba(60,25,10,.16)'],[.75,'rgba(0,0,0,0)'],[1,'rgba(255,255,255,.2)']])q.addColorStop(a,c);g.fillStyle=q;g.fillRect(0,0,w,w)});
const ry=top+.165,vinyl=P('#a34a2c',{map:groove,transparent:true,opacity:.96,roughness:.38,clearcoat:.22,clearcoatRoughness:.3,envMapIntensity:.45}),side=P('#a34a2c',{transparent:true,opacity:.75});
const disc=add(cyl(1.8,1.8,.045,128),[side,vinyl,vinyl],C.x,ry,0,deck);
const top2=ry+.0235,shine=add(new T.CircleGeometry(1.78,96),new T.MeshBasicMaterial({transparent:true,depthWrite:false,map:canvas(512,512,(g)=>{const q=g.createConicGradient(.5,256,256);for(const [a,o]of[[0,0],[.06,.42],[.13,0],[.48,0],[.56,.34],[.63,0],[1,0]])q.addColorStop(a,`rgba(255,246,226,${o})`);g.fillStyle=q;g.fillRect(0,0,512,512)})}),C.x,top2+.002,0,deck,0);shine.rotation.x=-Math.PI/2;
const labelM=M('#fff',{roughness:.7}),label=add(new T.CircleGeometry(.6,64),labelM,C.x,top2+.005,0,deck,0);label.rotation.x=-Math.PI/2;
add(cyl(.035,.035,.16,24),steel,C.x,top2+.07,0,deck);
// 腕: 針が盤のどの半径にあるかから角度を決める
const piv=V(2.05,0,-1.4),L=2.75,dx=C.x-piv.x,dz=C.z-piv.z,D=Math.hypot(dx,dz),phi=r=>Math.atan2(dz,dx)-Math.acos((D*D+L*L-r*r)/(2*D*L));
add(cyl(.42,.46,.12,48),gold,piv.x,top+.06,piv.z,deck);add(cyl(.17,.2,.42,40),gold,piv.x,top+.3,piv.z,deck);
const arm=new T.Group();arm.position.set(piv.x,top+.47,piv.z);arm.rotation.order='YZX';deck.add(arm);
const tube=new T.TubeGeometry(new T.CatmullRomCurve3([V(-.55,0,0),V(.4,.02,0),V(1.3,.02,.1),V(2.05,-.02,.06),V(2.42,-.06,-.03)]),64,.036,14);add(tube,gold,0,0,0,arm);
{const w=add(cyl(.17,.17,.34,40),steel,-.68,0,0,arm);w.rotation.z=Math.PI/2;const y=add(cyl(.12,.12,.3,32),gold,0,0,0,arm);y.rotation.x=Math.PI/2}
const cart=P('#a34a2c',{roughness:.3});add(new RB(.52,.035,.2,3,.012),gold,2.62,-.07,-.03,arm);add(new RB(.36,.13,.17,4,.025),cart,2.62,-.155,-.03,arm);{const n=add(cyl(.014,.002,.12,12),steel,2.75,-.262,-.03,arm);n.rotation.z=.32;add(new RB(.12,.05,.08,2,.015),M('#4a3a30'),2.7,-.225,-.03,arm)}
add(cyl(.17,.18,.09,40),gold,2.55,top+.05,1.6,deck);
// ---- 真空管アンプ
const amp=new T.Group();amp.position.set(4.35,0,-1.55);amp.rotation.y=-.3;S.add(amp);
add(new RB(3.1,1.05,1.7,6,.1),acryl('#fff6e8',.55),0,.66,0,amp);add(new RB(2.94,.9,1.4,4,.05),M('#c98f5c',{roughness:.5}),0,.64,-.05,amp);for(const x of[-1.25,1.25])add(cyl(.13,.15,.14,24),gold,x,.07,.5,amp);
const face=canvas(512,300,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#fff8e4');q.addColorStop(1,'#ffdf9e');g.fillStyle=q;g.fillRect(0,0,w,h);g.lineWidth=5;for(let i=0;i<=20;i++){const a=(-48+i*4.8)*Math.PI/180,l=i%5?18:34,c=i>14?'#b5452a':'#4b3a2c';g.strokeStyle=c;g.beginPath();g.moveTo(256+Math.sin(a)*212,268-Math.cos(a)*212);g.lineTo(256+Math.sin(a)*(212+l),268-Math.cos(a)*(212+l));g.stroke()}g.strokeStyle='#4b3a2c';g.lineWidth=4;g.beginPath();g.arc(256,268,206,-Math.PI/2-.84,-Math.PI/2+.42);g.stroke();g.strokeStyle='#b5452a';g.lineWidth=9;g.beginPath();g.arc(256,268,206,-Math.PI/2+.42,-Math.PI/2+.84);g.stroke();g.fillStyle='#4b3a2c';g.font='600 40px Georgia,serif';g.textAlign='center';g.fillText('VU',256,190)});
const faceM=new T.MeshStandardMaterial({map:face,emissive:'#ffd995',emissiveMap:face,emissiveIntensity:.25,roughness:.6}),needles=[];
for(const x of[-.92,.06]){add(new RB(.92,.62,.06,4,.03),gold,x,.68,.84,amp);add(new T.PlaneGeometry(.82,.5),faceM,x,.68,.874,amp,0);const n=new T.Group();n.position.set(x,.485,.884);amp.add(n);add(new T.BoxGeometry(.011,.37,.004),M('#2e2119'),0,.185,0,n,0);needles.push(n);add(cyl(.045,.045,.02,20),M('#2e2119'),x,.475,.884,amp,0).rotation.x=Math.PI/2}
for(const [x,y]of[[.86,.84],[1.24,.84],[.86,.5],[1.24,.5]]){const k=add(cyl(.12,.13,.12,36),gold,x,y,.9,amp);k.rotation.x=Math.PI/2;add(new T.BoxGeometry(.018,.09,.01),M('#5a3d22'),x,y+.05,.963,amp,0)}
const glow=canvas(128,128,g=>{const q=g.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,190,105,.95)');q.addColorStop(.35,'rgba(255,150,60,.35)');q.addColorStop(1,'rgba(255,130,40,0)');g.fillStyle=q;g.fillRect(0,0,128,128)});
const fil=new T.MeshStandardMaterial({color:'#ff9a45',emissive:'#ff7a1c',emissiveIntensity:2}),halo=[],fils=[],aura=[],glass=P('#fff5e6',{transparent:true,opacity:.27,depthWrite:false,envMapIntensity:3,roughness:.03});
const bulb=new T.LatheGeometry([[.0,1.02],[.05,1.0],[.13,.95],[.2,.84],[.235,.68],[.225,.4],[.17,.2],[.15,.1]].map(p=>new T.Vector2(...p)),40);
for(const [x,z,s]of[[-1.1,-.1,1.12],[-.42,-.1,1.12],[.3,-.1,1.12],[.98,-.1,1.12],[-.76,.42,.66],[.64,.42,.66]]){const t=new T.Group();t.position.set(x,1.18,z);t.scale.setScalar(s);amp.add(t);add(cyl(.18,.2,.15,36),M('#5a3a26',{roughness:.35}),0,.07,0,t);add(cyl(.185,.185,.03,36),gold,0,.15,0,t);const b=add(bulb,glass,0,.06,0,t,0);b.renderOrder=3;add(cyl(.105,.105,.4,24),M('#b9a792',{metalness:.7,roughness:.35,transparent:true,opacity:.55}),0,.5,0,t);
 const fm=fil.clone();fils.push(fm);for(const q of[-.045,0,.045])add(cyl(.013,.013,.42,8),fm,q,.5,.115,t,0);const h=new T.Sprite(new T.SpriteMaterial({map:glow,transparent:true,depthWrite:false,toneMapped:false}));h.scale.set(.8,1.15,1);h.position.set(0,.52,.14);h.renderOrder=4;t.add(h);halo.push(h);const u=new T.Sprite(new T.SpriteMaterial({map:glow,color:'#ffb060',transparent:true,depthWrite:false,toneMapped:false}));u.scale.set(2.1,2.1,1);u.position.set(0,.5,-.3);u.renderOrder=2;t.add(u);aura.push(u)}
const warm=new T.PointLight('#ff9d4d',3,5,2);warm.position.set(4.2,2,-.7);S.add(warm);
// ---- ジャケット・ランプ・葉
const jacketM=M('#fff',{roughness:.55}),jk=new T.Group();jk.position.set(-2.55,1.38,-2.95);jk.rotation.set(-.13,.16,0);S.add(jk);add(new T.BoxGeometry(2.75,2.75,.05),[M('#efe4d0'),M('#efe4d0'),M('#efe4d0'),M('#efe4d0'),jacketM,M('#efe4d0')],0,0,0,jk);
const lamp=new T.Group();lamp.position.set(1.35,0,-3.05);S.add(lamp);add(cyl(.42,.46,.1,48),gold,0,.05,0,lamp);add(cyl(.06,.06,1.6,24),gold,0,.85,0,lamp);
const shade=add(new T.SphereGeometry(.82,56,28,0,Math.PI*2,0,Math.PI*.52),new T.MeshStandardMaterial({color:'#fffaf0',emissive:'#ffd9a0',emissiveIntensity:.55,roughness:.35,side:T.DoubleSide}),0,1.55,0,lamp);shade.scale.y=.82;const lp=new T.PointLight('#ffd19a',5,6,2);lp.position.set(1.35,1.6,-2.8);S.add(lp);
{const leaf=new T.Shape();leaf.moveTo(0,0);leaf.quadraticCurveTo(.34,.5,0,1.25);leaf.quadraticCurveTo(-.34,.5,0,0);const g=new T.ShapeGeometry(leaf,16),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,Math.sin(p.getY(i)*1.5)*-.2);g.computeVertexNormals();const m=M('#7d8f5a',{side:T.DoubleSide,roughness:.5}),pl=new T.Group();pl.position.set(-4.7,0,-2.1);S.add(pl);add(cyl(.5,.38,.8,48),acryl('#ffffff',.5),0,.425,0,pl);add(cyl(.42,.34,.6,40),M('#b98a62'),0,.36,0,pl);for(let i=0;i<13;i++){const l=add(g,m,0,.7,0,pl);l.rotation.set(-.25-.55*(i%3)/2,i*2.4,0,'YXZ');l.scale.setScalar(.95+.3*(i%4)/3)}}
// ---- 机の上のコーヒー（いつも湯気が立つ）
const cup=new T.Group();cup.position.set(3.98,0,1.2);cup.rotation.y=-.5;cup.visible=false;S.add(cup);const cupM=M('#fffaf0',{roughness:.3,side:T.DoubleSide}),brewM=M('#ffffff',{roughness:.42}),cream=new T.Group();cup.add(cream);
{const w=cupM,ring=(R,t,y)=>{const o=add(new T.TorusGeometry(R,t,12,72),w,0,y,0,cup);o.rotation.x=Math.PI/2},lat=a=>new T.LatheGeometry(a.map(p=>new T.Vector2(...p)),56);add(lat([[0,.05],[.35,.05],[.62,.13],[.64,.15],[.36,.09],[0,.09]]),w,0,0,0,cup);add(lat([[0,.1],[.2,.1],[.33,.22],[.4,.42],[.42,.6],[.395,.6],[.37,.42],[.3,.24],[0,.17]]),w,0,0,0,cup);ring(.4075,.015,.6);ring(.632,.013,.142);const h=add(new T.TorusGeometry(.14,.034,14,36),w,.45,.38,0,cup);h.scale.y=1.05;const k=add(new T.CircleGeometry(.392,64),brewM,0,.545,0,cup,0);k.rotation.x=-Math.PI/2;
 // 生クリーム（金曜）: うず巻きにしぼった形
 const cm=M('#fffaf0',{roughness:.55}),pts=[];for(let i=0;i<=90;i++){const t=i/90,a=t*Math.PI*6.4,q=.25*(1-t)**.8;pts.push(V(Math.cos(a)*q,.575+t*.25,Math.sin(a)*q))}add(new T.TubeGeometry(new T.CatmullRomCurve3(pts),180,.075,12),cm,0,0,0,cream);const tip=add(new T.ConeGeometry(.07,.13,20),cm,0,.88,0,cream);add(new T.SphereGeometry(.074,16,12),cm,0,.825,0,cream);const cc=M('#6a3b1f',{roughness:.8}),r=(n=>()=>(n=n*16807%2147483647)/2147483647)(77);for(let i=0;i<26;i++){const t=r()*.8,a=r()*6.3,q=.25*(1-t)**.8+.045,o=add(new T.BoxGeometry(.03,.012,.014),cc,Math.cos(a)*q,.625+t*.25,Math.sin(a)*q,cream,0);o.rotation.set(r()*3,r()*3,r()*3)}}
// 曜日ごとのコーヒー: ブラック／ラテ(ハート)／カプチーノ(葉っぱ)／キャラメルマキアート／ウィンナーコーヒー
const CUPC=['#fffaf0','#e2aca0','#93b7bf','#a9b88a','#dfb768'];
function brew(d){cupM.color.set(CUPC[d]);cream.visible=d==4;brewM.roughness=d?.55:.2;brewM.map?.dispose();brewM.map=canvas(512,512,(g,w)=>{
 const rad=(st,x=256,y=256)=>{const q=g.createRadialGradient(x,y,10,256,256,262);st.forEach(([o,c])=>q.addColorStop(o,c));g.fillStyle=q;g.fillRect(0,0,w,w)},milk='#fff3dd';
 if(d==0||d==4){rad([[0,'#4a2410'],[.8,'#3a1a0b'],[.93,'#6b3818'],[1,'#a5682f']]);return}
 rad([[0,'#b9763a'],[.7,'#a4622b'],[.92,'#7c431b'],[1,'#5e3013']]);const r=(n=>()=>(n=n*16807%2147483647)/2147483647)(d*99+1);
 g.save();g.filter='blur(5px)';for(let i=0;i<60;i++){g.fillStyle=`rgba(${i%2?'214,150,86':'92,46,18'},.12)`;g.beginPath();g.ellipse(r()*w,r()*w,20+r()*50,6+r()*12,r()*3,0,7);g.fill()}g.restore();
 g.save();g.filter='blur(1.6px)';g.fillStyle=g.strokeStyle=milk;g.lineCap=g.lineJoin='round';
 const heart=(x,y,z)=>{g.beginPath();g.moveTo(x,y+z*1.02);g.bezierCurveTo(x-z*.5,y+z*.55,x-z*1.12,y+z*.18,x-z*1.0,y-z*.42);g.bezierCurveTo(x-z*.86,y-z*.98,x-z*.2,y-z*.95,x,y-z*.42);g.bezierCurveTo(x+z*.2,y-z*.95,x+z*.86,y-z*.98,x+z*1.0,y-z*.42);g.bezierCurveTo(x+z*1.12,y+z*.18,x+z*.5,y+z*.55,x,y+z*1.02)};
 if(d<3){g.translate(256,d==2?214:234);g.scale(.86,d==2?.8:.88);g.translate(-256,-256)}
 if(d==1){g.lineWidth=11;heart(256,250,182);g.stroke();heart(256,252,146);g.fill();g.strokeStyle='#b06c33';g.lineWidth=8;heart(256,240,92);g.stroke()}
 if(d==2){for(let i=0;i<8;i++){const t=i/7,y=402-t*262,q=(152-t*98)*Math.sin(Math.PI*(.36+t*.5));g.lineWidth=20-t*5;g.beginPath();g.moveTo(256-q,y-46+t*14);g.quadraticCurveTo(256-q*.55,y+26,256,y+30-t*8);g.quadraticCurveTo(256+q*.55,y+26,256+q,y-46+t*14);g.stroke()}heart(256,104,38);g.fill();g.strokeStyle='#a4622b';g.lineWidth=5;g.beginPath();g.moveTo(256,150);g.lineTo(256,440);g.stroke();g.strokeStyle=milk;g.lineWidth=6;g.beginPath();g.moveTo(256,428);g.lineTo(256,462);g.stroke()}
 if(d==3){g.beginPath();g.arc(256,256,212,0,7);g.fill();g.beginPath();g.arc(256,256,206,0,7);g.clip();g.strokeStyle='#b5651d';g.lineWidth=13;for(let i=-3;i<=3;i++)for(const s of[1,-1]){g.beginPath();for(let k=-260;k<=260;k+=20){const u=i*66+Math.sin(k/60+i)*5,x=256+(k+s*0)*.707-u*.707*s,y=256+k*.707*s+u*.707;k==-260?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}g.strokeStyle='rgba(255,214,140,.75)';g.lineWidth=3;for(let i=-3;i<=3;i++)for(const s of[1,-1]){g.beginPath();for(let k=-260;k<=260;k+=20){const u=i*66+Math.sin(k/60+i)*5-3,x=256+k*.707-u*.707*s,y=256+k*.707*s+u*.707;k==-260?g.moveTo(x,y):g.lineTo(x,y)}g.stroke()}}
 g.restore();g.lineWidth=9;g.strokeStyle='rgba(74,36,14,.5)';g.beginPath();g.arc(256,256,252,0,7);g.stroke()});brewM.needsUpdate=true}
const puff=canvas(64,64,g=>{const q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64)}),steam=[...Array(16)].map(()=>{const p=new T.Sprite(new T.SpriteMaterial({map:puff,transparent:true,depthWrite:false,toneMapped:false}));p.renderOrder=6;cup.add(p);return p});let cs=0;
// ---- 盤から立ちのぼる光の波と、日差しのほこり
const SEG=150,waves=[];for(let k=0;k<4;k++)for(const wide of[0,1]){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array((SEG+1)*6),3));const ix=[];for(let i=0;i<SEG;i++){const a=i*2;ix.push(a,a+1,a+2,a+1,a+3,a+2)}g.setIndex(ix);const m=new T.Mesh(g,new T.MeshBasicMaterial({color:wide?'#ffd88a':'#fffbe9',transparent:true,opacity:0,depthWrite:false,side:T.DoubleSide,toneMapped:false}));m.frustumCulled=false;m.renderOrder=5;m.userData={k,wide};deck.add(m);waves.push(m)}
const DN=150,dg=new T.BufferGeometry(),dp=new Float32Array(DN*3),ds=[];for(let i=0;i<DN;i++)ds.push([Math.random()*10-4.5,Math.random()*4,Math.random()*5-3,Math.random()*6.3]);dg.setAttribute('position',new T.BufferAttribute(dp,3));
const dust=new T.Points(dg,new T.PointsMaterial({size:.045,map:canvas(32,32,g=>{const q=g.createRadialGradient(16,16,0,16,16,16);q.addColorStop(0,'rgba(255,252,235,1)');q.addColorStop(1,'rgba(255,240,200,0)');g.fillStyle=q;g.fillRect(0,0,32,32)}),transparent:true,depthWrite:false,opacity:.8}));S.add(dust);
// ---- 曜日の色と漢字
// ---- 置き時計（本当の時刻で動く）
const clock=new T.Group(),hands=[];clock.position.set(-.24,1.36,-3.1);clock.scale.setScalar(.75);clock.rotation.set(-.1,-.06,0);S.add(clock);
{const R=.86,rim=M('#b9834f',{roughness:.45}),dark=M('#3b2a1f',{roughness:.5}),body=add(cyl(R,R*.94,.42,96),rim,0,0,-.15,clock);body.rotation.x=Math.PI/2;add(new T.TorusGeometry(R-.02,.05,20,96),rim,0,0,.07,clock);
 const dial=canvas(1024,1024,(g,w)=>{g.fillStyle='#fdf6e8';g.fillRect(0,0,w,w);g.translate(512,512);g.fillStyle=g.strokeStyle='#3b2a1f';g.lineCap='round';for(let i=0;i<60;i++){g.save();g.rotate(i*Math.PI/30);g.lineWidth=i%5?4:12;g.globalAlpha=i%5?.45:1;g.beginPath();g.moveTo(0,-466);g.lineTo(0,i%5?-448:-428);g.stroke();g.restore()}g.font='500 112px Jost,"Zen Kaku Gothic New",sans-serif';g.textAlign='center';g.textBaseline='middle';for(let h=1;h<13;h++){const a=h*Math.PI/6;g.fillText(h,Math.sin(a)*346,-Math.cos(a)*346+6)}});
 add(new T.CircleGeometry(R-.05,96),new T.MeshStandardMaterial({map:dial,roughness:.7}),0,0,.075,clock,0);
 for(const [w,l,t,m,z]of[[.062,.42,.1,dark,.1],[.042,.62,.12,dark,.115],[.014,.66,.18,M('#c2562f',{roughness:.5}),.13]]){const h=new T.Group();h.position.z=z;add(new RB(w,l+t,.012,3,Math.min(w,.012)*.45),m,0,(l-t)/2,0,h,0);clock.add(h);hands.push(h)}
 // 金の足とつまみ
 for(const x of[-1,1]){const f=add(cyl(.062,.04,.42,24),gold,x*.56,-.88,-.1,clock);f.rotation.z=x*.42;add(new T.SphereGeometry(.058,20,14),gold,x*.645,-1.075,-.1,clock)}
 {const f=add(cyl(.045,.035,.62,20),gold,0,-.85,-.46,clock);f.rotation.x=.42;add(cyl(.05,.05,.1,24),gold,0,R+.05,-.12,clock);const o=add(new T.TorusGeometry(.13,.028,14,48),gold,0,R+.2,-.12,clock)}
 const cap=add(cyl(.045,.045,.03,32),M('#c2562f',{roughness:.4}),0,0,.14,clock,0);cap.rotation.x=Math.PI/2}
// 時計の下に重ねた本
for(const [y,h,w,c,a]of[[0,.3,1.5,'#6f8583',.05],[.3,.24,1.34,'#c98f6b',-.07]]){const b=new T.Group();b.position.set(-.24,y,-3.12);b.rotation.y=a;S.add(b);const m=M(c,{roughness:.75});for(const k of[.02,h-.02])add(new RB(w,.036,1.0,2,.012),m,0,k,0,b);add(new RB(w,h,.05,3,.018),m,0,h/2,.49,b);add(new T.BoxGeometry(w-.08,h-.07,.92),M('#f6ead2',{roughness:.9}),0,h/2,-.01,b)}
function tellTime(){const d=new Date(Date.now()+(window.bgmShift||0)),s=d.getSeconds()+d.getMilliseconds()/1000,m=d.getMinutes()+s/60,h=d.getHours()%12+m/60;[h/12,m/60,s/60].forEach((v,i)=>hands[i].rotation.z=-v*Math.PI*2)}
let day=-1;
// ジャケット: 文字は入れない。曜日の色で描く
const mix=(a,b,t)=>'#'+new T.Color(a).lerp(new T.Color(b),t).getHexString(),lin=(g,x0,y0,x1,y1,st)=>{const q=g.createLinearGradient(x0,y0,x1,y1);st.forEach(([o,c])=>q.addColorStop(o,c));return q},rng=n=>()=>(n=(n*16807)%2147483647)/2147483647,soft=(g,b,f)=>{g.save();g.filter=`blur(${b}px)`;f();g.restore()};
const ART={
 // 夕暮れの海
 sea(g,w,d,c){const r=rng(d*77+5),X=[640,380,560,430,680][d],HY=600;g.fillStyle=lin(g,0,0,0,HY,[[0,mix(c,'#1c1420',.45)],[.55,mix(c,'#f0a878',.35)],[1,'#ffe3b4']]);g.fillRect(0,0,w,HY);
  soft(g,50,()=>{g.fillStyle='rgba(255,236,190,.75)';g.beginPath();g.arc(X,HY-95,170,0,7);g.fill()});soft(g,2,()=>{g.fillStyle='#fff3d6';g.beginPath();g.arc(X,HY-95,82,0,7);g.fill()});
  soft(g,16,()=>{for(let i=0;i<9;i++){g.fillStyle=`rgba(255,226,196,${.08+r()*.16})`;g.beginPath();g.ellipse(r()*w,120+r()*330,160+r()*260,7+r()*15,-.03,0,7);g.fill()}});
  for(let k=0;k<2;k++)soft(g,3-k,()=>{g.fillStyle=mix(c,'#33222c',.45+k*.25);g.beginPath();g.moveTo(k?w:-10,HY+4);for(let x=0;x<=620;x+=10){const y=HY-(Math.sin(x/620*Math.PI/2+Math.PI/2)*(70+k*55)+Math.sin(x/70+d)*7);g.lineTo(k?w-x*.75:x,Math.min(HY+4,y))}g.lineTo(k?w-480:620,HY+4);g.fill()});
  g.fillStyle=lin(g,0,HY,0,w,[[0,mix(c,'#ffd9a8',.55)],[.25,mix(c,'#5a3a40',.25)],[1,mix(c,'#120c14',.68)]]);g.fillRect(0,HY,w,w-HY);
  soft(g,1.6,()=>{for(let i=0;i<420;i++){const t=r(),y=HY+4+t*t*(w-HY),sp=70+t*230,x=X+(r()+r()+r()-1.5)*sp*1.3;g.fillStyle=`rgba(255,236,196,${(.75-t*.5)*r()})`;g.fillRect(x,y,14+t*70*r(),1.5+t*4)}})},
 // 四分円の幾何学もよう
 geo(g,w,d,c){const r=rng(d*131+17),N=4,m=64,z=(w-m*2)/N,pal=[c,mix(c,'#f6e3c4',.55),'#efdfc2','#d6a25c',mix(c,'#2a1a14',.55),'#c9b79a'];g.fillStyle='#f5ead6';g.fillRect(0,0,w,w);let last=-1;
  for(let y=0;y<N;y++)for(let x=0;x<N;x++){let b;do b=r()*6|0;while(b==last);last=b;const f=(b+1+(r()*4|0))%6;g.save();g.translate(m+x*z+z/2,m+y*z+z/2);g.rotate((r()*4|0)*Math.PI/2);g.beginPath();g.rect(-z/2,-z/2,z,z);g.clip();g.fillStyle=pal[b];g.fillRect(-z/2-1,-z/2-1,z+2,z+2);g.fillStyle=pal[f];const k=r();g.beginPath();if(k<.5){g.moveTo(-z/2,-z/2);g.arc(-z/2,-z/2,z,0,Math.PI/2)}else if(k<.72)g.arc(0,-z/2,z/2,0,Math.PI);else if(k<.86)g.arc(0,0,z*.33,0,7);else{for(let q=4;q>0;q--){g.fillStyle=q%2?pal[b]:pal[f];g.beginPath();g.moveTo(-z/2,-z/2);g.arc(-z/2,-z/2,z*q/4,0,Math.PI/2);g.fill()}g.beginPath()}g.fill();g.restore()}},
 // 雨の夜、窓ごしの街あかり
 city(g,w,d,c){const r=rng(d*53+9);g.fillStyle=lin(g,0,0,0,w,[[0,mix(c,'#0d0b12',.78)],[.6,mix(c,'#1a1014',.55)],[1,mix(c,'#0c080a',.8)]]);g.fillRect(0,0,w,w);g.globalCompositeOperation='screen';const L=['255,190,110','255,222,170','255,140,80','250,235,215'];
  for(const [n,b,R0,R1,a]of[[16,16,60,130,.3],[34,4,26,74,.42],[40,1.5,8,26,.6]])soft(g,b,()=>{for(let i=0;i<n;i++){const y=300+(r()+r()-1)*330+(R1<60?60:0),R=R0+r()*(R1-R0);g.fillStyle=`rgba(${i%3?L[r()*4|0]:[1,3,5].map(k=>parseInt(mix(c,'#ffd0a0',.35).slice(k,k+2),16)).join()},${a*(.35+r()*.65)})`;g.beginPath();g.arc(r()*w,y,R,0,7);g.fill()}});
  soft(g,20,()=>{for(let i=0;i<16;i++){g.fillStyle=`rgba(${L[r()*4|0]},${.1+r()*.16})`;g.fillRect(r()*w,690,16+r()*40,330*r()+60)}});
  for(let i=0;i<190;i++){const x=r()*w,y=r()*w,R=2+r()*r()*11,q=g.createRadialGradient(x+R*.3,y+R*.4,0,x,y,R);q.addColorStop(0,'rgba(255,236,206,.55)');q.addColorStop(.7,'rgba(255,220,180,.12)');q.addColorStop(1,'rgba(255,240,220,.3)');g.fillStyle=q;g.beginPath();g.ellipse(x,y,R*.85,R,0,0,7);g.fill()}g.globalCompositeOperation='source-over'},
 // 壁に落ちた葉かげ
 leaf(g,w,d,c){const r=rng(d*91+3);g.fillStyle=lin(g,0,0,w,w,[[0,mix(c,'#fff0d6',.62)],[1,mix(c,'#f0d2a8',.3)]]);g.fillRect(0,0,w,w);
  const frond=(x,y,a,L,b,al)=>soft(g,b,()=>{g.translate(x,y);g.rotate(a);g.fillStyle=g.strokeStyle=mix(c,'#1e120c',.5);g.globalAlpha=al;g.lineWidth=7;g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(L*.5,-L*.1,L,L*.08);g.stroke();for(let i=2;i<17;i++)for(const s of[-1,1]){const t=i/17,px=L*t,py=-L*.2*t*(1-t)+L*.08*t*t,l=L*.42*Math.sin(Math.PI*(.12+t*.8));g.save();g.translate(px,py);g.rotate(s*(1.05-t*.55));g.beginPath();g.moveTo(0,0);g.quadraticCurveTo(l*.45,-l*.085,l,0);g.quadraticCurveTo(l*.45,l*.085,0,0);g.fill();g.restore()}});
  const f=d%2;frond(f?w+60:-60,w*.92,f?-2.45:-.72,900,22,.3);frond(f?w+40:-40,w*.36,f?2.75:.2,820,11,.42);frond(f?120:w-120,w+70,f?-1.15:-2.0,760,6,.5);
  soft(g,40,()=>{g.fillStyle='rgba(255,240,208,.28)';g.beginPath();g.moveTo(180,-60);g.lineTo(470,-60);g.lineTo(860,w+60);g.lineTo(520,w+60);g.fill()})}};
let STYLE='geo';window.bgmSleeve=k=>{STYLE=k;day=-1};
function sleeve(g,w,d,c){ART[STYLE](g,w,d,c);for(let i=0;i<20000;i++){g.fillStyle=i%2?'rgba(255,240,215,.045)':'rgba(20,8,4,.05)';g.fillRect(Math.random()*w,Math.random()*w,2,2)}}
function paint(d,c){day=d;brew(d);const col=new T.Color(c);for(const m of[vinyl,side,tint.material,cart])m.color.copy(col);
 labelM.map?.dispose();labelM.map=canvas(512,512,(g,w)=>{g.fillStyle='#fdf8ec';g.fillRect(0,0,w,w);g.strokeStyle=c;g.lineWidth=8;g.beginPath();g.arc(256,256,236,0,7);g.stroke();g.lineWidth=3;g.beginPath();g.arc(256,256,214,0,7);g.stroke();g.fillStyle=c;g.globalAlpha=.16;g.beginPath();g.arc(256,256,206,0,7);g.fill()});labelM.needsUpdate=true;
 jacketM.map?.dispose();jacketM.map=canvas(1024,1024,(g,w)=>sleeve(g,w,d,c));jacketM.needsUpdate=true;still=true}
// ---- カメラ: 針のアップ → 真空管 → メーター → 引き
const wideP=V(-.5,4.0,9.6),wideL=V(.95,.95,-.7);
const nW=V(.95,.9,1.25),PA=[V(2.0,1.35,3.5),V(1.75,1.22,2.9),V(2.9,1.75,2.9),V(3.6,2.15,2.7),V(3.45,1.35,2.6),V(2.0,2.4,5.2),wideP],LA=[nW,nW,V(3.4,1.7,-1.2),V(4.2,1.8,-1.6),V(3.95,.85,-1),V(1.5,1,-.6),wideL];
const cp=new T.CatmullRomCurve3(PA,false,'centripetal'),cl=new T.CatmullRomCurve3(LA,false,'catmullrom',.4),TOUR=22,ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
let tour=-1,was=false,still=true,lastT=0,el=0,spin=0,pw=0,ar=2.45,lift=1,lv=0,sinceTour=0;const look=wideL.clone(),pos=wideP.clone();
function size(){const w=innerWidth,h=stage.clientHeight||innerHeight*.66,H0=Math.max(innerHeight,h);R.setPixelRatio(Math.min(devicePixelRatio,1.5));R.setSize(w,H0,false);cam.aspect=w/h;cam.setViewOffset(w,h,0,0,w,H0);const H=2*Math.atan(Math.tan(T.MathUtils.degToRad(15))*1.78);cam.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(H/2)/Math.min(cam.aspect,2.3)));cam.updateProjectionMatrix();still=true}
new ResizeObserver(size).observe(stage);addEventListener('resize',size);size();
function draw(dt){tellTime();const s=window.bgmState();if(s.day!=day)paint(s.day,s.color);el+=dt;pw+=((s.playing?1:0)-pw)*Math.min(1,dt*1.6);
 if(s.playing&&!was&&!calm){tour=0}if(!s.playing&&was)tour=-1;was=s.playing;
 {const o=cs;cs+=(1-cs)*Math.min(1,dt*3);cup.visible=cs>.01;cup.scale.setScalar(Math.max(.001,cs)*1.25);if(Math.abs(o-cs)>.0005)still=true;steam.forEach((p,i)=>{const q=(el*.16+i/16)%1,z=.2+q*.42;p.position.set(Math.sin(q*6+el*.6+(i%2)*2)*.13*(.3+q)+(i%2?.1:-.1),.6+q*1.35,0);p.scale.set(z*.8,z*1.7,1);p.material.opacity=Math.sin(q*Math.PI)*.6*cs})}
 // 腕は盤の上へ動いてから下りる
 const goal=s.playing?1.7-.92*s.p:2.45,mv=goal-ar;ar+=Math.sign(mv)*Math.min(Math.abs(mv),dt*(s.playing?.7:.8));const near=Math.abs(goal-ar)<.02;lift+=((s.playing&&near?0:1)-lift)*Math.min(1,dt*2.2);
 arm.rotation.y=-phi(ar);arm.rotation.z=-.005+lift*.085;if(!near||lift>.02&&lift<.98)R.shadowMap.needsUpdate=true;
 spin+=dt*3.49*pw;disc.rotation.y=-spin;
 // メーターは曲の波を読めないので、ゆったりした曲の速さに合わせたゆらぎで動かす
 const b=el*2.05,beat=Math.max(0,Math.sin(b*Math.PI))**6*.32+Math.max(0,Math.sin((b*1.5+.3)*Math.PI))**8*.2;lv+=(pw*(.4+beat+.13*Math.sin(el*.7)+.08*Math.sin(el*2.9))-lv)*Math.min(1,dt*7);
 needles.forEach((n,i)=>n.rotation.z=.82-1.5*Math.min(1,lv+(i?.05*Math.sin(el*3.3)*pw:0)));
 // 真空管: 止まっていると消え気味。再生すると左から順に灯り、ゆっくり息をするように明るさが動く
 const g=pw*(.72+lv*.4),ORD=[0,2,3,5,1,4];halo.forEach((h,i)=>{const o=ORD[i],on=Math.min(1,Math.max(0,pw*2.4-o*.26)),v=on*(.74+.26*Math.sin(el*1.5-o*.85))*(.85+lv*.3);h.material.opacity=.06+.94*Math.min(1,v);aura[i].material.opacity=.34*v;fils[i].emissiveIntensity=.25+v*5});warm.intensity=.6+g*11;faceM.emissiveIntensity=.08+pw*(.45+lv*.25);
 for(const m of waves){const {k,wide}=m.userData,q=(el*.06+k/4)%1,r=.62+q*1.1,a=Math.sin(q*Math.PI)**1.2*pw,y0=top2+.04+q*.2,p=m.geometry.attributes.position.array,w=wide?.045:.008;m.material.opacity=a*(wide?.16:.6);m.visible=a>.01;if(!m.visible)continue;
  for(let i=0;i<=SEG;i++){const h=i/SEG*Math.PI*2,rr=r+Math.sin(h*2+el*.35)*.018,y=y0+(Math.sin(h*3-el*.8)*.65+Math.sin(h*2+el*.5)*.35)*(.02+.05*lv),x=C.x+Math.cos(h)*rr,c=Math.sin(h)*rr,j=i*6;p[j]=x;p[j+1]=y-w/2;p[j+2]=c;p[j+3]=x+Math.cos(h)*w*.5;p[j+4]=y+w/2;p[j+5]=c+Math.sin(h)*w*.5}m.geometry.attributes.position.needsUpdate=true}
 ds.forEach((d,i)=>{dp[i*3]=d[0]+Math.sin(el*.13+d[3])*.5;dp[i*3+1]=(d[1]+el*.03)%4;dp[i*3+2]=d[2]+Math.cos(el*.11+d[3])*.4});dg.attributes.position.needsUpdate=true;
 // カメラ
 if(tour>=0){tour+=dt;const u=tour<3?ease(tour/3)*.1:.1+ease((tour-3)/(TOUR-3))*.9;cp.getPoint(u,pos);cl.getPoint(u,look);if(tour>TOUR){tour=-1;sinceTour=0}}
 else{sinceTour+=dt;const a=calm?0:el*.07,tx=wideP.x+Math.sin(a)*1.5,ty=wideP.y+Math.sin(a*.7)*.35,tz=wideP.z-(1-Math.cos(a*.6))*.8,f=Math.min(1,dt*.9);pos.lerp(V(tx,ty,tz),f);look.lerp(wideL,f);if(s.playing&&!calm&&sinceTour>180)tour=0}
 cam.position.copy(pos);cam.lookAt(look);if(still){R.shadowMap.needsUpdate=true;still=false}R.render(S,cam)}
function loop(t){requestAnimationFrame(loop);const b0=window.bgmState(),busy=b0.playing||b0.cafe||pw>.02||lift<.98,gap=busy?32:calm?500:60;if(document.hidden||t-lastT<gap)return;const dt=Math.min(.1,(t-lastT)/1000);lastT=t;draw(dt);if(!room.className)room.className='on'}
R.domElement.addEventListener('webglcontextlost',()=>{document.body.classList.remove('gl','wait');room.remove()});
window.bgmSceneTest={go(t,n=1){tour=t;for(let i=0;i<n;i++)draw(.05)},wide(n){tour=-1;pos.copy(wideP);look.copy(wideL);for(let i=0;i<n;i++)draw(.05)},flat(){S.updateMatrixWorld(true);const o=[];S.traverse(m=>{if(!m.isMesh||m==desk)return;const b=new T.Box3().setFromObject(m);if(Math.abs(b.min.y)<.012)o.push([m.geometry.type,b.min.y.toFixed(4),m.material.side??'-',m.material.transparent,b.min.x.toFixed(1),b.min.z.toFixed(1)].join(' '))});return o},skip(t){tour=-1;pw=window.bgmState().playing?1:0;el+=t;pos.copy(wideP);look.copy(wideL);cs=1;draw(.05);draw(.05)},info:()=>({calls:R.info.render.calls,tri:R.info.render.triangles})};
await document.fonts.load('500 112px Jost','0123456789').catch(()=>{});document.body.classList.add('gl');size();requestAnimationFrame(loop);
