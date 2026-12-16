#!/usr/bin/env node
'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path');
const assert=require('node:assert/strict');
const {compile,read,sheet,revision}=require('./plan.cjs');
const {FF,probe,raw,scale,scan}=require('./media.cjs');
const usage='node cuts.cjs  scan 片段.mp4 候选.json [阈值倍率]\n'+
 '  board 方案.json 片段.mp4 对照.png [首镜号] [末镜号]\n'+
 '  check 方案.json [片段帧号 ...]\n'+
 '  sheet 方案.json 改字表.md\n'+
 '  revise 方案.json 改字表.md 新方案.json\n'+
 '  still 方案.json 片段.mp4 样张.png 帧号\n'+
 '  proof 方案.json 片段.mp4 核对.png 帧号 帧号 ...\n'+
 '  render 方案.json 片段.mp4 成片.mp4 [首帧 右开末帧]';
function fresh(file,suffix){
 assert(file&&path.extname(file).toLowerCase()===suffix,'请指定 '+suffix+' 输出路径');
 assert(!fs.existsSync(file),'文件已存在，请另起版本 '+file);
 fs.mkdirSync(path.dirname(file),{recursive:true});
}
function save(file,suffix,content){
 fresh(file,suffix);fs.writeFileSync(file,content,{flag:'wx'});console.log(file);
}
const json=(file,d)=>save(file,'.json',JSON.stringify(d,null,2)+'\n');
const shotAt=(p,f)=>p.shots.find(s=>f>=s.a&&f<s.b)?.n;
function frameArgs(p,args,max=16){
 const ns=args.map(Number);
 assert(ns.length&&ns.length<=max&&ns.every(f=>Number.isSafeInteger(f)&&shotAt(p,f)),'请指定 1 至 '+max+' 个有效帧号');
 return ns;
}
async function picks(file,list,w,h,apply){
 const indexes=Array.from(new Set(list)).sort((a,b)=>a-b);
 const expr='trim=end_frame='+(indexes.at(-1)+1)+',select='+indexes.map(f=>'eq(n\\,'+f+')').join('+')+','+scale(w,h);
 let i=0;
 for await(const frame of raw(file,expr,'rgba',w*h*4))apply(frame,indexes[i++]);
 assert.equal(i,indexes.length,'未读到所选帧');
}
async function board(d,file,out,a=1,b=Math.min(d.shots.length,Number(a)+7)){
 fresh(out,'.png');
 const {createCanvas,bitmap}=require('./layout.cjs');
 const info=probe(file);assert(info.frames===d.frames&&info.fps===d.fps,'请核对片段和候选表');
 a=Number(a);b=Number(b);
 assert(Number.isInteger(a)&&Number.isInteger(b)&&a>=1&&b>=a&&b<=d.shots.length&&b-a<12,'一页取连续 1–12 镜');
 const rows=d.shots.slice(a-1,b),list=rows.map(s=>[s.a,s.pick,s.b-1]);
 const screen=createCanvas(1080,rows.length*189),ctx=screen.getContext('2d');
 ctx.fillStyle='#12161a';ctx.fillRect(0,0,1080,screen.height);
 ctx.font='22px SHNormal';ctx.fillStyle='#c4cedb';
 await picks(file,list.flat(),360,150,(buf,f)=>{
   const pic=bitmap(360,150,buf);
   list.forEach((row,i)=>row.forEach((x,j)=>{
     if(f!==x)return;
     ctx.drawImage(pic,j*360,i*189);
     ctx.fillText('第 '+rows[i].n+' 镜    '+['首','选','末'][j]+'    f '+f,j*360+21,i*189+177);
   }));
 });
 save(out,'.png',screen.toBuffer('image/png'));
}
function soundtrack(p,file,info){
 const rate=16000,bin=80;
 if(!info.hasAudio)return {lanes:()=>[['无声',[]]],peak:()=>0};
 const wav=cp.execFileSync('ffmpeg',[...FF,'-i',file,'-map','0:a:0','-vn','-ac','1','-ar',String(rate),'-f','f32le','pipe:1'],{maxBuffer:Math.ceil((p.frames/p.fps+10)*rate*4)});
 const samples=new Float32Array(wav.buffer,wav.byteOffset,wav.length/4);
 const peaks=new Float32Array(Math.ceil(samples.length/bin));
 for(let i=0;i<samples.length;i++){
   const j=Math.floor(i/bin);peaks[j]=Math.max(peaks[j],Math.abs(samples[i]));
 }
 const lanes=n=>p.sounds.has(n)?p.sounds.get(n).map(l=>[l.label,l.ranges]):[['原声',[[0,p.frames/p.fps]]]];
 // Lanes are listening annotations over the same mix. Do not synthesize stems or amplitude.
 const peak=(ranges,a,b)=>{
   let v=0;
   for(const [u,w] of ranges){
     const lo=Math.max(u,a),hi=Math.min(w,b);
     if(hi<=lo)continue;
     const end=Math.min(peaks.length,Math.ceil(hi*rate/bin));
     for(let i=Math.max(0,Math.floor(lo*rate/bin));i<end;i++)v=Math.max(v,peaks[i]);
   }
   return Math.sqrt(v);
 };
 return {lanes,peak};
}
async function setup(p,file){
 const info=probe(file,p);
 const {layout,bitmap}=require('./layout.cjs');
 const first=p.table.filter(c=>c.live).map(c=>p.get(c.first).a);
 const library=new Map(),imgs={},start={};
 await picks(file,[...p.shots.map(s=>s.pick),...first],480,200,(buf,f)=>library.set(f,bitmap(480,200,buf)));
 for(const s of p.shots){imgs[s.n]=library.get(s.pick);start[s.n]=library.get(s.a)}
 const ui=layout(p,imgs,start,soundtrack(p,file,info));
 for(const s of p.shots)ui.prepare(s.n);
 return {ui,info};
}
async function still(p,file,out,args,proof){
 const frames=frameArgs(p,args,proof?12:1);
 fresh(out,'.png');
 const {ui}=await setup(p,file);
 const {createCanvas}=require('./layout.cjs');
 const cols=frames.length>1?2:1,w=proof?540:1080,h=proof?720:1440;
 const screen=createCanvas(w*cols,h*Math.ceil(frames.length/cols)),ctx=screen.getContext('2d');
 ctx.fillStyle='#0e1115';ctx.fillRect(0,0,screen.width,screen.height);
 await picks(file,frames,1080,450,(buf,f)=>{
   const cv=ui.frame(f,shotAt(p,f),buf);
   frames.forEach((x,i)=>{if(x===f)ctx.drawImage(cv,w*(i%cols),h*Math.floor(i/cols),w,h)});
 });
 save(out,'.png',screen.toBuffer('image/png'));
}
async function render(p,file,out,args){
 fresh(out,'.mp4');
 const [a=0,b=p.frames]=args.map(Number);
 assert((args.length===0||args.length===2)&&[a,b].every(Number.isSafeInteger)&&a>=0&&a<b&&b<=p.frames,'请检查渲染区间 [a,b)');
 const {ui,info}=await setup(p,file),seconds=(b-a)/p.fps;
 const sound=info.hasAudio?['-ss',String(a/p.fps),'-i',file,'-map','1:a:0','-c:a','aac','-b:a','256k','-ac','2','-af','apad']:[];
 const tmp=path.join(path.dirname(out),'.'+path.basename(out)+'.'+process.pid+'.part.mp4');
 const options=[...FF,'-n','-f','rawvideo','-pix_fmt','rgba','-video_size','1080x1440','-framerate',p.rate,'-i','pipe:0','-map','0:v:0'];
 const enc=cp.spawn('ffmpeg',[...options.slice(0,-2),...sound,...options.slice(-2),'-t',String(seconds),'-c:v','libx264','-preset','fast','-crf','17','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',tmp],{stdio:['pipe','ignore','inherit']});
 const exited=new Promise(resolve=>{enc.on('error',()=>resolve(-1));enc.on('close',resolve)});
 let f=a,n=shotAt(p,a),err;
 enc.stdin.on('error',e=>{err=e});
 try{
   const filter='trim=start_frame='+a+':end_frame='+b+','+scale(1080,450);
   for await(const buf of raw(file,filter,'rgba',1080*450*4)){
     if(f>=p.get(n).b)n++;
     const cv=ui.frame(f,n,buf);
     if(err)throw err;
     await new Promise((ok,fail)=>enc.stdin.write(cv.data(),e=>e?fail(e):ok()));
     if((++f-a)%480===0)console.log(f-a,'/',b-a);
   }
   enc.stdin.end();
   assert.equal(await exited,0,'编码失败');assert.equal(f,b,'输出帧数不足');
   const dst=probe(tmp,{frames:b-a,fps:p.fps,audioRequired:info.hasAudio});
   assert(dst.width===1080&&dst.height===1440,'分辨率异常');
   if(info.hasAudio)assert(Math.abs(dst.audioDuration-seconds)<Math.max(.05,1/p.fps),'音视频终点偏差过大');
   fs.linkSync(tmp,out);fs.unlinkSync(tmp);
   console.log(out,dst);
 }catch(e){enc.kill();throw e}
}
async function main([cmd,file,arg2,arg3,...rest]){
 if(!cmd||['help','--help','-h'].includes(cmd)){console.log(usage);return}
 if(cmd==='scan'){
   fresh(arg2,'.json');
   const d=await scan(file,arg3===undefined?1:Number(arg3));
   console.log('候选镜头数',d.shots.length,'请复核边界、选帧、填写景别和文案');
   return json(arg2,d);
 }
 const data=read(file);
 if(cmd==='board')return board(data,arg2,arg3,...rest);
 const p=compile(data);
 if(cmd==='check'){
   console.log(p.title,p.rate,p.frames,p.stamp(p.frames),p.shots.length+' 镜',p.table.length+' 句');
   for(const f of [arg2,arg3,...rest].filter(x=>x!==undefined).map(Number)){
     assert(Number.isSafeInteger(f)&&shotAt(p,f),'帧号越界');
     const n=shotAt(p,f);
     console.log('f',f,p.stamp(f),'第 '+n+' 镜',p.at[n-1].map(c=>(p.leader(n,f)===c?'*':'')+c.k+c.id+'['+c.ref+']').join(' '));
   }
   return;
 }
 if(cmd==='sheet')return save(arg2,'.md',sheet(p));
 if(cmd==='revise'){
   const next=revision(data,fs.readFileSync(arg2,'utf8'));
   console.log('改动编号',next.cues.filter((c,i)=>c.text!==data.cues[i].text).map(c=>c.id));
   return json(arg3,next);
 }
 if(cmd==='still'||cmd==='proof')return still(p,arg2,arg3,rest,cmd==='proof');
 if(cmd==='render')return render(p,arg2,arg3,rest);
 throw Error(usage);
}
main(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1});

