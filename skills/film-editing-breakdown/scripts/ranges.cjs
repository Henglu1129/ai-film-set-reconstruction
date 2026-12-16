'use strict';
const {groups}=require('./plan.cjs');
module.exports=function ranges({get,by,fps}){
function spec(k,n){
 const cue=by(k,n),ids=cue?cue.selected:[n];
 return {cue,ids,k,n};
}
const sec=v=>(v/fps).toFixed(2)+'s';
function filmScale(n){
 const d=spec('时',n),zoom=d.cue?.zoom;
 const advance=k=>zoom&&k>=zoom.from?zoom.factor:1;
 const factor= (990-(zoom?22:0))/d.ids.reduce((total,k)=>total+(get(k).b-get(k).a)*advance(k),0);
 let x=45;
 const cells=d.ids.map((k,i)=>{
   let s=get(k); if(zoom&&k===zoom.from)x+=22;
   const a=x; x+=(s.b-s.a)*advance(k)*factor;
   return {k,a,b:x,s,text:sec(s.b-s.a)};
 });
 const active=cells.find(q=>q.k===n);
 return {...d,cells,zoom,p:f=>active.a+(f-active.s.a)*(active.b-active.a)/(active.s.b-active.s.a)};
}
function photoScale(n){
 const d=spec('景',n);
 const count=d.ids.length,gap=count>=5?11:14,step=(990+gap)/count;
 const cells=d.ids.map((k,i)=>({k,a:Math.round(45+step*i),b:Math.round(45+step*(i+1)-gap)}));
 return {...d,cells};
}
function audioScale(n){
 const d=spec('声',n), dots=!!d.cue?.events,x0=125,x1=1035;
 const ids=d.ids,st=get(ids[0]).a,end=get(ids.at(-1)).b;
 const split=dots||ids.length!==ids.at(-1)-ids[0]+1;
 const cells=ids.map((k,i)=>{
   let s=get(k), a,b;
   if(split){const span=(x1-x0+10)/ids.length;a=x0+span*i;b=a+span-10}
   else {a=x0+(s.a-st)*(x1-x0)/(end-st);b=x0+(s.b-st)*(x1-x0)/(end-st)}
   return {k,a,b,s,from:x=>(s.a+Math.max(0,Math.min(1,(x-a)/(b-a)))*(s.b-s.a))/fps,
   pos:f=>a+(f-s.a)*(b-a)/(s.b-s.a)};
 });
 const active=cells.find(z=>z.k===n);
 return {...d,cells,dots,split,x0,x1,p:active.pos};
}
return {filmScale,photoScale,audioScale,groups};
}
