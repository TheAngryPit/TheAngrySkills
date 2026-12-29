import {drawQuads2d} from './render.js'
import {STRIDE} from './abi.js'
const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
const d=JSON.parse(new TextDecoder().decode(bytes('DATA64')))
const el=id=>document.getElementById(id),root=document.documentElement
const word=(name,text,cls='')=>{const e=document.createElement(name);e.className=cls;e.textContent=text;return e}
const put=(id,text)=>el(id).textContent=text
const plain=URL.createObjectURL(new Blob([bytes('PLAIN64')],{type:'text/html;charset=utf-8'}))
const download=word('a','Guardar cópia HTML')
download.href=plain;download.download='ledger.html'
el('fallback').append(' · ',download)
const tokens={open:1,partial:2,done:3,dropped:4,deferred:5}
const labels={done:'Concluído',partial:'Parcial',open:'Em aberto',deferred:'Adiado',dropped:'Retirado'}
const filters={all:['Todos',0],open:['Pendentes',1],partial:['Parciais',4],done:['Concluídos',2],dropped:['Retirados',3]}
const tasks=d.criteria,states=tasks.map(c=>tokens[c.state])
const pages={criteria:['Critérios',tasks],decisions:['Decisões',d.decisions],plan:['Plano',[]]}
let mode='all',page='criteria',selected=-1,q='',engine,hit=[]
const matches=i=>!!engine.aegis_matches(states[i],filters[mode][1])
const normalize=s=>s.toLocaleLowerCase('pt').normalize('NFD').replace(/\p{M}/gu,'')
const count=k=>tasks.filter(t=>t.state===k).length
function draw(){
 const canvas=el('chart'),width=canvas.clientWidth
 if(!tasks.length){canvas.hidden=true;put('tip','Sem critérios registados.');return}
 if(!width)return
 const per=Math.min(64,Math.max(1,Math.floor(width/9))),rows=Math.ceil(tasks.length/per)
 const cols=Math.ceil(tasks.length/rows),ratio=Math.min(3,devicePixelRatio||1)
 canvas.width=Math.round(width*ratio);canvas.height=Math.round(48*rows*ratio);canvas.style.height=48*rows+'px'
 const ctx=canvas.getContext('2d');hit=[]
 const ptr=engine.blood_alloc(cols,16),out=engine.blood_alloc(cols*STRIDE.quad,16)
 if(!ptr||!out)throw Error('memory')
 try{
  for(let start=0;start<states.length;start+=cols){
   const part=states.slice(start,start+cols),n=part.length
   new Uint8Array(engine.memory.buffer,ptr,n).set(part)
   const num=engine.aegis_frame(ptr,n,filters[mode][1],selected>=start?selected-start+1:0,width*n/cols,out,cols)
   if(num!==n)throw Error('frame')
   const quads=new Uint8Array(engine.memory.buffer,out,num*STRIDE.quad)
   const strip=document.createElement('canvas');strip.width=canvas.width;strip.height=Math.round(48*ratio)
   drawQuads2d(strip.getContext('2d'),{quads,count:num},width,48,ratio)
   ctx.drawImage(strip,0,Math.round(start/cols*48*ratio))
   for(let i=0;i<n;i++){const [x,,w]=new Float32Array(engine.memory.buffer,out+i*STRIDE.quad,4);hit.push([x,x+w,start/cols])}
  }
 }finally{engine.blood_free(out,cols*STRIDE.quad);engine.blood_free(ptr,cols)}
 const item=tasks[selected]
 put('tip',item?item.id+' · '+labels[item.state]:tasks.length?'Seleciona um segmento para consultar a prova.':'Sem critérios registados.')
}
function fields(node,pairs){
 for(const [k,v] of pairs)if(v)node.append(word('h3',k,'kicker'),word('p',v))
}
const info=[['Etapa',d.step],['Responsável',d.owner],['Última prova',d.last_proof]]
const link=c=>'#'+d.sha256+'/'+encodeURIComponent(c.id)
function follow(){
 el('stale')?.remove()
 if(!location.hash)return
 const i=tasks.findIndex(c=>link(c)===location.hash)
 if(i>=0){select(i,true);return}
 const warning=word('div','Esta ligação não corresponde a um critério desta revisão.','notice')
 warning.id='stale';el('warnings').append(warning)
}
function render(){
 const list=el('list');list.replaceChildren()
 let n=0
 const found=s=>normalize(s).includes(normalize(q.trim()))
 if(page==='criteria'){
  tasks.forEach((c,i)=>{
   if(!matches(i)||!found([c.id,c.text,c.owner,c.proof,labels[c.state]].join(' ')))return
   n++
   const detail=word('details',''),summary=word('summary',''),name=word('span',c.id,'num')
   name.prepend(word('i','','dot '+c.state))
   summary.append(name,word('span',c.text,'desc'))
   const proof=word('div','','evidence')
   fields(proof,[[labels[c.state]+(c.anti?' · Exclusão':'')+(c.owner?' · '+c.owner:''),c.proof||'Sem prova registada.']])
   const anchor=word('a','Ligação a '+c.id+' nesta revisão')
   anchor.href=link(c);anchor.style.color='inherit';proof.append(anchor)
   detail.append(summary,proof);detail.id='row'+i;detail.open=selected===i
   summary.onclick=e=>{e.preventDefault();select(i,false)}
   list.append(detail)
  })
 }else{
  const notes=page==='decisions'?d.decisions.map((s,i)=>['Decisão '+(i+1),s]):[['Objetivo',d.goal],...info,...d.remaining.map(s=>['Por fazer',s]),...d.proposals.map(s=>['Proposta',s])]
  for(const [label,text] of notes)if(text&&found(text)){const a=word('article','','note');fields(a,[[label,text]]);list.append(a);n++}
 }
 put('results',n===0?'Sem resultados.':page==='criteria'?n+' de '+tasks.length+' critérios':n+' registos')
}
function select(i,viaChart){
 if(viaChart){page='criteria';q='';if(!matches(i))mode='all'}
 selected=selected===i&&!viaChart?-1:i
 if(viaChart)refresh()
 else{for(const row of el('list').children)row.open=row.id==='row'+selected;draw()}
 if(viaChart)el('row'+i)?.scrollIntoView({block:'nearest'})
}
function refresh(){
 const tools=el('tools');tools.replaceChildren()
 for(const b of el('tabs').children)b.setAttribute('aria-pressed',b.id===page)
 if(page==='criteria')for(const [id,[label]] of Object.entries(filters)){
  if(id==='dropped'&&!count('dropped'))continue
  const btn=word('button',label);btn.id=id;btn.setAttribute('aria-pressed',id===mode)
  btn.onclick=()=>{const k=document.activeElement===btn;mode=id;selected=-1;refresh();if(k)el(id).focus({preventScroll:true})}
  tools.append(btn)
 }
 const search=word('input','');search.type='search';search.placeholder='Pesquisar';search.setAttribute('aria-label','Pesquisar na secção');search.value=q
 search.oninput=()=>{q=search.value;selected=-1;render();draw()}
 tools.append(search);root.dataset.mode=mode;render();draw()
}
async function start(){
 if(typeof WebAssembly==='undefined'){el('fallback').firstChild.textContent='WebAssembly indisponível. ';return}
 if(states.some(s=>!s))throw Error('state')
 const {instance,module}=await WebAssembly.instantiate(bytes('WASM64'),{})
 if(WebAssembly.Module.imports(module).length)throw Error('imports')
 engine=instance.exports;engine.__wasm_call_ctors?.()
 const [title,...sub]=(d.title==='Unknown'?'Aegis Ledger':d.title).split(' · ')
 document.title=title+' · Aegis';put('title',title);put('subtitle',sub.join(' · '));put('rev',d.revision)
 put('hash',d.sha256.slice(0,10));put('fingerprint',d.sha256);put('progress',d.progress||'—');put('next',d.next_action)
 put('blocker',d.blocker);el('hold').hidden=!d.blocker
 fields(el('facts'),info)
 for(const s of [d.operation&&['Confirmar antes de repetir',d.operation,d.operation_state,d.inspect].join(' · '),...d.warnings])if(s)el('warnings').append(word('div',s,'notice'))
 for(const [k,name] of Object.entries(labels)){
  const size=count(k);if(!size)continue
  const item=word('span',' '+(size>1?({done:'concluídos',partial:'parciais',open:'em aberto',deferred:'adiados',dropped:'retirados'})[k]:name.toLowerCase()));item.prepend(word('i','','dot '+k),word('b',size));el('key').append(item)
 }
 for(const [key,[label,data]] of Object.entries(pages)){
  const btn=word('button',label);if(data.length)btn.append(word('small',data.length))
  btn.id=key;btn.onclick=()=>{page=key;mode='all';selected=-1;q='';refresh()};el('tabs').append(btn)
 }
 el('chart').onclick=e=>{const i=hit.findIndex(([l,r,y])=>e.offsetX>=l-1.5&&e.offsetX<r+1.5&&Math.floor(e.offsetY/48)===y);if(i!==-1)select(i,true)}
 el('app').hidden=false;refresh();el('fallback').hidden=true
 new ResizeObserver(draw).observe(el('chart').parentElement)
 window.addEventListener('hashchange',follow);follow()
 root.dataset.revision=d.sha256;root.dataset.ready='blood'

}
start().catch(e=>{el('app').hidden=true;el('fallback').hidden=false;el('fallback').firstChild.textContent='Vista interativa indisponível. ';console.error(e)})
