// Animasi 60 saat. Setiap bingkai ialah fungsi masa: render(t), t dalam saat.
const cv=document.getElementById('c'),g=cv.getContext('2d');
const TAU=Math.PI*2,{sin,cos,abs,min,max,PI,hypot,floor}=Math;
const cl=(x,a=0,b=1)=>min(b,max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const E=(t,a,b)=>{const k=cl((t-a)/(b-a));return k*k*(3-2*k)};
const pop=(t,a)=>{const k=cl((t-a)/.4);return k<=0?0:1+2.7*(k-1)**3+1.7*(k-1)**2};
const INK='#3b2a3f';
// ---------- alatan lukisan ----------
function P(X,H,z){const s=1/z;return[960+X*s,400+(680-H)*s]}
function poly(p,f){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath();g.fillStyle=f;g.fill()}
function rr(x,y,w,h,r,f){g.beginPath();g.roundRect(x,y,w,h,r);if(f){g.fillStyle=f;g.fill()}}
function ell(x,y,a,b,f,rot=0){g.beginPath();g.ellipse(x,y,a,b,rot,0,TAU);g.fillStyle=f;g.fill()}
function line(p,w,c){g.beginPath();p.forEach((q,i)=>i?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.lineWidth=w;g.strokeStyle=c;g.lineCap=g.lineJoin='round';g.stroke()}
function at(x,y,s,f){g.save();g.translate(x,y);g.scale(s,s);f();g.restore()}
function txt(s,x,y,sz,c,w=800,al='center'){g.font=`${w} ${sz}px Baloo`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y)}
function joint(a,b,l1,l2,bend){let dx=b[0]-a[0],dy=b[1]-a[1],d=min(hypot(dx,dy)||.01,l1+l2-.01);
  const an=Math.atan2(dy,dx),c=cl((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1),q=an+bend*Math.acos(c);
  return[a,[a[0]+cos(q)*l1,a[1]+sin(q)*l1],[a[0]+cos(an)*d,a[1]+sin(an)*d]]}
// ---------- garis masa ----------
const T={amber:29.6,red:31,walk:34,end:52,green:58.2};
const vehicle=t=>t<T.amber?'g':t<T.red?'a':t<T.green?'r':'g';
// kelantangan suara watak w pada masa t (0 = diam) -> bukaan mulut
function mulut(w,t){for(const[a,e]of SUARA[w]){const i=(t-a)*30;if(i>=0&&i<e.length-1){const k=floor(i);return max(.01,lerp(e[k],e[k+1],i-k))}}return 0}
const ped=t=>t>=T.walk&&t<T.end;
// ---------- latar ----------
const BL=[ // sisi, z depan, z belakang, tinggi, warna dinding, warna sisi, warna aksen
[-1,9.5,16,2300,'#c9b3d9','#b79fcb','#fff1c9'],[1,9.5,16,2800,'#a9c7e2','#94b5d4','#fff1c9'],
[-1,6.2,9,2900,'#f3b79b','#e29f83','#fff6dc'],[1,6.2,9,1900,'#f7d08a','#e6ba70','#fff6dc'],
[-1,4.1,5.9,1750,'#9fd3c3','#86bfae','#fdf6e0'],[1,4.1,5.9,2500,'#e99a94','#d6837e','#fff0d8'],
[-1,2.35,3.9,1500,'#f6cf86','#e5b96b','#fffaf0'],[1,2.35,3.9,1420,'#8fc5e0','#78b0cd','#fffaf0']];
const AW=['#e4574c','#2f9e8f','#f08a3c','#5a78c9'],SIGN=['KEDAI BUKU','KOPITIAM'];
function building(b,i){const[sd,z0,z1,h,cf,cs,win]=b,X=sd*1380,Q=(X,H,z)=>P(X,H,z);
  poly([Q(X,0,z0),Q(X,h,z0),Q(X,h,z1),Q(X,0,z1)],cs);
  poly([Q(X,0,z0),Q(X,h,z0),Q(X+sd*3500,h,z0),Q(X+sd*3500,0,z0)],cf);
  poly([Q(X-sd*30,h,z0),Q(X-sd*30,h+60,z0),Q(X+sd*3500,h+60,z0),Q(X+sd*3500,h,z0)],'#fff8ec');
  poly([Q(X-sd*30,h,z0),Q(X-sd*30,h+60,z0),Q(X-sd*30,h+60,z1),Q(X-sd*30,h,z1)],'#eadfd0');
  for(let y=620;y<h-260;y+=360){
    for(let k=0;k<4;k++){const a=z0+(z1-z0)*(k+.22)/4,c=z0+(z1-z0)*(k+.78)/4;
      poly([Q(X,y,a),Q(X,y+230,a),Q(X,y+230,c),Q(X,y,c)],(k*7+y+i)%3?'#5d86a5':win)}
    for(let k=0;k<4;k++){const a=X+sd*(150+k*330);poly([Q(a,y,z0),Q(a,y+230,z0),Q(a+sd*190,y+230,z0),Q(a+sd*190,y,z0)],(k*5+y+i)%3?'#6b96b4':win);}}
  // kedai di tingkat bawah
  const n=5;for(let k=0;k<n;k++){const a=z0+(z1-z0)*k/n,c=z0+(z1-z0)*(k+1)/n;
    if(k%2==0)poly([Q(X,0,a+.02),Q(X,330,a+.02),Q(X,330,c),Q(X,0,c)],'#50758e');
    poly([Q(X,460,a),Q(X,460,c),Q(X-sd*170,340,c),Q(X-sd*170,340,a)],k%2?'#fff8ec':AW[i%4])}
  poly([Q(X+sd*100,0,z0),Q(X+sd*100,340,z0),Q(X+sd*1200,340,z0),Q(X+sd*1200,0,z0)],'#4d728b');
  const a=Q(X+sd*60,500,z0),c=Q(X+sd*1500,360,z0);rr(min(a[0],c[0]),a[1],abs(c[0]-a[0]),c[1]-a[1],6,AW[i%4]);
  if(i>5)txt(SIGN[i-6],i==6?118:1802,(a[1]+c[1])/2+2,38,'#fff');
}
function tree(X,z,t){const[x,y]=P(X,0,z);at(x,y,1/z,()=>{ell(0,0,130,24,'#0002');line([[0,0],[0,-420]],38,'#8a5a3c');const w=sin(t*1.1+X+z)*8;
  for(const[a,b,r,c]of[[0,-520,190,'#3f8f5b'],[-130+w,-480,130,'#4ba368'],[130+w,-470,135,'#4ba368'],[w,-640,150,'#62b978'],[-50+w,-600,70,'#86cf8f']])ell(a,b,r,r*.9,c)})}
function cloud(x,y,s){at(x,y,s,()=>{for(const[a,b,r]of[[0,0,50],[55,10,40],[-55,12,38],[20,-25,42]])ell(a,b,r,r*.8,'#fffc')})}
function backdrop(t){
  let G=g.createLinearGradient(0,-200,0,450);G.addColorStop(0,'#5fb9ec');G.addColorStop(1,'#fdeccb');g.fillStyle=G;g.fillRect(-100,-300,2120,800);
  ell(1130,150,120,120,'#fff3b033');ell(1130,150,82,82,'#fff0a0');
  for(let i=0;i<4;i++)cloud(560+(i*330+t*7)%1100-120,[90,200,60,250][i],[1,.7,.8,.55][i]);
  ell(760,440,260,70,'#8cc7a0');ell(1120,445,300,60,'#7dbb95');
  g.fillStyle='#d9cdbd';g.fillRect(-100,430,2120,900);
  poly([[960,400],[-1300,1300],[3220,1300]],'#e6dccd');
  // jalan
  const Z=.55,F=40,q=(X,f,z0=Z,z1=F,w=0)=>poly([P(X,0,z0),P(X+w,0,z0),P(X+w,0,z1),P(X,0,z1)],f);
  g.strokeStyle='#cfc2b0';g.lineWidth=2;for(let z=1;z<8;z*=1.14)for(const s of[-1,1]){const a=P(s*850,0,z),b=P(s*1380,0,z);g.beginPath();g.moveTo(...a);g.lineTo(...b);g.stroke()}
  q(-855,'#b9aea2',Z,F,1710);q(-800,'#626775',Z,F,1600);
  q(-770,'#f4d35e',1.95,F,14);q(756,'#f4d35e',1.95,F,14);
  for(let z=2.1;z<30;z*=1.32)q(-9,'#eef0f2',z,z*1.16,18);
  q(-770,'#f3f4f5',1.8,1.86,1540);
  for(let i=0;i<10;i++)q(-745+i*155,'#fafafa',1.27,1.7,95);
  // laluan taktil
  for(const s of[-1,1])poly([P(s*870,0,1.3),P(s*1000,0,1.3),P(s*1000,0,1.68),P(s*870,0,1.68)],'#f2bd4b');
  BL.forEach(building);
  for(const z of[7,4.9,3.3])for(const s of[-1,1])tree(s*1130,z,t);
}
// ---------- kereta ----------
function car(lane,z,col,van,brake,t){if(z>38||z<.5)return;const[x,y]=P(lane*400,0,z);const bob=brake?0:sin(t*30+col.length+z)*2;
 at(x,y,1/z,()=>{const w=235,top=van?-500:-385;ell(0,0,w+25,26,'#0004');
  for(const s of[-1,1])rr(s*185-38,-80,76,84,16,'#2b2b35');g.translate(0,bob);
  g.beginPath();g.moveTo(-w,-190);g.lineTo(-w+(van?12:52),top+30);g.quadraticCurveTo(-w+(van?16:62),top,-w+(van?50:95),top);g.lineTo(w-(van?50:95),top);g.quadraticCurveTo(w-(van?16:62),top,w-(van?12:52),top+30);g.lineTo(w,-190);g.closePath();g.fillStyle=col;g.fill();
  const i=van?42:80;g.beginPath();g.moveTo(-w+30,-205);g.lineTo(-w+i+10,top+32);g.lineTo(w-i-10,top+32);g.lineTo(w-30,-205);g.closePath();g.fillStyle='#bfe3f2';g.fill();
  g.save();g.clip();ell(85,-190,62,55,'#6a5acd');ell(85,-265,42,46,'#d99a6c');ell(85,-292,44,26,'#2d2230');ell(70,-262,5,6,INK);ell(100,-262,5,6,INK);
  g.beginPath();g.arc(85,-250,14,.2,PI-.2);g.lineWidth=5;g.strokeStyle=INK;g.stroke();
  poly([[-190,-200],[-60,top],[-10,top],[-140,-200]],'#ffffff66');g.restore();
  rr(-w-8,-215,2*w+16,165,38,col);rr(-w-8,-100,2*w+16,50,20,'#0002');
  for(const s of[-1,1]){ell(s*180,-150,40,30,'#fffbe0');ell(s*180,-150,24,18,'#fff');ell(s*(w+18),-235,22,17,col)}
  rr(-105,-165,210,42,16,'#33343f');for(let k=0;k<3;k++)rr(-92,-158+k*12,184,4,2,'#8a8c99');
  rr(-68,-98,136,34,6,'#1d1d24');txt(['WNE 218','JPR 507','PLK 88'][col.charCodeAt(2)%3],0,-79,28,'#fff')})}
const COL=['#e4574c','#f2b134','#3f8ec9','#58ad72','#f7f3ea','#9a6fc0'];
const PASS=[[-1,1.2],[1,2.4],[-1,4.3],[1,6.2],[-1,7.4],[1,8.8],[-1,10.6],[1,12.6],[-1,15],[1,17.6],[-1,20],[1,22.6],[-1,25],[1,27.4],[-1,28.9]];
const STOP=[[-1,1.98,33,0,0],[1,1.98,33.5,1,1],[-1,3.7,34,2,0],[1,3.9,34.4,3,0]];
function cars(t){const L=[];PASS.forEach(([l,p],i)=>L.push([1.46+(p-t)*7,l,COL[(i*5+1)%6],i%4==2,0]));
 STOP.forEach(([l,zs,te,c,v],i)=>{let z,a=2.4,br=1;const dt=te-t,G=t-T.green-.4-(i>1?.5:0);
  if(dt>0){z=zs+(dt<2.8?.5*a*dt*dt:.5*a*7.84+a*2.8*(dt-2.8));br=0}else z=zs;if(G>0){z=zs-.5*1.3*G*G;br=0}L.push([z,l,COL[c],v,br])});
 return L.map(c=>({z:c[0],f:()=>car(c[1],c[0],c[2],c[3],c[4],t)}))}
// ---------- lampu isyarat ----------
function man(x,y,s,c,walk,t){at(x,y,s,()=>{ell(0,-34,8,8,c);if(walk){const k=sin(t*7)*13;line([[0,-22],[0,0]],11,c);line([[0,-20],[k,-6]],6,c);line([[0,-20],[-k,-6]],6,c);line([[0,0],[k,24]],7,c);line([[0,0],[-k,24]],7,c)}
 else{line([[0,-20],[0,0]],14,c);line([[-10,-20],[-10,-2]],5,c);line([[10,-20],[10,-2]],5,c);line([[-4,0],[-4,24]],7,c);line([[4,0],[4,24]],7,c)}})}
function pole(sd,t){const[x,y]=P(sd*868,0,1.72);at(x,y,1,()=>{ell(0,0,26,8,'#0003');
 for(let i=0;i<9;i++){g.fillStyle=i%2?'#f5f5f5':'#31323c';g.fillRect(-7,-60*(i+1),14,60)}rr(-14,-10,28,12,4,'#31323c');
 const v=vehicle(t);rr(-36,-640,72,176,18,'#25262f');rr(-29,-633,58,162,14,'#363844');
 [['r','#ff4a3d'],['a','#ffb52b'],['g','#3fe07a']].forEach(([k,c],i)=>{const Y=-606+i*54;if(v==k)ell(0,Y,42,42,c+'44');ell(0,Y,21,21,v==k?c:'#1b1c23');if(v==k)ell(-6,Y-7,7,5,'#fff9')});
 const m=-sd;g.save();g.translate(m*-44,-385);line([[0,0],[m*40,0]],8,'#31323c');rr(-34,-64,68,128,12,'#25262f');
 const on=ped(t),left=Math.ceil(T.end-t);rr(-27,-57,54,54,8,on?'#1b1c23':'#401a1c');rr(-27,3,54,54,8,on?'#123a24':'#1b1c23');
 if(!on)man(0,-27,.68,'#ff5a4d',0,t);else{if(left>4||t%0.5<.3)man(0,33,.68,'#4cf08a',1,t);txt(left,0,-27,44,'#4cf08a')}g.restore();
 rr(-19,-178,38,56,8,'#f4b92f');ell(0,-146,11,11,t>27.6&&!on&&t<T.walk?'#ff5a4d':'#e9e9ee');})}
// ---------- watak ----------
function face(o,t,R){const lx=o.look*R*.32,b=(t+o.seed)%3.4<.13;for(const s of[-1,1]){const x=lx+s*R*.36*(1-abs(o.look)*.14);
  if(b||o.smileEyes){g.beginPath();g.arc(x,-R*.0+3,R*.13,PI+.2,-.2);g.lineWidth=3.4;g.strokeStyle=INK;g.stroke()}else{ell(x,0,R*.11,R*.145,INK);ell(x+1.5,-R*.06,R*.04,R*.045,'#fff')}
  ell(lx+s*R*.55,R*.32,R*.17,R*.1,'#f0705544');
  line([[x-R*.14,-R*.3+(s<0?0:-o.worry*5)*1],[x+R*.14,-R*.3+(s<0?-o.worry*5:0)]],3.2,o.brow)}
 ell(lx+o.look*4,R*.2,R*.09,R*.07,o.nose);
 const y=R*.44;if(o.talk>.06){const k=o.talk*.95+.1;ell(lx,y+2,R*.17,R*.17*k,'#8c2f3a')}
 else{g.beginPath();if(o.worry>.5)g.arc(lx,y+9,R*.17,PI+.4,-.4);else g.arc(lx,y-R*.1,R*.24,.35,PI-.35);g.lineWidth=3.4;g.strokeStyle='#8c2f3a';g.stroke()}}
const foot=(p,S,h)=>{const u=((p%1)+1)%1;return u<.5?[S*(1-4*u),0]:[-S+4*S*(u-.5),-h*sin(PI*(u-.5)*2)]};
function bag(x,y,s){at(x,y,s,()=>{g.beginPath();g.arc(0,8,17,PI,0);g.lineWidth=5;g.strokeStyle='#a8633a';g.stroke();
 ell(-11,10,9,16,'#5fae5c',-.3);ell(10,10,10,10,'#e9573f');line([[2,14],[6,-10]],7,'#e8c07a');g.beginPath();g.moveTo(-27,12);g.lineTo(27,12);g.lineTo(21,50);g.lineTo(-21,50);g.closePath();g.fillStyle='#d99a55';g.fill();line([[-24,25],[24,25]],3,'#b9783b');line([[-22,38],[22,38]],3,'#b9783b')})}
function hand(p,c){ell(p[0],p[1],9.5,9.5,c)}
// o: x,look,walk(jarak),moving,armF,armB (sasaran tangan setempat)
function boy(o,t){const Y=868,sk='#c98a5e';ell(o.x,Y+2,50,9,'#0003');g.save();g.translate(o.x,Y);const m=o.moving,p=o.walk/104,bob=m*abs(sin(p*TAU))*-4+(1-m)*sin(t*2.2)*1.2+(o.jump||0),d=o.dir||1;g.scale(d,1);
 const hip=[0,-78+bob],a=foot(p,26,16),b=foot(p+.5,26,16);
 const leg=(f,s,c)=>{const F=[lerp(s*11,f[0],m),-10+f[1]*m+(o.jump||0)*.9];const j=joint([hip[0]+s*5,hip[1]],F,lerp(34.3,37,m),lerp(34.3,37,m),-1);line(j,25,c);const e=j[2];line([[e[0]-2,e[1]+3],[e[0]+12,e[1]+4]],15,'#f8f8f8');line([[e[0]-7,e[1]+11],[e[0]+18,e[1]+11]],5,'#c5c9d2')};
 // beg sekolah
 const sB=[-13,-134+bob],sF=[13,-134+bob];
 const arm=(s,h,sl)=>{const j=joint(s,[h[0],h[1]+bob],31,33,1);line([j[1],j[2]],14,sk);line([j[0],j[1]],21,sl);hand(j[2],sk);return j[2]};
 arm(sB,o.armB,'#e3e8ef');leg(b,-1,'#1f2f5c');leg(a,1,'#28396d');
 rr(-49,-146+bob,38,66,14,'#e4574c');rr(-53,-114+bob,18,32,8,'#c84338');
 rr(-26,-150+bob,52,78,17,'#fbfbfb');rr(-26,-86+bob,52,13,4,'#28396d');line([[-10,-148+bob],[-15,-90+bob]],7,'#c84338');rr(4,-126+bob,14,14,3,'#e6ebf3');
 line([[-6,-152+bob],[1,-142+bob],[9,-152+bob]],4,'#cfd6e2');
 g.save();g.translate(3,-191+bob);g.rotate((o.tilt||0));const R=44,l=o.look*d;ell(-l*40,4,9,12,sk);ell(0,0,R,R*.97,sk);
 g.beginPath();g.arc(0,-3,R+3,PI*.93+l*.12,PI*2.07+l*.12);g.quadraticCurveTo(24+l*10,-32,6+l*14,-20);g.quadraticCurveTo(-20+l*10,-30,-R-1,8);g.fillStyle='#2a1d24';g.fill();line([[2,-45],[10,-54]],7,'#2a1d24');
 face({...o,look:l,seed:.7,brow:'#2a1d24',nose:'#b0734a'},t,R);g.restore();
 const H=arm(sF,o.armF,'#f1f4f8');if(o.bag)bag(H[0],H[1]+4,1);g.restore()}
function nenek(o,t){const Y=862,sk='#d9a47c';ell(o.x,Y+4,62,10,'#0003');g.save();g.translate(o.x,Y);const m=o.moving,p=o.walk/76,bob=m*abs(sin(p*TAU))*-3+(1-m)*sin(t*1.7)*1.5;
 const a=foot(p,19,8),b=foot(p+.5,19,8);for(const[f,s]of[[b,-1],[a,1]]){const x=lerp(s*14,f[0],m),y=f[1]*m;line([[x-6,y-6],[x+13,y-5]],13,'#7b4a3a')}
 const sw=m*sin(p*TAU)*5;const lean=10;
 g.beginPath();g.moveTo(-30,-130+bob);g.lineTo(34,-130+bob);g.quadraticCurveTo(42,-60,40+sw,-11);g.quadraticCurveTo(0,-4,-42+sw,-11);g.quadraticCurveTo(-42,-70,-30,-130+bob);g.fillStyle='#7d4f9e';g.fill();
 const arm=(s,h,c)=>{const j=joint(s,[h[0],h[1]+bob],42+al,44+al,1);line([j[1],j[2]],17,c);line([j[0],j[1]],25,c);hand(j[2],sk);return j[2]};
 const al=(o.reach||0)*max(0,hypot(o.armF[0]-30,o.armF[1]+176)/2-42.5);const sB=[-18+lean,-178+bob],sF=[20+lean,-176+bob];
 const back=()=>{const H=arm(sB,o.armB,'#a56cc4');if(o.bag)bag(H[0],H[1]+4,1)};back();
 g.beginPath();g.moveTo(-22+lean,-196+bob);g.quadraticCurveTo(lean,-206+bob,26+lean,-196+bob);g.quadraticCurveTo(46,-130,43+sw*.5,-64+bob);g.quadraticCurveTo(0,-54+bob,-44+sw*.5,-64+bob);g.quadraticCurveTo(-38,-130,-22+lean,-196+bob);g.fillStyle='#bd84d8';g.fill();
 for(const[x,y]of[[-20,-90],[8,-78],[28,-100],[-8,-122],[20,-135],[-28,-128]]){for(let i=0;i<5;i++)ell(x+cos(i*TAU/5)*4.5,y+bob+sin(i*TAU/5)*4.5,3.4,3.4,'#f7e1ff');ell(x,y+bob,2.6,2.6,'#f4c542')}
 // tongkat + tangan depan
 const cane=h=>line([[h[0]-14,h[1]-6],[h[0]-8,h[1]-13],[h[0]+1,h[1]-11],[h[0]+3,h[1]],[h[0]+5,o.caneY??2]],7,'#8a5a3c');
 if(o.cane=='F'){const j=joint(sF,[o.armF[0],o.armF[1]+bob],42,44,1);cane(j[2])}
 arm(sF,o.armF,'#cc98e4');
 // tudung
 const hy=-232+bob;g.beginPath();g.moveTo(-34+lean,hy);g.quadraticCurveTo(-46+lean,hy+58,-26+lean,hy+82);g.quadraticCurveTo(8+lean,hy+104,38+lean,hy+76);g.quadraticCurveTo(48+lean,hy+40,40+lean,hy);g.fillStyle='#f3c9b5';g.fill();
 g.save();g.translate(lean+5,hy);g.rotate(o.tilt||0);const l=o.look;ell(0,-3,52,52,'#f8d5c4');ell(l*7,3,40,40,sk);line([[l*7-33,-18],[l*7-16,-32],[l*7+16,-32],[l*7+33,-18]],7,'#f0f0f3');
 face({...o,seed:2,brow:'#d8d8de',nose:'#c08a63'},t,39);
 g.lineWidth=3;g.strokeStyle='#8a4b3a';for(const s of[-1,1]){g.beginPath();g.arc(l*12.5+s*14,0,11.5,0,TAU);g.stroke()}line([[l*12.5-3,-1],[l*12.5+3,-1]],3,'#8a4b3a');g.restore();
 if(o.cane=='B'){cane([o.armB[0],o.armB[1]+bob]);hand([o.armB[0],o.armB[1]+bob],sk)}
 g.restore()}
// ---------- arah lakon ----------
const mix=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k)];
function actors(t){const c=E(t,39,40)*0+cl((t-39)/11);const cross=1300*(c<.04?c*c/.08:c-.02)/.98;
 // Nenek
 const N={x:250,look:.5,worry:0,armF:[62,-108],armB:[-34,-104],cane:'F',bag:t<21.5,walk:0,moving:0,talk:0};
 N.worry=t<14.4?1:0;N.look=t<12?sin(t*1.5)*.75:t<24?-.75:.75;if(t>12&&t<14)N.look=lerp(sin(18)*.75,-.75,E(t,12,12.6));
 N.smileEyes=(t>20&&t<23)||(t>51.2);
 // Budak
 const B={x:150,look:.7,worry:0,armF:[20,-76],armB:[-22,-76],walk:0,moving:0,talk:0,bag:t>=21.5};
 if(t<14){const k=cl((t-9.6)/3.6),e=1-(1-k)**1.6;B.x=lerp(-120,130,e);B.walk=B.x;B.moving=k<=0||k>=1?0:E(1-k,0,.15);const s=sin(B.walk/104*TAU)*22*B.moving;B.armF=[8-s,-78];B.armB=[-8+s,-78]}
 else if(t<23.6){B.x=130;const wv=E(t,13.6,14)-E(t,16.4,16.9);B.armB=mix([-22,-76],[-62+sin(t*13)*8,-172],wv);B.armF=[20,-76];
  // ambil bakul
  const k=E(t,20.3,21.3);B.armF=mix(B.armF,[62,-98],k);N.armB=mix(N.armB,[-52,-104],E(t,20.3,21.3));
  if(t>21.5){const j=E(t,21.5,22.3);B.armF=mix([62,-98],[24,-76],j);N.armB=mix([-52,-104],[-26,-104],j)}B.smileEyes=t>19.6&&t<21}
 else{const k=E(t,23.6,25.6);B.x=lerp(130,384,k);B.walk=B.x;B.moving=sin(PI*cl((t-23.6)/2))**.5||0;const r=E(t,25.6,26.3)-E(t,28.6,29);B.armB=mix([-20+sin(B.walk/104*TAU)*18*B.moving,-78],[60,-148],r);B.armF=[24,-76]}
 if(t>31&&t<52){B.armB=[-22,-76]}
 if(t>=33.8){ // berpimpin
  const k=E(t,34.6,36);N.x=lerp(250,268,k)+cross;B.x=384+cross;N.moving=B.moving=(t>39&&t<50)?min(1,(t-39)*3,(50-t)*3):0;N.walk=B.walk=cross;
  N.cane=t>34.6?'B':'F';N.armB=mix([-26,-104],[-42-6*sin(cross/76*TAU)*N.moving,-104],k);if(t>34.6&&t<36)N.armF=mix([62,-108],[62,-92],k);
  if(t>=36)N.armF=[62,-92];N.caneY=2-max(0,sin(cross/76*TAU))*8*N.moving;
  const rel=E(t,51,51.8);if(t>34.6)B.armB=mix(mix([-22,-76],[-53,-87],k),[-22,-76],rel);
  if(t>36&&t<39){const L=t<36.9?1:t<37.9?-1:1,q=t<36.9?E(t,36,36.2):t<37.9?lerp(1,-1,E(t,36.9,37.1)):lerp(-1,1,E(t,37.9,38.1));B.look=N.look=q}
  else B.look=.75;
  
  if(t>40&&t<50){N.smileEyes=(t%5)>3.5;B.look=sin((t-40)*1.3)>.6?-.6:.75;N.look=.7}
  if(t>=50.4){const f=E(t,50.4,50.9);B.dir=t>50.65?-1:1;B.look=lerp(.75,-.75,f);N.look=.7;B.smileEyes=t>51.4;
   if(B.dir<0){B.armB=[-22,-76];B.armF=[24,-76]} // bakul dekat Nenek
   B.x-=16*E(t,50.9,51.4);const pat=E(t,51.4,52)-E(t,54.9,55.5);N.armF=N.armF;if(t>51)N.armF=t<51.4?mix([62,-92],[40,-104],E(t,51,51.4)):mix([40,-104],[96+sin(t*9)*6,-236],pat);N.reach=pat;
   if(t>56){B.armB=[-62+sin(t*12)*8,-172];B.jump=-abs(sin((t-56)*4.2))*16*E(t,56,56.4);N.armF=mix([40,-104],[76,-141],E(t,56,56.4))}}}
 N.talk=mulut('n',t);B.talk=mulut('b',t);
 return[{z:t>50.9?1.44:1.47,f:()=>nenek(N,t)},{z:1.45,f:()=>boy(B,t)}].map(a=>(a.N=N,a.B=B,a))}
// ---------- kamera ----------
function cam(t){if(t<5.2)return[960,540,lerp(1,1.08,E(t,0,5.2))];
 if(t<13.6)return[lerp(330,300,E(t,5.2,10)),lerp(720,690,E(t,5.2,10)),lerp(1.8,2.05,E(t,5.2,10))];
 if(t<23.6)return[240,690,lerp(2.05,2.25,E(t,14,20))];
 if(t<29)return[330,690,lerp(2.25,1.95,E(t,23.6,24.8))];
 if(t<31)return[430,360,lerp(2.9,3.2,(t-29)/2)];
 if(t<34)return[960,560,lerp(1.05,1.12,(t-31)/3)];
 if(t<35.4)return[430,400,lerp(3,3.4,(t-34)/1.4)];
 if(t<39){return[400,690,2]}
 if(t<50.4){const k=cl((t-39)/11);return[lerp(400,1560,k),lerp(690,660,E(t,39,42)),lerp(2,1.5,E(t,39,42))+.5*E(t,47.5,50.4)]}
 if(t<56)return[1640,lerp(660,690,E(t,50.4,52)),lerp(2,2.25,E(t,50.4,54))];
 return[lerp(1640,1200,E(t,56,57.3)),lerp(690,640,E(t,56,57.3)),lerp(2.25,1.36,E(t,56,57.3))]}
// ---------- belon kata ----------
function bubble(t,a,b,wx,wy,C,lines,side=0,tl=46){if(t<a||t>b)return;const x=960+(wx-C[0])*C[2],y=540+(wy-C[1])*C[2],s=pop(t,a)*(1-E(t,b-.2,b));if(s<=.01)return;
 g.font='800 50px Baloo';const w=max(...lines.map(l=>g.measureText(l).width))+80,h=lines.length*58+44,ox=cl(x+side*w*.3,w/2+40,1880-w/2)-x;
 at(x,y,s,()=>{g.shadowColor='#0003';g.shadowBlur=20;g.shadowOffsetY=6;g.beginPath();g.roundRect(ox-w/2,-h-tl,w,h,40);g.moveTo(-14,-tl-8);g.lineTo(0,0);g.lineTo(36,-tl-8);g.fillStyle='#fff';g.fill();g.shadowColor='transparent';
 lines.forEach((l,i)=>txt(l,ox,-h-tl+54+i*58,50,INK))})}
function chip(t,a,b,s,c='#28396d',y=960){if(t<a||t>b)return;const k=pop(t,a)*(1-E(t,b-.2,b));if(k<=.01)return;g.font='800 58px Baloo';const w=g.measureText(s).width+100;at(960,y,k,()=>{rr(-w/2,-50,w,100,50,c);txt(s,0,5,58,'#fff')})}
function heart(x,y,s,c){at(x,y,s,()=>{g.beginPath();g.moveTo(0,12);g.bezierCurveTo(-28,-8,-14,-28,0,-13);g.bezierCurveTo(14,-28,28,-8,0,12);g.fillStyle=c;g.fill()})}
// ---------- butang dekat ----------
function buttonShot(t){let G=g.createLinearGradient(0,0,0,1080);G.addColorStop(0,'#a5d8ee');G.addColorStop(.6,'#f3dcb6');G.addColorStop(1,'#c9b9a6');g.fillStyle=G;g.fillRect(0,0,1920,1080);
 for(let i=0;i<16;i++)ell((i*397+60)%1920,(i*211)%900+50,60+i*17%70,60+i*17%70,['#ffffff33','#ffd98a44','#86cf8f44','#f3a79b33'][i%4]);
 const z=lerp(1,1.08,E(t,26.6,29));at(960,540,z,()=>{const pr=E(t,27.35,27.55)-E(t,27.9,28.15),on=t>27.55;
 g.fillStyle='#31323c';g.fillRect(-75,-700,150,1400);g.fillStyle='#444654';g.fillRect(-75,-700,40,1400);
 rr(-238,-388,476,796,56,'#0002');rr(-240,-400,480,790,56,'#f4b92f');rr(-215,-375,430,740,40,'#ffcb48');
 rr(-180,-340,360,130,24,'#25262f');txt('TUNGGU',0,-270,84,on?'#ff6a55':'#4a3335');
 man(0,-105,1.7,INK,1,.2);txt('TEKAN UNTUK MELINTAS',0,-28,35,INK);
 ell(0,165,150,150,'#d99a1e');ell(0,165,132,132,'#7f8494');ell(0,165-14+pr*12,118,118,'#c3c8d4');ell(0,165-14+pr*12,100,100,on?'#ff6a55':'#e9ecf2');
 if(on){const k=cl((t-27.55)/.7);g.beginPath();g.arc(0,165,150+k*160,0,TAU);g.lineWidth=14*(1-k)+.01;g.strokeStyle='#fff';g.globalAlpha=1-k;g.stroke();g.globalAlpha=1}
 // tangan budak
 const k=E(t,26.6,27.3)-E(t,28.3,29),o=[lerp(-760,-10,k)+pr*8,lerp(700,185,k)-pr*8];g.translate(o[0],o[1]);const s='#c98a5e',d='#b0734a';
 line([[-330,290],[-900,700]],190,'#f1f4f8');line([[-225,205],[-420,355]],130,s);ell(-190,165,105,92,s,.6);
 line([[-150,120],[0,0]],54,s);ell(4,-4,17,13,'#e8b592',-.7);
 line([[-130,185],[-78,172],[-112,212]],50,d);line([[-150,225],[-108,216],[-140,248]],46,d);line([[-215,110],[-160,72]],48,s);});}
// ---------- bingkai ----------
function render(t){g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;
 if(t>=26.6&&t<29)buttonShot(t);
 else{const C=cam(t),hw=960/C[2],hh=540/C[2];C[0]=cl(C[0],hw,1920-hw);C[1]=cl(C[1],hh-40,1080-hh);
  g.save();g.translate(960,540);g.scale(C[2],C[2]);g.translate(-C[0],-C[1]);backdrop(t);
  const A=actors(t),N=A[0].N,B=A[0].B;[...cars(t),{z:1.72,f:()=>pole(-1,t)},{z:1.721,f:()=>pole(1,t)},...A].sort((a,b)=>b.z-a.z).forEach(o=>o.f());
  if(t>51.6)for(let i=0;i<9;i++){const k=((t-51.6)*.45+i*.37)%1;g.globalAlpha=sin(PI*k);heart(lerp(N.x,B.x,(i*.41)%1)+sin(k*6+i)*12,600-k*130,.55+.35*((i*.3)%1),['#ff5d73','#ff8fa3','#ffc24b'][i%3]);g.globalAlpha=1}
  if(t>9&&t<12&&N.worry)at(N.x+62,555+sin(t*3)*4,pop(t,9.2)*(1-E(t,11.7,11.98))+.001,()=>{ell(-22,34,6,6,'#fff');ell(-10,18,10,10,'#fff');ell(32,-22,56,42,'#fff');txt(t%3<1.5?'?':'...',32,-20,56,'#e4574c')});
  g.restore();
  bubble(t,6.1,8.9,262,568,C,['Aduh, banyaknya kereta…'],.4);
  bubble(t,41.1,43.8,A[0].N.x,568,C,['Perlahan-lahan ya, cu.']);bubble(t,44.2,46.2,A[0].B.x,618,C,['Baik, Nek!'],.4);
  bubble(t,14,16.8,150,618,C,['Nenek nak melintas?','Mari saya tolong!'],.3,135);
  bubble(t,16.85,19.8,262,568,C,['Boleh, cu.','Terima kasih!'],.6);
  bubble(t,20,22.9,150,618,C,['Biar saya bawa bakul ini.'],.3,150);
  bubble(t,51.4,54.3,N.x,568,C,['Terima kasih!','Baiknya hati kamu.']);
  bubble(t,54.4,56.1,B.x,618,C,['Sama-sama, Nek!'],.35,70);
  chip(t,23.7,26.5,'Kita tekan butang dahulu');chip(t,31.2,33.9,'Tunggu kereta berhenti','#d2463c');chip(t,34.1,35.3,'Lampu hijau!','#23935a');
  chip(t,36,36.95,'Pandang kanan…');chip(t,37,37.95,'…kiri…');chip(t,38,39,'…dan kanan lagi');chip(t,46.4,49.8,'Lintas perlahan-lahan bersama','#23935a');
 }
 // tajuk
 if(t<5.2){const o=1-E(t,4.5,5);g.globalAlpha=o;const s=pop(t,.7);if(s>0.01)at(960,250,s,()=>{g.lineJoin='round';g.font='800 200px Baloo';g.textAlign='center';g.textBaseline='middle';g.lineWidth=40;g.strokeStyle='#28396d';g.strokeText('Mari, Nenek!',0,0);txt('Mari, Nenek!',0,0,200,'#ffd24a')});
  const s2=pop(t,1.4);if(s2>.01)at(960,420,s2,()=>{rr(-440,-42,880,84,42,'#fff');txt('Kisah kecil di lampu isyarat',0,4,52,'#28396d')});g.globalAlpha=1}
 if(t>56.4){for(let i=0;i<70;i++){const x=(i*277)%1920+sin(t*2+i)*30,y=((t-56.4)*(230+i*7%160)-((i*83)%700))-20;g.save();g.translate(x,y);g.rotate(t*3+i);g.fillStyle=COL[i%6];g.fillRect(-9,-5,18,10);g.restore()}
  const s=pop(t,57);if(s>.01)at(690,330,s,()=>{g.lineJoin='round';g.font='800 130px Baloo';g.textAlign='center';g.textBaseline='middle';g.lineWidth=30;g.strokeStyle='#28396d';for(const[l,y]of[['Kecil-kecil pun',-70],['boleh membantu!',70]]){g.strokeText(l,0,y);txt(l,0,y,130,'#ffd24a')}})}
 // iris buka & tutup
 const ir=t<1?E(t,0,1):t>59?1-E(t,59,59.8):1;if(ir<1){g.beginPath();g.rect(0,0,1920,1080);g.arc(t>30?1500:960,t>30?800:560,ir*1750,0,TAU,true);g.fillStyle='#28396d';g.fill('evenodd')}
}
const ready=Promise.all(['600','800'].map(w=>document.fonts.load(w+' 50px Baloo')));
if(!location.hash.includes('render'))ready.then(()=>{const s=performance.now();(function f(){render(((performance.now()-s)/1000)%60);requestAnimationFrame(f)})()});
