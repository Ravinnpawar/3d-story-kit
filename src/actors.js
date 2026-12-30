// Characters. Each one returns {G, pose}: G is moved around by the story, pose() sets the face.
// Pebble is only a demo. Design your own character and replace it.
import {T,M,mesh,ball,tube,eye,rnd,cl,blush,ACTORS} from './engine.js';

export function pebble(){
  const G=new T.Group(),B=new T.Group();G.add(B);ACTORS.add(G);
  const RX=1.05,RY=.92,CY=.88,skin='#7f93ad';
  // surf: how far forward the body is at (x,y), so face parts sit on it
  const surf=(x,y)=>Math.sqrt(Math.max(.01,1-(x/RX)**2-((y-CY)/RY)**2))*.95;
  const geo=new T.SphereGeometry(1,96,72),P=geo.attributes.position,C=[],a=new T.Color('#8ea2bb'),b=new T.Color('#5d7089'),c=new T.Color();
  for(let i=0;i<P.count;i++){let x=P.getX(i),y=P.getY(i),z=P.getZ(i);const n=Math.sin(x*4+1)*Math.sin(y*5+z*3)*.5+Math.sin(z*7+x*3)*.3;const k=1+n*.035*(z>.3?.25:1);
    P.setXYZ(i,x*RX*k,Math.max(-CY+.02,y*RY*k),z*.95*k);c.copy(a).lerp(b,cl(.35+n*.45-y*.25));C.push(c.r,c.g,c.b)}
  geo.setAttribute('color',new T.Float32BufferAttribute(C,3));geo.computeVertexNormals();
  mesh(geo,new T.MeshStandardMaterial({vertexColors:true,roughness:.85}),B).position.y=CY;
  // moss cap with a small flower
  const moss=new T.Group();moss.position.y=CY;B.add(moss);
  for(let i=0;i<150;i++){const u=Math.acos(1-rnd(i)*.24),v=rnd(i+1)*6.283,m=ball(.08+rnd(i+2)*.09,M(['#5fa348','#74b957','#4c8c3f'][i%3],{roughness:1}),moss,Math.sin(u)*Math.cos(v)*RX,Math.cos(u)*RY,Math.sin(u)*Math.sin(v)*.95);m.scale.y=.6}
  const fl=new T.Group();fl.position.set(.32,1.0,.1);moss.add(fl);tube([[0,-.1,0],[.02,.12,0],[0,.28,0]],.022,M('#4c9a40'),fl,10);
  for(let k=0;k<6;k++){const p=ball(.09,M('#ffb3d1'),fl,Math.cos(k*1.047)*.12,.32,Math.sin(k*1.047)*.12);p.scale.y=.4}ball(.075,M('#ffcf3d'),fl,0,.35,0);
  // face
  const eL=eye(B,.29,skin,-.34,1.05,.7,'#2f6f8f'),eR=eye(B,.29,skin,.34,1.05,.7,'#2f6f8f');
  const dark=M('#33435a',{roughness:.9});
  const brow=s=>{const g=new T.Group();g.position.set(s*.36,1.43,.76);B.add(g);tube([[-.2,0,-.06],[0,.05,.02],[.2,0,-.06]],.045,dark,g,16);return g};const bL=brow(-1),bR=brow(1);
  const grid=(w,hf)=>{const n=26,m=12,p=[],x=[];for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){const u=i/n*2-1,[X,Y,o]=hf(u,j/m);p.push(X*w,Y,surf(X*w,Y)+o);if(i<n&&j<m){const q=j*(n+1)+i;x.push(q,q+n+1,q+1,q+1,q+n+1,q+n+2)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(x);g.computeVertexNormals();return g};
  for(const s of[-1,1]){const g=new T.PlaneGeometry(.42,.34,10,10),q=g.attributes.position;for(let i=0;i<q.count;i++){const x=q.getX(i)+s*.6,y=q.getY(i)+.72;q.setXYZ(i,x,y,surf(x,y)+.03)}g.computeVertexNormals();B.add(new T.Mesh(g,new T.MeshStandardMaterial({map:blush,transparent:true,depthWrite:false})))}
  const smile=tube(Array.from({length:9},(_,i)=>{const x=-.24+i*.06,y=.6+(x/.24)**2*.09;return[x,y,surf(x,y)+.01]}),.026,dark,B);
  const lips=[];const open=new T.Group();B.add(open);
  const lip=(w,col,o,y)=>{const m=mesh(new T.BufferGeometry(),M(col,{roughness:.5,side:T.DoubleSide}),open,0);lips.push(k=>{m.geometry.dispose();m.geometry=grid(w,(u,v)=>[u,y(u,v,k),o])})},arc=u=>Math.sqrt(Math.max(0,1-u*u));
  lip(.24,'#3a0c14',.04,(u,v,k)=>.68-v*.3*k*arc(u));lip(.13,'#e8696a',.055,(u,v,k)=>.68-.2*k-v*.09*k*arc(u)); // mouth, tongue
  return{G,pose({lx=0,ly=0,blink=0,mouth=0,brow=0,squash=0,tilt=0}={}){
    eL.set(lx,ly,Math.max(.04,blink));eR.set(lx,ly,Math.max(.04,blink));
    bL.rotation.z=.1+brow*.3;bR.rotation.z=-.1-brow*.3;bL.position.y=bR.position.y=1.43+brow*.04;
    const o=mouth>.1;open.visible=o;smile.visible=!o;if(o)lips.forEach(f=>f(.35+mouth*.65));
    B.scale.set(1+squash*.5,1-squash,1+squash*.5);B.rotation.z=tilt;fl.rotation.z=tilt*2}}}
