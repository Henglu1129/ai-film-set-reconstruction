'use strict';
const paths=require('node:path');
const os=require('node:os');
let canvas;
try{canvas=require('@napi-rs/canvas')}catch{
  try{canvas=require(paths.join(os.homedir(),'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@napi-rs/canvas'))}
  catch{throw Error('需要 @napi-rs/canvas，请查看制作手册中的 NODE_PATH 设置')}
}
const {createCanvas,ImageData,GlobalFonts}=canvas;
if(!GlobalFonts.registerFromPath(paths.join(__dirname,'../assets/SourceHanSansCN-Normal.otf'),'SHNormal'))throw Error('缺少思源黑体');
function bitmap(width,height,bytes){
 const cv=createCanvas(width,height);
 cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(bytes.buffer,bytes.byteOffset,bytes.length),width,height),0,0);
 return cv;
}
function layout(p,imgs,firstImages,{lanes,peak}){
const {table,shots,by,stamp,pad,fps,keys,title:movieTitle,intensity,multiple}=p;
const {filmScale,photoScale,audioScale,groups}=require('./ranges.cjs')(p);
const bg='#0e1115',fg='#f2f4f7',dim='#a6b0bd',gold='#ffd134',line='#343c46',left=45,right=1035,w=990;
const cn='"SHNormal","PingFang SC",sans-serif',num='"Helvetica Neue",sans-serif';
const amber='#ffe8a4',orange='#f89b83',blue='#81dce2',light='#d7e0ea';
const get=n=>shots[n-1],sec=v=>(v/fps).toFixed(2);
let ctx;
function box(x,y,a,b,c){ctx.fillStyle=c;ctx.fillRect(x,y,a,b)}
function path(pts,c,d=0){ctx.beginPath();pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));if(d){ctx.strokeStyle=c;ctx.lineWidth=d;ctx.stroke()}else{ctx.closePath();ctx.fillStyle=c;ctx.fill()}}
function rule(x,y,x2,y2,c,d=1){path([[x,y],[x2,y2]],c,d)}
function t(s,x,y,sz,c=fg,wt=400,align='left',font=cn){
ctx.fillStyle=c;ctx.textAlign=align;ctx.font=wt+' '+sz+'px '+font;ctx.textBaseline='alphabetic';ctx.fillText(s,x,y);return ctx.measureText(s).width}
function txtParts(a,x,y,align='left',draw=true){
 const m=a.map(([str,sz,col,weight,f])=>{ctx.font=(weight||400)+' '+sz+'px '+(f||cn);return ctx.measureText(str).width});
 const size=m.reduce((p,n)=>p+n,0);if(!draw)return size;if(align=='center')x-=size/2;if(align=='right')x-=size;
 a.forEach(([str,sz,col,weight,f,dy],i)=>{t(str,x,y+(dy||0),sz,col,weight,'left',f);x+=m[i]});return size
}
function pointer(x,y,rot=1){path([[x-10,y],[x+10,y],[x,y+rot*12]],gold)}
function header(){
 ctx.font='400 32px '+cn;
 const textW=ctx.measureText(movieTitle).width,mark=50;
 if(textW+mark>990)throw Error('标题过长，请压缩片名或副标题');
 const x=(1080-mark-textW)/2;
 for(let i=0;i<3;i++){let a=x+i*10;path([[a,51.5],[a+7,28.5],[a+13.6,28.5],[a+6.6,51.5]],'#edc753')}
 t(movieTitle,x+mark,52,32,'#eef0f3',400);
}
function bracket(a,b,y){
  if(b-a<2)return;
  path([[a+1,y-7],[a+1,y],[b-1,y],[b-1,y-7]],'#b69a43',2);
}
const baselines={时:791,景:1114,声:1399};
const pairs={时:[773,811],景:[1079,1118],声:[1379,1417]};
const capDim=[135,143,153],capGold=[255,211,80];
function capColor(c,f,n){
 if(!multiple(n))return '#f1f3f6';
 const k=intensity(c,f,n);
 return 'rgb('+capDim.map((x,j)=>Math.round(x+(capGold[j]-x)*k)).join(',')+')'
}
function wrap(c){
 const s=c.copy;
 const width=z=>ctl.measureText(z).width;
 if(width(s)<=990)return [s];
 const suitable=[];
 for(let j=1;j<s.length;j++){
   const a=s.slice(0,j),b=s.slice(j);
   if('，。：；？！、'.includes(b[0])||width(a)>990||width(b)>990)continue;
   const punctuation='，。；、？！'.includes(a.at(-1));
   const score=Math.abs(width(a)-width(b))+(punctuation?0:1250);
   suitable.push({score,rows:[a,b]});
 }
 if(!suitable.length)throw Error('句子超过两行 '+c.id);
 return suitable.sort((a,b)=>a.score-b.score)[0].rows;
}
function caption(c,f,n){
 if(!c||!c.copy)return;
 const ys=c.rows.length===2?pairs[c.k]:[baselines[c.k]],color=capColor(c,f,n);
 c.rows.forEach((s,i)=>t(s,540,ys[i],c.size,color,400,'center'));
}
function brief(label){
 return label.replace(/^(双人|侧脸|局部|俯拍)(.{2,})$/,'$2');
}
const sizes=['',...shots.map(s=>s.size)];
function sized(label,x,y,max,sz,col){
 ctx.font='400 '+sz+'px '+cn;
 const fit=Math.min(1,max/ctx.measureText(label).width);
 if(fit<.7)throw Error('请缩短景别标签 '+label);
 ctx.save();ctx.translate(x,0);ctx.scale(fit,1);t(label,0,y,sz,col,400,'center');ctx.restore();
}
const typeSize=30; // all three category titles and all captions
function icon(k,x,y,col){
 ctx.save();ctx.translate(x,y);ctx.lineCap='round'; ctx.lineJoin='round';
 if(k==='时'){
   ctx.strokeStyle=col;ctx.lineWidth=2.4;ctx.beginPath();ctx.arc(0,0,12,0,Math.PI*2);ctx.stroke();
   path([[0,-7],[0,0],[5,3]],col,2.5)
 }else if(k==='景'){
   for(let i of [-1,1])for(let j of [-1,1])path([[i*6,j*11],[i*13,j*11],[i*13,j*4]],col,2.6);
   ctx.strokeStyle=col;ctx.lineWidth=2;ctx.strokeRect(-5,-4,10,8);
 }else {
   [3,8,13,6,10,4].forEach((h,i)=>rule(-12.5+5*i,-h,-12.5+5*i,h,col,2.6));
 }
 ctx.restore();
}
function title(y,d,hint=''){
 const {k,ids,cue,n}=d;
 const tagWidth=keys[k].length*typeSize+74;
 ctx.save();ctx.beginPath();ctx.roundRect(left+.8,y-24,tagWidth-1.6,48,9);
 ctx.fillStyle='rgba(246,204,105,.095)';ctx.fill();ctx.strokeStyle='rgba(246,204,105,.33)';ctx.lineWidth=1.45;ctx.stroke();ctx.restore();
 icon(k,left+27,y,'#f2cb68');
 t(keys[k],left+54,y+11,typeSize,'#f0e9d9');
 if(hint)t(hint,left+tagWidth+24,y+8,22,'#bfc6ce');
 if(cue){
   let ref=groups(ids).replaceAll('、',' · ');
   const sz=txtParts([['第 ',22,dim,400],[ref,27,'#ead083',400,num],[' 镜',22,dim,400]],right,y+9,'right');
   if(ids.length>1){
     const count=ids.length,step=19,x=right-sz-20-step*count;
     ids.forEach((id,i)=>box(x+i*step,y-2,step-4,5,id===n?gold:'#615942'))
   }
 }
}
function durationText(cell){
 const wid=cell.b-cell.a, narrow=wid<79,medium=wid<101;
 const font=narrow?'"Arial Narrow",sans-serif':num;
 let sz=narrow?(wid<57?24:27):medium?28:30;
 ctx.font='400 '+sz+'px '+font;
 const width=ctx.measureText(cell.text).width;
 const fit=Math.min(1,(wid-6)/width);
 if(fit<.55)throw Error('第 '+cell.k+' 镜时长数字过窄，请分组或标明局部放大倍率');
 return {font,sz,fit};
}
function film(d){
 const ys=630,h=93,{cells,n,cue,zoom}=d;
 const zoomed=zoom?cells.filter(c=>c.k>=zoom.from):[];
 const sum=zoomed.reduce((acc,z)=>acc+z.s.b-z.s.a,0);
 title(574,d,zoom?'末 '+zoomed.length+' 镜 ×'+zoom.factor+'   ·   共 '+sec(sum)+'s':'');
 for(const cell of cells){
   const {k,a,b,text}=cell,active=n===k;
   const l=a+(a>left?1.35:0),r=b-(b<right-0.001?1.35:0);
   const body=active?(cells.length===1?'#55492b':'#ffdb5c'):cue?'#343f4c':'#27313c';
   box(l,ys,r-l,h,active?gold:cue?'#687481':'#515b69');
   box(l,ys+17,r-l,h-34,body);
   const {font,sz,fit}=durationText(cell);
   ctx.save();ctx.translate((a+b)/2,0);ctx.scale(fit,1);
   t(text,0,ys+46+sz*.36,sz,active?(cells.length===1?'#ffe397':bg):cue?fg:'#c8d0da',400,'center',font);ctx.restore();
 }
 if(zoom){
   const x=cells.find(c=>c.k===zoom.from).a-11;
   for(let j of [-5,5])rule(x-4+j,ys+68,x+4+j,ys+25,'#afb7c4',2.8);
 }
 for(let k=0;k<49;k++)for(const v of [ys+4,ys+h-12]){
  ctx.beginPath();ctx.roundRect(left+5.4+w/49*k,v,9.4,8,1.7);ctx.fillStyle=bg;ctx.fill()
 }
 if(cue)bracket(left,right,741);
 rule(left,827,right,827,line,1.5);
}
function border(x,y,width,height,active){
 const s=active?4:1.6;
 ctx.strokeStyle=active?gold:'#687684';ctx.lineWidth=s;ctx.strokeRect(x+s*.5,y+s*.5,width-s,height-s)
}
function inShot(d){
 title(863,d);
 for(let j=0;j<2;j++){
   const x=j?547:45,y=899;
   box(x,y,488,136,j?'#29271e':'#1b222b');
   border(x,y,488,136,j);
   const cx=x+401;
   t(j?'当前':'起幅',cx,y+56,25,j?'#ffda68':light,400,'center');
   if(!j)t('0.00s',cx,y+99,25,dim,400,'center',num)
 }
 bracket(left,right,1045);rule(left,1147,right,1147,line,1.5);
}
function gallery(d){
 const {n,cells,cue}=d;
 if(cue?.live)return inShot(d);
 const compact=cue?.rows.length===2;
 title(863,d);
 for(let {k,a,b} of cells){
   const width=b-a,active=k===n,tc=active?'#ffda68':light;
   if(cells.length<=2){
     const y=compact?897:911,h=compact?130:140,iw=h*2.4,rest=width-iw;
     box(a,y,width,h,active?'#29271e':'#1b222b');
     if(cells.length===2){
       ctx.drawImage(imgs[k],a,y,iw,h);
       const sx=a+iw+rest*.5;
       txtParts([['第 ',20,tc,400],[pad(k),26,tc,400,num],[' 镜',20,tc,400]],sx,y+57,'center');
       const label=brief(sizes[k]);
       sized(label,sx,y+103,rest-14,label.length>5?22:label.length>3?24:26,active?fg:'#ced4dc');
     }else{
       ctx.drawImage(imgs[k],a+rest/2,y,iw,h);
       t('第 '+pad(k)+' 镜',a+rest/4,y+h/2+10,26,tc,400,'center');
       sized(sizes[k],b-rest/4,y+h/2+10,rest/2-16,26,tc);
     }
     border(a,y,width,h,active);
   }else{
     const many=cells.length>4;
     const h=compact?Math.min(110,Math.round(width/2.4)):Math.round(width/2.4),top=compact?Math.round(952-h/2):cells.length===3?899:Math.round((many?962:957)-h/2);
     if(compact){
       const realW=2.4*h;
       box(a,top,width,h,active?'#282820':'#1c232b');
       ctx.drawImage(imgs[k],a+(width-realW)/2,top,realW,h);
     }else ctx.drawImage(imgs[k],a,top,width,h);
     border(a,top,width,h,active);
     const label=brief(sizes[k]);
     sized(pad(k)+'  '+label,a+width*.5,top+h+(compact?26:cells.length===3?27:34),width-2,24,active?'#f6d566':cue?fg:dim);
   }
 }
 if(cue)bracket(left,right,compact?1045:1072);
 rule(left,1147,right,1147,line,1.5);
}

function wave(cell,yy,h,ranges,color,proportion=1){
 const {a,b,from}=cell;
 const steps=Math.max(1,Math.round((b-a)/2.05)),span=(b-a)/steps;
 for(let i=0;i<steps;i++){
   const v=peak(ranges,from(a+span*i),from(a+span*(i+1)));
   if(v>.008){let half=Math.min(h,(v*h*.93+.7)*proportion);box(a+(i+.07)*span,yy-half,span*.86,2*half,color)}
 }
}
function tapComparison(d){
 const {cells,n,x0,x1}=d;
 // Each column holds exactly one shot, time-normalized locally.
 // Durations beneath are calculated in the original, unabridged mix.
 const timings=d.cue.events,tracks=lanes(n);
 const [voiceTitle,voice]=tracks.length>1?tracks[0]:['原声',[[0,p.frames/fps]]];
 const [eventTitle,knocks]=tracks.length>1?tracks[1]:['事件',timings.map(t=>[t-.045,t+.55])];
 t(voiceTitle,left,1245,24,orange);t(eventTitle,left,1291,24,blue);t('间隔',left,1340,23,dim);
 for(const [i,cell] of cells.entries()){
    const {a,b,k,pos}=cell;
    const now=k===n,x=(a+b)*.5;
    box(a,1216,b-a,94,now?'#302c20':'#181f27');
    rule(a,1238,b,1238,'#475463',1.2);rule(a,1283,b,1283,'#475463',1.2);
    wave(cell,1238,20,voice,orange);wave(cell,1283,21,knocks,blue);
    let xp=pos(timings[i]*fps);box(xp-1.1,1260,2.2,45,'#96edf1');
    rule(x,1328,x,1337,'#a8c5ce',2);
    if(i>0){
       const prev=cells[i-1],px=(prev.a+prev.b)*.5,xc=(px+x)/2;
       const label=(timings[i]-timings[i-1]).toFixed(2)+'s';
       rule(px,1332,xc-44,1332,'#596d78',1.5);rule(xc+44,1332,x,1332,'#596d78',1.5);
       t(label,xc,1339,22,'#c4e3e9',400,'center',num);
    }
 }
}
function sound(d){
 const {n,cue,cells,x0,x1}=d;
 title(1182,d,d.dots?'分镜对照 · 实际间隔':d.split?'分镜对照':lanes(n).length>1?'混音分段标注':'');
 if(d.dots)tapComparison(d);
 else {
   const focus=cells.find(q=>q.k===n);
   box(focus.a,1227,focus.b-focus.a,110,'#28271f');
   const tracks=lanes(n);
   for(let cell of cells.slice(1))rule(cell.a,1227,cell.a,1337,'#434951',1.45);
   for(const [i,[name,ranges]] of tracks.entries()){
      const y=tracks.length===1?1282:1251+61*i,col=i?blue:orange;
      t(name,left,y+9,26,col);
      rule(x0,y,x1,y,'#485362',1.5);
      for(const cell of cells)wave(cell,y,27,ranges,col);
   }
 }
 if(cue)bracket(x0,x1,cue.rows.length===2?1344:1350);
}
let shotNow,time,aud;
const base=createCanvas(1080,1440),can=createCanvas(1080,1440),ctl=can.getContext('2d');
for(const c of table){
 ctl.font='400 '+typeSize+'px '+cn;
 c.rows=wrap(c);c.size=typeSize;
}
function prepare(n){
 shotNow=n;time=filmScale(n);aud=audioScale(n);
 ctx=base.getContext('2d');box(0,0,1080,1440,bg);header();
 film(time);gallery(photoScale(n));sound(aud);
}
function frame(f,n,raw){
 if(shotNow!==n)prepare(n);
 ctx=ctl;ctx.drawImage(base,0,0);
 ctx.putImageData(new ImageData(new Uint8ClampedArray(raw.buffer,raw.byteOffset,raw.length),1080,450),0,80);
 if(by('景',n)?.live){
   ctx.drawImage(firstImages[n],49,902,312,130);
   ctx.drawImage(can,0,80,1080,450,551,902,312,130);
   t(sec(f-get(n).a)+'s',948,998,25,fg,400,'center',num);
 }
 for(let key of ['时','景','声'])caption(by(key,n),f,n);
 let x=time.p(f+.5),y=aud.p(f+.5);
 ctx.save();pointer(x,609);rule(x,620,x,631,gold,2);
 rule(x,723,x,734,gold,2);pointer(x,737,-1);
 if(aud.dots){rule(y,1215,y,1310,gold,2.5);pointer(y,1206)}
 else {rule(y,1228,y,1338,gold,2.7);pointer(y,1223)}
 ctx.restore();
 return can;
}

return {prepare,frame};
}
module.exports={layout,bitmap,createCanvas};
