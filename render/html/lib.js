// Small animation helpers. Every value comes from the time T, so any frame can be drawn on its own.
// P(a,b) goes 0 to 1 between two times, K() is keyframes, stamp() and pop() bring things in.
let T=0;const $=i=>document.getElementById(i);
const cl=x=>x<0?0:x>1?1:x,io=x=>x*x*x*(x*(6*x-15)+10),out=x=>1-Math.pow(1-x,3),inn=x=>x*x*x,bk=x=>x<=0?0:x>=1?1:1+2.2*Math.pow(x-1,3)+1.2*Math.pow(x-1,2),lin=x=>x;
const P=(a,b,e=io)=>e(cl((T-a)/(b-a))),mix=(a,b,p)=>a+(b-a)*p;
// keyframes: [[t,v],...]
const K=(k,e=io)=>{if(T<=k[0][0])return k[0][1];for(let i=1;i<k.length;i++)if(T<k[i][0])return mix(k[i-1][1],k[i][1],e((T-k[i-1][0])/(k[i][0]-k[i-1][0])));return k[k.length-1][1]};
function st(i,o){const e=typeof i=='string'?$(i):i;const op=o.o??1;if(op<=0.001){e.style.visibility='hidden';return}e.style.visibility='inherit';e.style.opacity=op;
 e.style.transform=`${o.pre||''} translate3d(${(o.x||0).toFixed(2)}px,${(o.y||0).toFixed(2)}px,0) rotateX(${o.rx||0}deg) rotateY(${o.ry||0}deg) rotate(${(o.r||0).toFixed(3)}deg) scale(${(o.s??1).toFixed(4)})`}
// stamp in: lands exactly at t
const stamp=(i,t,o={})=>{const p=P(t-.13,t+.03,inn);st(i,{...o,s:mix(1.7,1,p)*(o.s||1),o:p>0?cl(p*2.2):0})};
const pop=(i,t,o={},d=.36)=>{const p=P(t-.1,t-.1+d,bk);st(i,{...o,s:(o.s||1)*mix(.6,1,p),o:cl((T-t+.1)/.1)})};
// scenes on a big wall; cam = [x,y,zoom]
function scenes(list,cx,cy,z){for(const [id,x,y] of list){const e=$(id),dx=(x-cx)*z,dy=(y-cy)*z;const vis=Math.abs(dx)<innerWidth*(1+z)/2+20&&Math.abs(dy)<innerHeight*(1+z)/2+20;e.style.display=vis?'block':'none';if(vis)e.style.transform=`translate(${dx.toFixed(2)}px,${dy.toFixed(2)}px) scale(${z.toFixed(4)})`}}
