import {useEffect,useState} from 'react'
import {api,errorMessage,type Workspace} from './api'
import {GroupAvatar} from './groups_simple'
import {Icon} from './ui'

type Group={id:string;name:string;active:boolean;phase:string;pending:number|null;coverage_minutes:number|null}
type Activity={id:string;at:string;code:string;message:string;group?:string;queued?:number;provider?:string}
type Summary={real_publications:number;manual_pending:number;automated_pending:number;enabled_automations:number;
 scout_found_today:number|null;groups:Group[];automation_access:boolean;recent_activity:Activity[]}

const phaseLabels:Record<string,string>={
 paused:'Pausada',not_scheduled:'Aguardando agenda',waiting:'Aguardando rodada',stocked:'Fila abastecida',
 searching:'Garimpando',analyzing:'Analisando',preparing:'Preparando ofertas',refilling:'Reabastecendo',
 shopee_rate:'Limite da Shopee',shopee_busy:'Aguardando Shopee',catalogue_error:'Falha no catálogo',
 disconnected:'Desconectada',empty:'Sem ofertas aptas',error:'Falha registrada',plan_quota:'Limite do plano',
 run_quota:'Limite de consultas',
}
const activePhases=new Set(['stocked','searching','analyzing','preparing','refilling'])
const activityIcons:Record<string,string>={sent:'check',scout_finished:'scout',scout_wait:'scout',scout_ai:'ai',message_ai:'ai',uncertain:'help'}
const number=(value?:number|null)=>value==null?'—':value.toLocaleString('pt-BR')

function AutomationRow({root,group,available}:{root:string;group:Group;available:boolean}){
 const healthy=group.active&&activePhases.has(group.phase)
 const link=available?new URLSearchParams({area:'smartflow',group:group.id}):new URLSearchParams({area:'destinations'})
 return <a className="dashboard-group" href={'/app?'+link}>
  <GroupAvatar root={root} id={group.id} name={group.name} hasPhoto/>
  <strong>{group.name}</strong>
  <span className="dashboard-state" data-healthy={healthy}>{phaseLabels[group.phase]||(group.active?'Estado em verificação':'Pausada')}</span>
  <span className="dashboard-group-count"><Icon name="offers" size={16}/> {number(group.pending)} na fila</span>
  <span className="dashboard-group-count"><Icon name="clock" size={16}/> {group.coverage_minutes==null?'—':group.coverage_minutes+' min'}</span>
  <Icon name="chevron" size={16}/>
 </a>
}

export function Dashboard2({workspace,navigate,canWrite}:{workspace:Workspace;navigate:(id:string)=>void;canWrite:boolean}){
 const root='/workspaces/'+workspace.tenant_id
 const [data,setData]=useState<Summary|null>(null),[notice,setNotice]=useState(''),[link,setLink]=useState('')
 useEffect(()=>{
  const controller=new AbortController()
  api<Summary>(root+'/overview?include_financial=false','GET',undefined,controller.signal).then(setData).catch(e=>{
   if(!controller.signal.aborted)setNotice(errorMessage(e))
  })
  return()=>controller.abort()
 },[root])
 const indicators=[
  {label:'Ofertas enviadas',icon:'send',value:data?.real_publications,detail:'Aceitas pelo aparelho'},
  {label:'Ofertas na fila',icon:'offers',value:data?data.manual_pending+data.automated_pending:null,
   detail:data?`${number(data.manual_pending)} manuais · ${number(data.automated_pending)} automáticas`:'Manuais e automáticas'},
  {label:'Automações ativas',icon:'destinations',value:data?.enabled_automations,detail:data?`de ${data.groups.length} grupos`:'Grupos cadastrados'},
  {label:'Garimpo hoje',icon:'bolt',value:data?.scout_found_today,detail:'Produtos encontrados no garimpo automático'},
 ]
 return <div className="simple-dashboard">
  {notice&&<p className="feedback" role="alert">{notice}</p>}
  <section className="dashboard-kpis" aria-label="Indicadores da operação">
   {indicators.map(metric=><article className="panel dashboard-kpi" key={metric.label}>
    <span className="dashboard-icon"><Icon name={metric.icon} size={25}/></span>
    <div><span>{metric.label}</span><strong>{number(metric.value)}</strong><small>{metric.detail}</small></div>
   </article>)}
  </section>
  <div className="dashboard-columns">
   <section className="panel" aria-labelledby="dashboard-automations">
    <h2 id="dashboard-automations">Status das automações</h2>
    <p>Acompanhe os grupos e a cobertura das filas.</p>
    {data?.groups.length?data.groups.map(group=><AutomationRow key={group.id} root={root} group={group} available={data.automation_access}/>):
     <p role="status">{data?'Nenhuma automação disponível.':notice?'Consulta indisponível.':'Carregando automações…'}</p>}
   </section>
   <section className="panel" aria-labelledby="dashboard-activity">
    <h2 id="dashboard-activity">Atividade recente</h2>
    {data?.recent_activity?.length?<ol className="dashboard-timeline">{data.recent_activity.map(event=>
     <li key={event.id} data-code={event.code}>
      <span className="dashboard-event-icon"><Icon name={activityIcons[event.code]||'help'} size={17}/></span>
      <div><strong>{event.code==='sent'?'Publicação aceita pelo aparelho':
       event.code==='scout_finished'&&event.queued?`Fila reabastecida · +${event.queued} ofertas`:
       event.code==='message_ai'?'Mensagem preparada com IA':
       event.code==='scout_ai'?'IA aplicada à classificação':event.message}</strong>
      <small>{event.group&&event.group+' · '}{event.provider&&event.provider.toUpperCase()+' · '}
       <time dateTime={event.at}>{new Date(event.at).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'})}</time>
      </small></div>
     </li>)}</ol>:<p role="status">{data?'Nenhum evento recente disponível.':notice?'Consulta indisponível.':'Carregando atividade…'}</p>}
   </section>
  </div>
  {canWrite&&<form className="panel quick-link" onSubmit={event=>{
   event.preventDefault()
   const url=new URL(location.href)
   url.searchParams.set('link',link)
   history.replaceState(null,'',url)
   navigate('composer')
  }}><label>Colar link de afiliado<input type="url" required value={link} onChange={e=>setLink(e.target.value)}
   placeholder="Cole o link da sua próxima oferta"/></label><button className="primary">Preparar oferta</button></form>}
 </div>
}
