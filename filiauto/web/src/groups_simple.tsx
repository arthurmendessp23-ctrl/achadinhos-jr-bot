import {useEffect,useState} from 'react'
import {api,errorMessage,type Workspace} from './api'

type Config={connection_id:string;external_id:string;name:string;niche:string;consent:boolean;local_sending?:boolean;enabled?:boolean;prepared?:boolean;collect?:boolean|null}
type Row={id:string;name:string;revision:string;channel:string;groupConfig?:Config}
type Connection={id:string;name:string;number?:string;provider:string;status:string}
type Eligible={id:string;name:string;simulated:boolean}

export function GroupsSimple({workspace}:{workspace:Workspace}){
 const root='/workspaces/'+workspace.tenant_id
 const [rows,setRows]=useState<Row[]>([]),[connections,setConnections]=useState<Connection[]>([]),[eligible,setEligible]=useState<Eligible[]>([])
 const [editing,setEditing]=useState<Config|null>(null),[current,setCurrent]=useState<Row|null>(null),[notice,setNotice]=useState(''),[busy,setBusy]=useState(false)
 const owner=workspace.role==='owner'
 async function load(){
  const items:Row[]=[]
  let before=''
  do{const page=await api<{items:Row[];next_cursor:string|null}>(root+'/destinations?status=active&before='+before);items.push(...page.items);before=page.next_cursor||''}while(before)
  setRows(items)
  if(owner)setConnections((await api<Connection[]>(root+'/channels')).filter(c=>c.provider==='simulation'||c.provider==='whatsapp_web'))
 }
 useEffect(()=>{load().catch(e=>setNotice(errorMessage(e)))},[root])
 useEffect(()=>{
  let active=true
  setEligible([])
  if(editing?.connection_id&&!current)api<{items:Eligible[]}>(root+'/channels/'+editing.connection_id+'/eligible-groups').then(r=>{if(active)setEligible(r.items)}).catch(e=>{if(active)setNotice(errorMessage(e))})
  return()=>{active=false}
 },[root,editing?.connection_id,current?.id])
 async function run(action:()=>Promise<void>){setBusy(true);setNotice('');try{await action();await load()}catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}}
 const real=connections.find(c=>c.id===editing?.connection_id)?.provider==='whatsapp_web'
 return <div className="offers-reference">
  <div className="section-heading"><h2>Grupos cadastrados</h2>{owner&&<button className="primary" onClick={()=>{setCurrent(null);setEditing({connection_id:new URLSearchParams(location.search).get('connection')||'',external_id:'',name:'',niche:'Variedades',consent:false})}}>Adicionar grupo</button>}</div>
  {notice&&<p role="status" className="feedback">{notice}</p>}
  {!rows.length&&<section className="panel"><p>Nenhum grupo cadastrado.</p><a href="/app?area=integrations">Conectar WhatsApp</a></section>}
  {rows.map(row=><section className="panel" key={row.id}><div className="section-heading"><strong>{row.name}</strong><small>{row.channel==='simulation'?'Demonstração':connections.find(c=>c.id===row.groupConfig?.connection_id)?.status==='connected'?'WhatsApp conectado':'WhatsApp'}</small></div><div className="row-actions"><a className="secondary inline" href={'/app?area=automations&group='+row.id}>Configurar automação</a>{owner&&row.groupConfig&&<button className="secondary" onClick={()=>{setCurrent(row);setEditing({...row.groupConfig!})}}>Permissões do grupo</button>}{owner&&<button className="text-button" disabled={busy} onClick={()=>{if(confirm('Remover este grupo do Filiauto e pausar seus envios?'))run(async()=>{await api(root+'/groups/'+row.id,'DELETE');setNotice('Grupo removido. O histórico permanece salvo.')})}}>Remover</button>}</div></section>)}
  {editing&&<section className="panel"><h2>{current?'Permissões do grupo':'Novo grupo'}</h2><form onSubmit={e=>{e.preventDefault();run(async()=>{
   await api(root+'/groups'+(current?'/'+current.id:''),current?'PUT':'POST',{...editing,expected_revision:current?.revision||null})
   setEditing(null);setNotice('Grupo salvo.')
  })}}>
   {!current&&<><label>Conexão<select required value={editing.connection_id} onChange={e=>setEditing({...editing,connection_id:e.target.value,external_id:'',name:'',consent:false,local_sending:false})}><option value="">Selecione a conexão</option>{connections.map(c=><option value={c.id} key={c.id}>{c.number||c.name}</option>)}</select></label><label>Grupo<select required value={editing.external_id} onChange={e=>setEditing({...editing,external_id:e.target.value,name:eligible.find(g=>g.id===e.target.value)?.name.slice(0,120)||''})}><option value="">Selecione um grupo</option>{eligible.map(g=><option value={g.id} key={g.id}>{g.name}</option>)}</select></label></>}
   <label>Nome<input required minLength={2} maxLength={120} value={editing.name} onChange={e=>setEditing({...editing,name:e.target.value})}/></label>
   {real&&<label className="check"><input type="checkbox" checked={!!editing.local_sending} onChange={e=>{const enabled=e.target.checked;setEditing({...editing,local_sending:enabled,consent:enabled,...(!enabled?{enabled:false,prepared:false,collect:false}:{})})}}/>Autorizo o Filiauto a publicar neste grupo real pelo WhatsApp Web local</label>}
   <div className="row-actions"><button className="primary" disabled={busy}>Salvar grupo</button><button type="button" className="secondary" onClick={()=>setEditing(null)}>Cancelar</button></div>
  </form></section>}
 </div>
}
