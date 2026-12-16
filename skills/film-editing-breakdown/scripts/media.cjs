'use strict';
const fs=require('node:fs'), cp=require('node:child_process'), path=require('node:path');
const assert=require('node:assert/strict');
const FF=['-v','error','-nostdin','-xerror'];
function probe(file,plan){
  const j=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_streams','-of','json',file]));
  const v=j.streams.find(s=>s.codec_type==='video'),a=j.streams.find(s=>s.codec_type==='audio');
  assert(v,'未找到视频流');
  const ratio=x=>{let [n,d]=x.split('/').map(Number);return n/d};
  const fps=ratio(v.avg_frame_rate);
  assert(fps>0&&Math.abs(fps-ratio(v.r_frame_rate))<.00001,'帧率不一致，请先生成恒定帧率工作片');
  assert(Math.abs(Number(v.start_time||0))<1/fps&&(!a||Math.abs(Number(a.start_time||0))<1/fps),'请先把工作片的声画起点校准到零');
  // Test timestamps too. Equal nominal and average rates alone do not prove CFR.
  const pts=cp.execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',file],{maxBuffer:64<<20})
    .toString().trim().split(/\r?\n/).filter(Boolean).map(l=>Number(l.split(',')[0])).sort((x,y)=>x-y);
  assert(pts.length&&pts.every((t,i)=>Math.abs((t-pts[0])-i/fps)<Math.max(.0012,.025/fps)),'存在可变帧率或缺帧，请先转为 CFR 并重新标注');
  if(plan){
    assert(Math.abs(plan.fps-fps)<1e-6&&plan.frames===pts.length,'片源与方案的帧率或帧数不一致');
    if(plan.audioRequired)assert(a,'已标声音但片源无音轨');
  }
  return {fps:v.avg_frame_rate,frames:pts.length,hasAudio:!!a,audioDuration:Number(a?.duration),width:v.width,height:v.height};
}
function scale(w,h) {
  return 'scale='+w+':'+h+':force_original_aspect_ratio=decrease:force_divisible_by=2:reset_sar=1:flags=lanczos,pad='+w+':'+h+':(ow-iw)/2:(oh-ih)/2:black,setsar=1';
}
async function* raw(file,filter,format,bytes){
  const child=cp.spawn('ffmpeg',[...FF,'-i',file,'-map','0:v:0','-an','-vf',filter,'-fps_mode','passthrough','-pix_fmt',format,'-f','rawvideo','pipe:1'],{stdio:['ignore','pipe','inherit']});
  const closed=new Promise((resolve,reject)=>{child.once('close',resolve);child.once('error',reject)});
  let buf=Buffer.allocUnsafe(bytes),at=0;
  try{
    for await(const part of child.stdout){
      let offset=0;
      while(offset<part.length){
        const toCopy=Math.min(part.length-offset,bytes-at);
        part.copy(buf,at,offset,offset+toCopy);at+=toCopy;offset+=toCopy;
        if(at===bytes){yield buf;buf=Buffer.allocUnsafe(bytes);at=0}
      }
    }
    assert.equal(await closed,0,'视频解码失败'); assert(!at,'残帧');
  }finally{if(child.exitCode===null)child.kill()}
}
async function scan(file,factor=1){
  const info=probe(file);
  assert(Number.isFinite(factor)&&factor>0,'灵敏度倍率须大于 0');
  const diffs=[0],scores=[0],pixels=72*36;
  let prev,hist;
  for await(const frame of raw(file,'scale=72:36:flags=area','rgb24',pixels*3)){
    const h=new Int32Array(4096);let sum=0;
    for(let i=0;i<frame.length;i+=3){
      h[((frame[i]>>4)<<8)|((frame[i+1]>>4)<<4)|(frame[i+2]>>4)]++;
      if(prev)sum+=Math.abs(frame[i]-prev[i])+Math.abs(frame[i+1]-prev[i+1])+Math.abs(frame[i+2]-prev[i+2]);
    }
    if(prev){
      let dh=0;for(let j=0;j<h.length;j++)dh+=Math.abs(h[j]-hist[j]);
      const d=sum/frame.length;diffs.push(d);scores.push(d+48*dh/(2*pixels));
    }
    prev=frame;hist=h;
  }
  assert(scores.length===info.frames,'解码帧数与数据包数不同，请先规范化片源');
  const cuts=[0];
  for(let i=1;i<scores.length;i++){
    const near=[];
    for(let j=Math.max(1,i-5);j<=Math.min(i+5,scores.length-1);j++)if(j!==i)near.push(scores[j]);
    near.sort((x,y)=>x-y);
    const med=near[Math.floor(near.length/2)]||0;
    const peak=scores[i]>=Math.max(...scores.slice(Math.max(1,i-2),i+3));
    const threshold=factor*Math.min(8+2.35*med,21+1.35*med,56+.45*med);
    if(peak&&scores[i]>threshold&&diffs[i]>factor*3.2)cuts.push(i);
  }
  cuts.push(scores.length);
  const shots=cuts.slice(0,-1).map((a,i)=>({n:i+1,a,b:cuts[i+1],pick:Math.floor((a+cuts[i+1]-1)/2),size:''}));
  return {title:path.parse(file).name,fps:info.fps,frames:info.frames,shots,cues:[],audio:[]};
}
module.exports={FF,raw,scale,probe,scan};

