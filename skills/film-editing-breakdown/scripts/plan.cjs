'use strict';
const fs=require('node:fs');
const {strict:assert}=require('node:assert');
const keys={时:'单镜头时长变化',景:'景别变化',声:'声画剪辑'};
const pad=n=>String(n).padStart(2,'0');
const clean=s=>s.trim().replace(/[，。？！；：、,.?!;:…]+$/u,'');
const sequence=(a,b)=>Array.from({length:b-a+1},(_,i)=>a+i);
function groups(ids) {
  let parts=[];
  for(let i=0;i<ids.length;i++){
    let j=i;
    while(j+1<ids.length&&ids[j+1]===ids[j]+1)j++;
    parts.push(pad(ids[i])+(i===j?'':'–'+pad(ids[j])));
    i=j;
  }
  return parts.join('、');
}
function compile(data) {
  const {title,shots,frames,fps:rate,cues,audio=[]}=data;
  assert(typeof title==='string' && title.trim() && !/[\r\n]/.test(title),'需要单行标题');
  assert(typeof rate==='string'&&/^\d+\/[1-9]\d*$/.test(rate),'fps 用正有理数，如 24000/1001');
  const [num,den]=rate.split('/').map(Number),fps=num/den;
  assert(Number.isFinite(fps)&&fps>0&&Number.isSafeInteger(frames)&&frames>0,'帧率或总帧数错误');
  assert(Array.isArray(shots)&&shots.length&&Array.isArray(cues)&&Array.isArray(audio),'检查 shots / cues / audio');
  const get=n=>shots[n-1];
  const stamp=f=>{
    const t=Math.round(100*f*den/num);
    return pad(Math.floor(t/6000))+':'+pad(Math.floor(t/100)%60)+'.'+pad(t%100);
  };
  let cursor=0;
  for(const [i,s] of shots.entries()){
    assert(s.n===i+1&&s.a===cursor&&Number.isSafeInteger(s.b)&&s.b>s.a,'镜头断档、重叠或镜号有误 '+(i+1));
    assert(Number.isSafeInteger(s.pick)&&s.pick>=s.a&&s.pick<s.b,'代表帧越界 '+s.n);
    assert(typeof s.size==='string'&&s.size.trim()&&!/[\r\n]/.test(s.size),'请判定第 '+s.n+' 镜的景别');
    cursor=s.b;
  }
  assert(cursor===frames,'末镜与总帧数不符');
  const ids=new Set(),at=shots.map(()=>[]),by=(k,n)=>at[n-1].find(c=>c.k===k);
  const span=(v,tag)=>{
    assert(Array.isArray(v)&&v.length===2&&v.every(Number.isSafeInteger)&&v[0]>=1&&v[0]<=v[1]&&v[1]<=shots.length,'上屏范围错误 '+tag);
    return sequence(...v);
  };
  const table=cues.map(c=>{
    const {id,k,show}=c;
    assert(typeof id==='string'&&/^[A-Za-z0-9_-]+$/.test(id)&&!ids.has(id),'文案 ID 缺失或重复 '+id);
    ids.add(id);
    assert(Object.hasOwn(keys,k)&&typeof c.text==='string'&&clean(c.text)&&!/[|\r\n]/.test(c.text),'维度或文案错误 '+id);
    const active=span(show,id),first=show[0],last=show[1],selected=c.refs??active;
    assert(Array.isArray(selected)&&selected.every((r,i)=>Number.isSafeInteger(r)&&get(r)&&(!i||r>selected[i-1]))&&active.every(r=>selected.includes(r)),'对应镜号须递增、有效，且覆盖上屏镜头 '+id);
    const begin=get(first).a,end=get(last).b,focus=c.focus??begin;
    assert(Number.isSafeInteger(focus)&&focus>=begin&&focus<end,'阅读起点越界 '+id);
    if(c.live)assert(k==='景'&&first===last&&selected.length===1,'镜内对照只能引用当前这一镜 '+id);
    if(c.zoom)assert(k==='时'&&selected.includes(c.zoom.from)&&c.zoom.from!==selected[0]&&Number.isFinite(c.zoom.factor)&&c.zoom.factor>1,'局部放大标记有误 '+id);
    if(c.events)assert(k==='声'&&Array.isArray(c.events)&&c.events.length===selected.length&&c.events.length>1&&c.events.every((s,i)=>Number.isFinite(s)&&s*fps>=get(selected[i]).a&&s*fps<get(selected[i]).b),'每个对照镜头需对应一个落在镜内的原声时间点 '+id);
    const entry={...c,selected,first,last,focus,begin,end,ref:groups(selected),copy:clean(c.text)};
    for(const n of active){
      assert(!by(k,n),'第 '+n+' 镜同栏文案重叠 '+id);
      at[n-1].push(entry);
    }
    return entry;
  });
  const sounds=new Map();
  for(const section of audio){
    const list=span(section.show,'声音');
    assert(Array.isArray(section.lanes)&&[1,2].includes(section.lanes.length),'每段有一或两条波形');
    for(const {label,ranges} of section.lanes){
      assert(typeof label==='string'&&label.length>=1&&label.length<=3&&Array.isArray(ranges),'波形标签应为一至三个字并提供 ranges');
      for(const v of ranges)assert(Array.isArray(v)&&v.length===2&&v.every(Number.isFinite)&&v[0]>=0&&v[1]>v[0]&&v[1]<=frames/fps+1e-5,'声音时间越界 '+v);
    }
    for(const n of list){assert(!sounds.has(n),'声音分段重叠 '+n);sounds.set(n,section.lanes)}
  }
  // Resolve each instant from the still-visible cues. An expired cue cannot keep another row grey.
  const multiple=n=>at[n-1].length>1;
  const leader=(n,f)=>at[n-1].find(c=>f>=c.focus);
  const reached=new Set();
  for(const s of shots){
    const list=at[s.n-1].sort((a,b)=>b.focus-a.focus);
    if(!list.length)continue;
    assert(new Set(list.map(c=>c.focus)).size===list.length,'请错开同时出现的阅读起点，第 '+s.n+' 镜');
    for(const f of [s.a,...list.map(c=>c.focus).filter(f=>f>=s.a&&f<s.b)]){
      const current=leader(s.n,f);
      assert(current,'首句应在上屏时获得焦点，第 '+s.n+' 镜');
      reached.add(current.id);
    }
  }
  for(const c of table)assert(reached.has(c.id),'未获得阅读时间 '+c.id);
  function intensity(c,f,n){
    const winner=leader(n,f);
    if(!winner)return 0;
    const t=Math.min(1,(f-winner.focus+1)/Math.max(1,Math.round(.24*fps)));
    const prior=winner.focus>get(n).a?leader(n,winner.focus-1):null;
    if(!prior||t>=1)return Number(winner===c);
    const v=t*t*(3-2*t);
    return winner===c?v:prior===c?1-v:0;
  }
  return {title,shots,frames,rate,fps,keys,table,at,by,get,pad,stamp,intensity,multiple,leader,sounds,audioRequired:!!audio.length||table.some(c=>c.k==='声')};
}
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
function sheet(p){
  const rows=p.table.map(c=>[c.id,keys[c.k],p.stamp(c.begin)+' – '+p.stamp(c.end),groups(sequence(c.first,c.last)),c.ref,p.stamp(c.focus),c.copy]);
  return '# '+p.title+'\n\n'+p.stamp(p.frames)+'　·　'+p.shots.length+' 镜　·　'+rows.length+' 条剪辑技巧\n\n只改末列，按编号回写。片段首帧计时为零，末端时刻不计入本句。上屏镜号决定显示时间，对应镜号决定图中所见。阅读起点决定整句提亮的时刻。\n\n| 编号 | 维度 | 上屏时间 | 上屏镜号 | 对应镜号 | 阅读起点 | 上屏文案 |\n|---|---|---|---|---|---|---|\n'+rows.map(row=>'| '+row.join(' | ')+' |').join('\n')+'\n';
}
function revision(raw,md){
  const doc=structuredClone(raw);
  const parse=text=>text.split(/\r?\n/).filter(l=>l.trim().startsWith('|')).slice(2).map(l=>l.trim().split('|').slice(1,-1).map(v=>v.trim()));
  const original=new Map(parse(sheet(compile(raw))).map(r=>[r[0],r]));
  const rows=parse(md),seen=new Set();
  for(const row of rows){
    const id=row[0];
    assert(row.length===7&&original.has(id)&&!seen.has(id),'未知、重复编号或列数错误 '+id);
    assert.deepEqual(row.slice(0,6),original.get(id).slice(0,6),'前六列不一致，请检查版本或直接编辑 JSON '+id);
    const c=doc.cues.find(c=>c.id===id);
    if(clean(row[6])!==clean(c.text))c.text=clean(row[6]);
    seen.add(id);
  }
  assert.equal(seen.size,doc.cues.length,'改字表缺行');
  compile(doc);
  return doc;
}
module.exports={compile,groups,sequence,read,sheet,revision};

