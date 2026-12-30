// The story: which shot is on screen at time t (seconds), and what everyone does in it.
import {start,shoot,words,table,voice,keys,blinks,ease,back,lerp,W,H} from './engine.js';
import {pebble} from './actors.js';

const P=pebble(),tab=table();
const tall=H>W,far=tall?1:.72; // landscape needs less distance than portrait

start(t=>{
  if(t<4){ // shot 1: Pebble pops up behind the table and looks for the cake
    const u=t;tab.visible=true;tab.position.set(0,0,.35);
    const up=lerp(-1.9,.5,back((u-.3)/.5));P.G.position.set(0,up,-1.5);
    P.pose({lx:keys(u,[[0,0],[1.1,-1],[1.8,1],[2.6,0]]),ly:u>2.6?-.5:0,blink:blinks(u,[1.45,2.5]),brow:u>2.6?1:.3,squash:u<.9?Math.sin(u*14)*.04:0,mouth:voice(t)});
    const z=ease(u/4);
    shoot({name:'table',t,u,cam:{p:[0,lerp(3.5,3.2,z),lerp(9.4,8.5,z)*far],l:[0,1.75,-.4]},base:{p:[0,3.4,9*far],l:[0,1.75,-.4]}});
    words('WHO ATE MY',.5,tall?.17:.12,.1,'#fff',back((u-1.8)/.35));
    words('CAKE?',.5,tall?.25:.24,.17,'#ffd23f',back((u-2.1)/.35),-.03);
  }else{ // shot 2: close-up
    const u=t-4;tab.visible=false;P.G.position.set(0,0,0);
    P.pose({lx:keys(u,[[0,0],[1.2,.9],[2.2,0]]),blink:blinks(u,[.9,2.1,3.2]),brow:.8,mouth:Math.max(voice(t),u>.2&&u<1?Math.abs(Math.sin(u*13))*.9:0),tilt:Math.sin(u*3)*.03});
    const z=ease(u/4);
    shoot({name:'close',t,u,cam:{p:[0,1.9,lerp(7.4,6.6,z)*far],l:[0,1.35,0]},base:{p:[0,1.9,7*far],l:[0,1.35,0]}});
    words('YOUR STORY HERE',.5,tall?.17:.14,.105,'#ffd23f',back((u-.3)/.35),-.02);
  }
});
