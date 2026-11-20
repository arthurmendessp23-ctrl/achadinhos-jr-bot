import {useEffect,useRef,useState} from 'react'
import {api,errorMessage,money,type Offer,type Workspace} from './api'
import {draftPayload} from './operational'
import {Icon,ProductPhoto} from './ui'
import {ScoutFilters,type ScoutCriteria,emptyScoutCriteria,scoutPayload} from './scout_filters'

type Row={origin?:string;niche?:string;id:string;url:string;state:string;fence:string;error?:string;product:Offer|null}
type Mode='manual'|'queue'|'scout'|'separate'
type GroupConfig={offer_mode?:Mode|null; enabled?:boolean; prepared?:boolean; collect?:boolean; consent?:boolean; local_sending?:boolean; approval?:boolean; niche:string; interval_minutes:number; manual_interval_minutes?:number|null; daily_limit?:number; image?:boolean; message_template?:string; start:string; end:string; minimum_cents:number; maximum_cents:number; minimum_rate_percent?:number; minimum_discount_percent?:number; order?:string}
type Group={id:string;name:string;channel:string;revision:string;manualPaused?:boolean;groupConfig?:GroupConfig}
const waiting=(job:Job)=>['pending','review','running'].includes(job.state)
type Job={origin?:string;id:string;state:string;destinationId:string;fence:string;message:string;priority:number;blocked?:string;error?:string;automationId?:string|null;snapshot:Offer}
const labels:Record<string,string>={pending:'Aguardando',running:'Identificando produto',missing_offer:'Oferta removida',needs_input:'Precisa de dados',sent:'Enviada pelo aparelho · recebimento não confirmado',ready:'Pronta',review:'Aguardando aprovação',simulated:'Publicação simulada',unknown:'Resultado incerto',failed:'Falhou',cancelled:'Cancelada',expired:'Expirada'}

function ProductRow({row,workspace,reload}:{row:Row;workspace:Workspace;reload:()=>Promise<unknown>}){
 const root='/workspaces/'+workspace.tenant_id,[editing,setEditing]=useState(false),[busy,setBusy]=useState(false),[notice,setNotice]=useState('')
 const [data,setData]=useState<Offer>(row.product||{id:'',url:row.url,name:'',price_cents:0,message:'',photo_asset:null,source:'manual',niche:row.niche||'',brand:workspace.display_name,color:'#7c3aed'})
 useEffect(()=>{if(!editing&&row.product)setData(row.product)},[row.product?.updatedAt,row.product?.id,row.product?.photo_asset,editing])
 const run=async(fn:()=>Promise<unknown>)=>{setBusy(true);setNotice('');try{await fn()}catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}}
 return <article className="operating-product"><ProductPhoto src={data.photo_asset?'/api/v1'+root+'/media/'+data.photo_asset:null} name={data.name||'Produto pendente'}/><div className="operating-product-body"><div className="section-heading"><strong>{row.product?.name||(row.state==='pending'||row.state==='running'?'Buscando produto':'Produto pendente')}</strong><span className={row.state==='ready'?'tag offers-ready':'tag'}>{labels[row.state]||row.state}</span></div>{row.product&&<><strong className="scout-price">{money(row.product.price_cents)}</strong>{row.product.conditions?.confirmed&&row.product.conditions.previous_price_cents&&<del>{money(row.product.conditions.previous_price_cents)}</del>}{row.product.discount_percent!=null&&row.product.discount_percent>0&&<small> {row.product.discount_percent}% informado pela fonte</small>}</>}
 <a href={row.url} target="_blank" rel="noreferrer" className="operating-original">{row.url}</a>{row.error&&<p role="status">{row.error}</p>}
 {workspace.role!=='reader'&&<div className="row-actions">{row.state==='needs_input'&&<button className="secondary" disabled={busy} onClick={()=>run(async()=>{await api(root+'/links/'+row.id+'/retry','POST',{});await reload()})}>Tentar novamente</button>}<button className="secondary" disabled={busy} onClick={()=>run(async()=>{await api(root+'/links/'+row.id,'DELETE');await reload()})}>Excluir da leitura</button>{['ready','needs_input'].includes(row.state)&&<button className="secondary" onClick={()=>setEditing(!editing)}>{editing?'Fechar':row.product?'Editar oferta':'Informar dados'}</button>}{row.product&&<><button className="secondary" onClick={()=>run(async()=>{await navigator.clipboard.writeText(row.product!.message);setNotice('Mensagem copiada.')})}>Copiar mensagem</button></>}</div>}
 {editing&&<form onSubmit={e=>{e.preventDefault();run(async()=>{await api(root+'/links/'+row.id,'PUT',{expected_fence:row.fence,expected_revision:row.product?.updatedAt||null,product:draftPayload({...data,url:row.url,manual_reviewed:!row.product||['name','price_cents','photo_asset'].some(k=>data[k as keyof Offer]!==row.product![k as keyof Offer])})});setEditing(false);await reload();setNotice('Oferta salva.')})}}><label>Nome<input required minLength={2} maxLength={180} value={data.name} onChange={e=>setData({...data,name:e.target.value})}/></label><label>Preço (R$)<input type="number" required min=".01" step=".01" value={data.price_cents?data.price_cents/100:''} onChange={e=>setData({...data,price_cents:Math.round(Number(e.target.value)*100)})}/></label><label>Fotografia<input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>{const file=e.target.files?.[0];if(file)run(async()=>{const res=await fetch('/api/v1'+root+'/media',{method:'POST',body:file});const result=await res.json();if(!res.ok)throw new Error('Não foi possível carregar a foto.');setData(p=>({...p,photo_asset:result.id,source:'manual',verification_id:undefined}))})}}/></label><label>Nicho<input maxLength={60} value={data.niche||''} onChange={e=>setData({...data,niche:e.target.value})}/></label><label>Descrição disponível<textarea rows={3} maxLength={2000} value={data.description||''} onChange={e=>setData({...data,description:e.target.value})}/></label><label>Mensagem<textarea rows={6} maxLength={3000} value={data.message} onChange={e=>setData({...data,message:e.target.value})}/></label><button type="button" className="secondary" disabled={busy||!data.name||!data.price_cents} onClick={()=>run(async()=>{const result=await api<{message:string;headline:string}>(root+'/ai/generate','POST',{product:draftPayload(data),tone:'direto'});setData(current=>({...current,message:result.message,headline:result.headline?.slice(0,90)||current.headline}));setNotice('Sugestão preparada. Revise antes de salvar.');})}>Melhorar chamada com IA opcional</button><small>Deixe a mensagem vazia para gerar o texto automaticamente com os dados informados.</small><button className="primary" disabled={busy}>Salvar oferta</button></form>}
 {row.origin==='manual_scout'&&<small className="offers-mode-status">Garimpo manual</small>}{row.product?.description&&<p>{row.product.description}</p>}{row.product&&!editing&&<details><summary>Ver mensagem</summary><p className="preserve">{row.product.message}</p></details>}{notice&&<p role="status">{notice}</p>}</div></article>
}

export function OffersOperating({workspace,initialLink='',initialTab='products',automation=false}:{workspace:Workspace;initialLink?:string;initialTab?:string;automation?:boolean}){
 const root='/workspaces/'+workspace.tenant_id,[links,setLinks]=useState(initialLink),[rows,setRows]=useState<Row[]>([]),[cursor,setCursor]=useState<string|null>(null),[groups,setGroups]=useState<Group[]>([]),[group,setGroup]=useState(new URLSearchParams(location.search).get('group')||sessionStorage.getItem('filiauto-group-'+workspace.tenant_id)||''),[notice,setNotice]=useState(''),[busy,setBusy]=useState(false),[jobs,setJobs]=useState<Job[]>([]),[jobCursor,setJobCursor]=useState<string|null>(null),[count,setCount]=useState(1),[tab,setTab]=useState(initialTab),[editing,setEditing]=useState<Job|null>(null)
 const [approval,setApproval]=useState(false),[photo,setPhoto]=useState(false),[daily,setDaily]=useState(10),[template,setTemplate]=useState(''),[criteria,setCriteria]=useState<ScoutCriteria>(emptyScoutCriteria),[interval,setIntervalMinutes]=useState(30),[start,setStart]=useState('08:00'),[end,setEnd]=useState('22:00')
 const [legacy,setLegacy]=useState<Job[]>([])
 const [legacyCursor,setLegacyCursor]=useState<string|null>(null)
 const [activity,setActivity]=useState<{found:number;queued:number;sent:number;simulated:number}|null>(null)
 const [policy,setPolicy]=useState<Record<string,boolean>>({}),[history,setHistory]=useState(false),[handoff,setHandoff]=useState(false)
 const selected=groups.find(g=>g.id===group),config=selected?.groupConfig
 const active=automation?!!config?.enabled:!!config?.prepared
 const workflow=automation?'automated':'manual'
 const pending=jobs.filter(waiting).sort((a,b)=>b.priority-a.priority)
 const prepared=rows.filter(row=>row.state==='ready'&&row.product&&row.origin!=='auto_scout')
 const [rejections,setRejections]=useState<{index:number;url:string;reason:string}[]>([])
 const batchKey=useRef(crypto.randomUUID().replaceAll('-','')),releaseKey=useRef(crypto.randomUUID().replaceAll('-',''))
 const latest=useRef(0),currentGroup=useRef(group),queueGeneration=useRef(0);currentGroup.current=group
 const run=async(fn:()=>Promise<unknown>)=>{setBusy(true);setNotice('');try{await fn()}catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}}
 async function load(before=''){const generation=++latest.current;let next=before;let collected:Row[]=[];const pages=before?1:Math.max(1,Math.ceil(rows.length/30));for(let pageIndex=0;pageIndex<pages;pageIndex++){const page=await api<{items:Row[];next_cursor:string|null}>(root+'/links?before='+next);collected=[...collected,...page.items];next=page.next_cursor||'';if(!next)break}if(generation!==latest.current)return;setRows(p=>before?[...p,...collected]:collected);setCursor(next||null)}
 async function queue(before=''){if(!group){setJobs([]);return}const selectedGroup=group,generation=++queueGeneration.current;let next=before;let collected:Job[]=[];const pages=before?1:Math.max(1,Math.ceil(jobs.length/20));for(let index=0;index<pages;index++){const page=await api<{items:Job[];next_cursor:string|null}>(root+'/distribution?'+new URLSearchParams({destination_id:selectedGroup,before:next,workflow}));collected=[...collected,...page.items];next=page.next_cursor||'';if(!next)break}if(generation!==queueGeneration.current||selectedGroup!==currentGroup.current)return;setJobs(p=>before?[...p,...collected]:collected);setJobCursor(next||null)}
 useEffect(()=>{let active=true;(async()=>{let before='';const all:Group[]=[];do{const p=await api<{items:Group[];next_cursor:string|null}>(root+'/destinations?status=active&before='+before);all.push(...p.items);before=p.next_cursor||''}while(before);if(active){setGroups(all);setGroup(g=>all.some(x=>x.id===g)?g:'')}})().catch(e=>setNotice(errorMessage(e)));return()=>{active=false;latest.current++}},[root])
 useEffect(()=>{load().catch(e=>setNotice(errorMessage(e)));const timer=setInterval(()=>{if(!busy)load().catch(()=>{})},3000);return()=>clearInterval(timer)},[root,busy,cursor,rows.length])
 useEffect(()=>{api<{features:Record<string,boolean>}>(root+'/policy').then(r=>setPolicy(r.features)).catch(()=>{})},[root])
 useEffect(()=>{
  setIntervalMinutes((automation?config?.interval_minutes:config?.manual_interval_minutes||config?.interval_minutes)||30)
  setApproval(!!config?.approval);setPhoto(!!config?.image)
  setDaily(config?.daily_limit||10);setTemplate(config?.message_template||'')
  setStart(config?.start||'08:00');setEnd(config?.end||'22:00')
  setCriteria(config?{niche:config.niche,minimum:config.minimum_cents?String(config.minimum_cents/100):'',maximum:config.maximum_cents<100000000?String(config.maximum_cents/100):'',rate:config.minimum_rate_percent?String(config.minimum_rate_percent):'',order:config.order||'relevance',discounted:!!config.minimum_discount_percent}:emptyScoutCriteria)
 },[selected?.id,selected?.revision])
 useEffect(()=>{setJobs([]);setEditing(null);sessionStorage.setItem('filiauto-group-'+workspace.tenant_id,group);releaseKey.current=crypto.randomUUID().replaceAll('-','');setJobCursor(null);queue().catch(e=>setNotice(errorMessage(e)));const timer=setInterval(()=>{if(group)queue().catch(()=>{})},4000);return()=>clearInterval(timer)},[group,root])
 useEffect(()=>{
  setActivity(null)
  if(!automation||!group)return
  let current=true
  const update=()=>api<{found:number;queued:number;sent:number;simulated:number}>(root+'/groups/'+group+'/activity').then(r=>{if(current)setActivity(r)}).catch(()=>{})
  update()
  const timer=setInterval(update,15000)
  return()=>{current=false;clearInterval(timer)}
 },[automation,group,root])
 async function loadLegacy(before=''){
  if(!group)return
  const chosen=group
  const page=await api<{items:Job[];next_cursor:string|null}>(root+'/distribution?'+new URLSearchParams({destination_id:chosen,workflow:'unclassified',before}))
  if(currentGroup.current!==chosen)return
  setLegacy(current=>before?[...current,...page.items]:page.items);setLegacyCursor(page.next_cursor)
 }
 useEffect(()=>{setLegacy([]);setLegacyCursor(null);if(!automation&&history&&group)loadLegacy().catch(e=>setNotice(errorMessage(e)))},[group,history,automation])
 async function addReady(){
  if(!group)return
  const errors:string[]=[]
  let added=0
  for(const row of prepared){
   try{await api(root+'/distribution','POST',{offer_id:row.product!.id,destination_id:group,require_review:true,stage_only:true,send_photo:true,art:false,format:'square'});added++}
   catch(e){errors.push(row.product!.name+': '+errorMessage(e))}
  }
  setHandoff(false)
  await queue()
  setNotice([added+' ofertas encaminhadas à fila.',...errors].join('\n'))
 }
 async function release(quantity:number|null){
  const result=await api<{results:{state:string}[]}>(root+'/queue/release','POST',{destination_id:group,count:quantity,request_key:releaseKey.current,workflow:'manual'})
  releaseKey.current=crypto.randomUUID().replaceAll('-','')
  await queue()
  setNotice(`${result.results.filter(r=>r.state==='released').length} liberadas · ${result.results.filter(r=>r.state==='blocked').length} bloqueadas`)
 }
 async function saveMode(enabled:boolean){
  if(!selected||!config)return
  const settings = automation ? {
    ...scoutPayload(criteria), interval_minutes:interval, start, end, daily_limit:daily, approval, image:photo,
    ...(template?{message_template:template}:{}), enabled, collect:enabled,
  } : {manual_interval_minutes:interval, prepared:enabled}
  const saved=await api<{groupConfig:GroupConfig;revision:string}>(root+'/groups/'+selected.id,'PUT',{
    ...config,manual_interval_minutes:config.manual_interval_minutes||config.interval_minutes,...settings,
    offer_mode:'separate',consent:enabled||config.consent||false,expected_revision:selected.revision
  })
  setGroups(all=>all.map(g=>g.id===selected.id?{...g,...saved}:g))
  setNotice(enabled?'Automação ativada. A fila respeita as regras e pausas da operação.':'Configuração salva com automação pausada.')
 }
 async function readLinks(){
  const urls=links.split(/\r?\n/).map(x=>x.trim()).filter(Boolean)
  if(urls.length>200){setNotice('Envie até 200 links por vez.');return}
  const result=await api<{results:{index:number;url:string;accepted:boolean;reason:string}[]}>(root+'/links','POST',{urls,request_key:batchKey.current})
  setRejections(result.results.filter(x=>!x.accepted))
  setNotice(result.results.filter(x=>x.accepted).length+' links recebidos. A leitura continua em segundo plano.')
  batchKey.current=crypto.randomUUID().replaceAll('-','')
  setLinks(result.results.filter(x=>!x.accepted).map(x=>x.url).join('\n'))
  await load()
 }
 const owner=workspace.role==='owner'
 const canActivate=!!config?.local_sending||selected?.channel==='simulation'
 const groupOptions=<><option value="">Escolha um grupo</option>{groups.map(g=><option key={g.id} value={g.id}>{g.name}</option>)}</>
 return <div className="offers-operating offers-reference">
  {!automation&&<nav className="tabs" aria-label="Ofertas manuais">
   <button aria-pressed={tab==='products'} onClick={()=>{setTab('products');setHandoff(false);setHistory(false)}}><Icon name="offers" size={16}/> Ler links</button>
   <button aria-pressed={tab==='queue'&&!history} onClick={()=>{setTab('queue');setHistory(false)}}><Icon name="arrow" size={16}/> Enviar ofertas</button>
   <button aria-pressed={tab==='queue'&&history} onClick={()=>{setTab('queue');setHistory(true)}}>Histórico</button>
  </nav>}
  {notice&&<p role="status" className="feedback preserve">{notice}</p>}
  {!automation&&tab==='products'?<>
   <section className="panel"><h2>Adicionar links</h2>
    <label>Cole seus links de afiliado, um por linha<textarea rows={4} value={links} onChange={e=>{setLinks(e.target.value);batchKey.current=crypto.randomUUID().replaceAll('-','')}}/></label>
    <div className="section-heading"><small>{links.split(/\r?\n/).filter(x=>x.trim()).length} links identificados</small><button className="primary" disabled={busy||!links.trim()||workspace.role==='reader'} onClick={()=>run(readLinks)}>Ler produtos</button></div>
    {rejections.length>0&&<details open><summary>{rejections.length} links não aceitos</summary>{rejections.map(r=><p key={r.index}>Linha {r.index+1} · {r.reason}</p>)}</details>}
   </section>
   <div className="section-heading"><h2>Produtos processados</h2><small>{prepared.length} prontos · {rows.length-prepared.length} pendentes</small></div>
   <section className="panel">{rows.filter(row=>row.origin!=='auto_scout').map(row=><ProductRow key={row.id} row={row} workspace={workspace} reload={load}/>)}{!rows.length&&<p>Cole seus links para preparar as primeiras ofertas.</p>}{cursor&&<button className="secondary" onClick={()=>run(()=>load(cursor))}>Mais produtos</button>}</section>
   <button className="primary full" disabled={busy||!prepared.length||workspace.role==='reader'} onClick={()=>{setTab('queue');setHandoff(true)}}>Preparar para envio →</button>
  </>:<>
   <section className="panel"><label>Grupo de destino<select aria-label="Grupo de destino" value={group} onChange={e=>setGroup(e.target.value)}>{groupOptions}</select></label>
    {!groups.length&&<a href="/app?area=destinations">Adicionar meu primeiro grupo</a>}
    {selected&&<small className={selected.channel==='simulation'?'offers-ready':'hint'}>{selected.channel==='simulation'?'● Conexão demonstrativa':config?.local_sending?'Envio autorizado para este grupo':'Envios reais ainda não autorizados'}</small>}
   </section>
   {handoff&&<section className="panel"><strong>{prepared.length} ofertas prontas carregadas</strong><p>Confirme acima o grupo que vai receber essas ofertas.</p><button className="primary full" disabled={busy||!group||!prepared.length} onClick={()=>run(addReady)}>Adicionar à fila deste grupo</button></section>}
   {!automation&&!history&&<section className="panel"><h2>Enviar ofertas manuais</h2>
    <div className="section-heading"><div><strong className="offers-accent">{pending.length}</strong><br/><small>Ofertas na fila exibida</small></div><Icon name="offers"/></div>
    <fieldset className="offers-quantity"><legend>Quantas ofertas deseja enviar?</legend>
     <label><input type="radio" checked={count===1} onChange={()=>{setCount(1);releaseKey.current=crypto.randomUUID().replaceAll('-','')}}/> Uma</label>
     <label><input type="radio" checked={count>1} onChange={()=>{setCount(2);releaseKey.current=crypto.randomUUID().replaceAll('-','')}}/> Quantidade</label>
     <label><input type="radio" checked={count===0} onChange={()=>{setCount(0);releaseKey.current=crypto.randomUUID().replaceAll('-','')}}/> Todas</label>
    </fieldset>
    {count>1&&<label>Quantidade de ofertas<input type="number" min="2" max="500" value={count} onChange={e=>{setCount(Math.max(2,Number(e.target.value)));releaseKey.current=crypto.randomUUID().replaceAll('-','')}}/></label>}
    <button className="primary full" disabled={!owner||busy||!group||!pending.length||!!selected?.manualPaused||count>500} onClick={()=>run(()=>release(count||null))}>Enviar ofertas</button>
    <button className="text-button" disabled={!owner||busy||!group} onClick={()=>run(async()=>{const paused=!selected?.manualPaused;await api(root+'/queue/'+group+'/pause','PUT',{enabled:paused});setGroups(all=>all.map(g=>g.id===group?{...g,manualPaused:paused}:g))})}>{selected?.manualPaused?'Retomar envio manual':'Pausar envio manual'}</button>
   </section>}
   {(automation||!history)&&<section className="panel"><h2>{automation?'Configurar garimpo automático':'Enviar fila automaticamente'}</h2>
    {!config?<p>Selecione um grupo cadastrado em Meus grupos.</p>:!owner||!policy.automations||automation&&!policy.scout_automatic?<p>Disponível para responsáveis no plano Pro.</p>:
     <form onSubmit={e=>{e.preventDefault();run(()=>saveMode(active))}}>
      {automation&&<ScoutFilters value={criteria} change={setCriteria} requireNiche collapseExtras/>}
      <label>Intervalo entre ofertas<select value={interval} onChange={e=>setIntervalMinutes(Number(e.target.value))}>{[...new Set([5,10,15,30,60,120,interval])].sort((a,b)=>a-b).map(n=><option key={n} value={n}>A cada {n} minutos</option>)}</select></label>
      {automation&&<details><summary>Horários, limite e mensagem</summary>
       <div className="form-grid"><label>Horário inicial<input required type="time" value={start} onChange={e=>setStart(e.target.value)}/></label><label>Horário final<input required type="time" value={end} onChange={e=>setEnd(e.target.value)}/></label></div>
       <label>Limite diário<input type="number" min="1" max="10000" value={daily} onChange={e=>setDaily(Number(e.target.value))}/></label>
       <label>Modelo de mensagem<textarea maxLength={2000} value={template} onChange={e=>setTemplate(e.target.value)}/></label>
       <label className="check"><input type="checkbox" checked={approval} onChange={e=>setApproval(e.target.checked)}/>Exigir aprovação prévia</label>
       <label className="check"><input type="checkbox" checked={photo} onChange={e=>setPhoto(e.target.checked)}/>Enviar fotografia do produto</label>
      </details>}
      {!config.local_sending&&selected?.channel!=='simulation'&&<a href="/app?area=destinations">Autorizar envio em Meus grupos</a>}
      <div className="section-heading"><div><strong>{active?'Ativa':'Pausada'}</strong>{automation&&approval&&<small className="offers-mode-status">As ofertas aguardam aprovação.</small>}</div>
       <button type="button" role="switch" aria-label={automation?'Garimpo automático':'Envio automático da fila manual'} aria-checked={active} className="offers-switch" disabled={busy||(!canActivate&&!active)} onClick={()=>run(()=>saveMode(!active))}><span/></button>
      </div>
      <button className="secondary" disabled={busy}>Salvar configuração</button>
      {automation&&<button type="button" className="primary full" disabled={busy||(!canActivate&&!active)} onClick={()=>run(()=>saveMode(!active))}>{active?'Pausar automação':'Iniciar automação'}</button>}
     </form>}
   </section>}
   {!automation&&history&&(legacy.length>0||legacyCursor)&&<section className="panel"><h2>Ofertas antigas para revisão</h2><p>A origem destas tarefas não foi registrada. Revise o produto e adicione-o de novo em Ler links se desejar publicá-lo.</p>
    {legacy.map(job=><article className="operating-product" key={job.id}><ProductPhoto src={job.snapshot.photo_asset?'/api/v1'+root+'/media/'+job.snapshot.photo_asset:null} name={job.snapshot.name}/><div><strong>{job.snapshot.name}</strong><p>{money(job.snapshot.price_cents)}</p></div></article>)}
    {legacyCursor&&<button className="secondary" onClick={()=>run(()=>loadLegacy(legacyCursor))}>Mais ofertas antigas</button>}
   </section>}
   <section className="panel"><h2>{automation?'Atividade automática':history?'Histórico de envios':'Fila de envio'}</h2>
    {automation&&activity&&<div className="automation-kpis">{[['Encontradas',activity.found],['Na fila',activity.queued],[selected?.channel==='simulation'?'Simuladas':'Enviadas',selected?.channel==='simulation'?activity.simulated:activity.sent]].map(([label,value])=><div key={label}><strong>{value}</strong><small>{label}</small></div>)}</div>}
    <small>{(automation?jobs:history?jobs.filter(j=>!waiting(j)):pending).length} ofertas carregadas</small>
    {(automation?jobs:history?jobs.filter(j=>!waiting(j)):pending).map(j=><article className="operating-product" key={j.id}><ProductPhoto src={j.snapshot.photo_asset?'/api/v1'+root+'/media/'+j.snapshot.photo_asset:null} name={j.snapshot.name}/><div className="operating-product-body">
     <div className="section-heading"><strong>{j.snapshot.name}</strong><small className="offers-accent">{labels[j.state]||j.state}</small></div><small>{money(j.snapshot.price_cents)} · {j.origin==='manual_scout'?'Garimpo manual':j.origin==='auto_scout'?'Garimpo automático':j.origin==='manual_link'?'Link manual':'Origem não registrada'}</small>
     {(j.error||j.blocked)&&<p>{j.error||j.blocked}</p>}
     {!history&&workspace.role!=='reader'&&['pending','review'].includes(j.state)&&<div className="row-actions">
      <button className="text-button" onClick={()=>setEditing(j)}>Editar mensagem</button>
      <button className="text-button" disabled={busy||j.priority>=100} onClick={()=>run(async()=>{await api(root+'/distribution/'+j.id,'PATCH',{expected_fence:j.fence,priority:Math.min(100,Math.max(...pending.map(p=>p.priority))+1)});await queue()})}>Priorizar</button>
      {automation&&j.state==='review'&&j.automationId&&active&&<button className="text-button" disabled={busy} onClick={()=>run(async()=>{await api(root+'/distribution/'+j.id+'/action','POST',{action:'approve'});await queue()})}>Aprovar envio</button>}
      <button className="text-button" disabled={busy} onClick={()=>run(async()=>{await api(root+'/distribution/'+j.id+'/action','POST',{action:'cancel'});await queue()})}>Retirar</button>
     </div>}
    </div></article>)}
    {!group&&<p>Escolha um grupo para abrir sua fila.</p>}{group&&!(history?jobs.some(j=>!waiting(j)):pending.length)&&<p>{history?'Nenhum envio neste histórico.':'A fila deste grupo está vazia.'}</p>}
    {jobCursor&&<button className="secondary" onClick={()=>run(()=>queue(jobCursor))}>Carregar mais</button>}

    {editing&&<form onSubmit={e=>{e.preventDefault();run(async()=>{await api(root+'/distribution/'+editing.id,'PATCH',{expected_fence:editing.fence,message:editing.message});setEditing(null);await queue()})}}><label>Mensagem pendente<textarea rows={6} required maxLength={3000} value={editing.message} onChange={e=>setEditing({...editing,message:e.target.value})}/></label><button className="primary" disabled={busy}>Salvar mensagem</button><button type="button" className="secondary" onClick={()=>setEditing(null)}>Fechar</button></form>}
   </section>
  </>}
 </div>
}
