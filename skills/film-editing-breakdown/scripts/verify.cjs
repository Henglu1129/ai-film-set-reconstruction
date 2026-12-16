#!/usr/bin/env node
'use strict';
const {execFileSync}=require('node:child_process');
const assert=require('node:assert/strict');
const {compile,read}=require('./plan.cjs');
const {FF,probe,raw,scale}=require('./media.cjs');
const round=v=>Math.round(v*1000)/1000;
function decode(file){
  const data=execFileSync('ffmpeg',[...FF,'-i',file,'-map','0:a:0','-vn','-ac','1','-ar','8000','-f','f32le','pipe:1'],{maxBuffer:512*1024*1024});
  return new Float32Array(data.buffer,data.byteOffset,data.length/4);
}
function audioComparison(src,dst,start,fps){
  const a=decode(src),b=decode(dst),offset=Math.round(start/fps*8000);
  const len=Math.min(a.length-offset,b.length),radius=Math.round(8000/Math.min(fps,50)*2);
  const w=Math.min(4000,Math.floor(len/10));
  const result=[];
  if(w<128)return result;
  for(const fraction of [.05,.24,.5,.76,.95]){
    const i=Math.round((len-w)*fraction);
    let energy=0;
    for(let x=0;x<w;x++)energy+=a[offset+i+x]**2;
    if(energy/w<1e-9)continue;
    let score=-1,shift=0,aligned=0;
    for(let dt=-radius;dt<=radius;dt++){
      if(i+dt<0||i+dt+w>b.length)continue;
      let power=0,prod=0;
      for(let x=0;x<w;x++){
        const y=b[i+dt+x];power+=y*y;prod+=a[offset+i+x]*y;
      }
      const r=power>0?prod/Math.sqrt(energy*power):0;
      if(!dt)aligned=r;
      if(r>score){score=r;shift=dt}
    }
    result.push({time:round(i/8000),r0:round(aligned),bestR:round(score),lagMs:round(shift/8)});
  }
  return result;
}
async function verify([plan,file,out,first,last]){
  if(!out)throw Error('node verify.cjs 方案.json 片段.mp4 成片.mp4 [首帧 右开末帧]');
  const p=compile(read(plan)),source=probe(file,p);
  const a=Number(first??0),b=Number(last??p.frames);
  assert([a,b].every(Number.isSafeInteger)&&a>=0&&b<=p.frames&&a<b,'核对区间错误');
  const dst=probe(out,{audioRequired:source.hasAudio,frames:b-a,fps:p.fps});
  assert(dst.width===1080&&dst.height===1440&&dst.hasAudio===source.hasAudio,'声轨或画幅异常');
  const tail=dst.hasAudio?round(1000*(dst.audioDuration-(b-a)/p.fps)):null;
  // Measure a small luminance grid for every frame. Report outliers for inspection.
  const filter=',scale=96:40:flags=area,format=gray',n=96*40;
  const top=raw(out,'crop=1080:450:0:80'+filter,'gray',n);
  let count=0,worst=-1,at=-1,sum=0,high=[];
  try{
    for await(const ref of raw(file,'trim=start_frame='+a+':end_frame='+b+','+scale(1080,450)+filter,'gray',n)){
      const {value:frame,done}=await top.next();
      assert(!done,'成片提前结束');
      let d=0;
      for(let j=0;j<n;j++)d+=Math.abs(ref[j]-frame[j]);
      d/=n;
      if(d>worst){worst=d;at=a+count}
      if(d>8)high.push(a+count);
      count++;sum+=d;
    }
    assert(count===b-a&&(await top.next()).done,'解码帧数异常');
  }finally{await top.return()}
  const audio=dst.hasAudio?audioComparison(file,out,a,p.fps):[];
  const flags=[];
  if(high.length)flags.push('请复查上方画面误差较高的帧，注意色彩转换和错位');
  if(dst.hasAudio&&(!Number.isFinite(tail)||Math.abs(tail)>Math.max(50,1000/p.fps)))flags.push('复查声画尾差');
  if(dst.hasAudio&&!audio.length)flags.push('未取得有效音频采样点，请听检');
  if(audio.some(x=>x.r0<.85||Math.abs(x.lagMs)>1000/p.fps&&x.bestR>x.r0+.01))flags.push('请复查声音对齐、混音差异或静音');
  console.log(JSON.stringify({count,first:a,endExclusive:b,meanLumaError:round(sum/count),maxLumaError:round(worst),maxAt:at,numberAbove8:high.length,inspectFrames:high.slice(0,15),tailMs:tail,audio,flags},null,2));
  if(flags.length)process.exitCode=2;
}
verify(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1});
