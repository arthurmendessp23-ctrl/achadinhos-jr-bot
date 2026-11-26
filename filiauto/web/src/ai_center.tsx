import {useEffect,useState} from 'react'
import {api,errorMessage,type Workspace} from './api'
import './ai_center.css'

type Config={provider:string;model:string;mode:string;requests_month:number;tokens_run:number;tokens_month:number;allow_paid:boolean;
 input_price_million?:number|null;output_price_million?:number|null;requests_day?:number|null;requests_minute?:number|null;tokens_day?:number|null;tokens_minute?:number|null}
type Sample={status:string;quality:number;input_tokens?:number|null;output_tokens?:number|null;elapsed_ms?:number;checked:string}
type Profile={configured:boolean;config?:Config;revision?:string;models?:string[];billing?:Record<string,string>;checked?:string;sample?:Sample}
type Recommendation={provider:string;model:string;revision:string;quality:number;elapsed_ms:number;projected_cost:number|null;risk:boolean}
type Strategy='free'|'balanced'|'quality'
type FormMode='automatic'|'manual'
type Data={names:Record<string,string>;providers:Record<string,Profile>;active:Partial<Config>;strategy:Strategy;reserve?:string;budget_usd?:number;legacy?:boolean;
 usage_today:{calls:number;input:number;output:number;measured:number};usage_month:{calls?:number;reserved?:number;reported?:number;reserved_usd?:number};
 forecast:{groups:number;by_group:{name:string;slots_today:number;slots_month:number}[];slots_today:number;slots_month:number;days_left_utc:number;observed_days:number;calls_daily:number|null;peak_calls_daily:number|null;
 input_daily:number|null;output_daily:number|null;reserved_daily:number|null;low_calls_daily:number|null;history_daily:{day:string;calls:number}[]};recommendations:Record<Strategy,Recommendation[]>;
 history:{provider:string;model:string;at:string}[];known_limits?:{at:string;limits:{requests_day?:number;tokens_minute?:number}}|null}

const strategies:Record<Strategy,string>={free:'Priorizar gratuito',balanced:'Equilibrado',quality:'Priorizar qualidade'}
const limits=[
 ['requests_day','Chamadas por dia'],['requests_minute','Chamadas por minuto'],['tokens_day','Tokens por dia'],['tokens_minute','Tokens por minuto'],
 ['input_price_million','USD por milhão de tokens de entrada'],['output_price_million','USD por milhão de tokens de saída'],
] as const
const show=(value:number|null|undefined)=>value==null?'Desconhecido':value.toLocaleString('pt-BR',{maximumFractionDigits:2})
const usd=(value:number|null|undefined)=>value==null?'Desconhecido':'US$ '+value.toLocaleString('pt-BR',{maximumFractionDigits:6})
const defaultConfig=(provider:string):Config=>({provider,model:'',mode:'econômico',requests_month:30,tokens_run:6000,tokens_month:50000,allow_paid:false})

export function AICenter({workspace}:{workspace:Workspace}){
 const endpoint='/workspaces/'+workspace.tenant_id+'/ai-center'
 const [data,setData]=useState<Data|null>(null),[config,setConfig]=useState<Config|null>(null)
 const [strategy,setStrategy]=useState<Strategy>('free'),[mode,setMode]=useState<FormMode>('automatic')
 const [budget,setBudget]=useState(''),[reserve,setReserve]=useState(''),[secret,setSecret]=useState('')
 const [results,setResults]=useState<Recommendation[]|null>(null)
 const [catalogue,setCatalogue]=useState<{provider:string;models:string[];billing:Record<string,string>}|null>(null)
 const [manualModel,setManualModel]=useState(false)
 const [authorized,setAuthorized]=useState(false),[busy,setBusy]=useState(false),[notice,setNotice]=useState('')
 async function load(){
  const result=await api<Data>(endpoint)
  setData(result)
  return result
 }
 useEffect(()=>{
  let active=true
  api<Data>(endpoint).then(result=>{
   if(!active)return
   const provider=result.active.provider&&result.active.provider!=='none'?result.active.provider:'groq'
   setData(result);setConfig(result.providers[provider]?.config||defaultConfig(provider))
   setStrategy(result.strategy);setBudget(String(result.budget_usd||''));setReserve(result.reserve||'')
  }).catch(e=>{if(active)setNotice(errorMessage(e))})
  return()=>{active=false}
 },[endpoint])
 async function run(action:()=>Promise<void>){
  setBusy(true);setNotice('')
  try{await action()}catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}
 }
 if(!data||!config)return <section className="panel"><p role="status">{notice||'Carregando central de IA…'}</p></section>
 const current=config
 const snapshot=data
 const profile=data.providers[config.provider]
 const models=catalogue?.provider===config.provider?catalogue.models:profile.models||[]
 const billing=catalogue?.provider===config.provider?catalogue.billing:profile.billing||{}
 const tiers:Record<string,string>={free:'Gratuito',paid:'Pago',quota:'Gratuito com cota / pago conforme a conta',local:'Local',unknown:'Preço a confirmar'}
 const forecast=data.forecast
 const recommendation=results?.[0]
 const projectedCalls=forecast.calls_daily==null?null:(data.usage_month.calls||0)+forecast.calls_daily*forecast.days_left_utc
 const projectedTokens=forecast.reserved_daily==null?null:(data.usage_month.reserved||0)+forecast.reserved_daily*forecast.days_left_utc
 const peakCalls=forecast.peak_calls_daily==null?null:(data.usage_month.calls||0)+forecast.peak_calls_daily*forecast.days_left_utc
 const lowCalls=forecast.low_calls_daily==null?null:(data.usage_month.calls||0)+forecast.low_calls_daily*forecast.days_left_utc
 const maximumCalls=Math.max(1,...forecast.history_daily.map(point=>point.calls))
 const fits=projectedCalls===null||projectedTokens===null||data.active.requests_month===undefined||data.active.tokens_month===undefined?null:
  projectedCalls<=data.active.requests_month&&projectedTokens<=data.active.tokens_month
 function select(provider:string){
  setConfig(snapshot.providers[provider]?.config||defaultConfig(provider))
  setSecret('');setAuthorized(false);setResults(null);setManualModel(false);setNotice('')
 }
 async function testApi(temporary=''){
  const result=await api<{models:string[];billing:Record<string,string>}>(endpoint+'/providers/'+current.provider+'/discover','POST',{secret:temporary},AbortSignal.timeout(35000))
  setCatalogue({provider:current.provider,...result})
  setNotice(result.models.length
   ? 'API respondeu. '+result.models.length+' modelos no catálogo. Selecione um modelo para continuar.'
   : 'API respondeu sem modelos disponíveis para esta conexão.')
 }
 function update(change:Partial<Config>){setConfig({...current,...change});setResults(null);setAuthorized(false)}
 async function apply(provider:string,revision:string){
  if(!window.confirm('Aplicar esta configuração à seleção automática de ofertas?'))return
  await api(endpoint+'/apply','POST',{provider,revision,strategy,budget_usd:budget?Number(budget):null,
   reserve:reserve||null,reserve_revision:reserve?snapshot.providers[reserve]?.revision:null})
  await load();setResults(null);setNotice('Modelo aplicado à seleção automática de ofertas.')
 }
 const applicable=!!profile.revision&&!!config.model&&!secret&&Object.entries(config).every(([field,value])=>
  profile.config?.[field as keyof Config]===value)
 return <div className="ai-center" aria-busy={busy}>
  <section className="panel">
   <h2>Inteligência artificial</h2>
   <p>Modelo ativo: <strong>{data.active.model?data.names[data.active.provider||'']+' · '+data.active.model:'Motor nativo'}</strong></p>
   {data.active.model&&<button className="secondary" disabled={busy} onClick={()=>run(async()=>{
    await api(endpoint+'/native','POST',{});await load();setStrategy('free');setReserve('');setBudget('');setResults(null);setNotice('Motor nativo aplicado.')
   })}>Usar motor nativo</button>}
   <details><summary>Horários de publicação e grupos</summary><div className="ai-center-metrics">
    <div><span>Automações em andamento</span><strong>{forecast.groups}</strong></div>
    <div><span>Horários de publicação hoje</span><strong>{forecast.slots_today}</strong></div>
    <div><span>Horários de publicação no mês</span><strong>{forecast.slots_month}</strong></div>
   </div>
   <p className="hint">Os horários são capacidade de publicação. A IA pode avaliar produtos em lote ou reutilizar resultados anteriores.</p>
   {forecast.by_group.length>0&&<ul>{forecast.by_group.map((group,index)=>
    <li key={group.name+index}>{group.name} · {group.slots_today} hoje · {group.slots_month} no mês</li>)}</ul>}</details>
  </section>
  <section className="panel">
   <h3>Provedores e modelos</h3>
   <form onSubmit={e=>{e.preventDefault();void run(async()=>{
    await api(endpoint+'/providers/'+config.provider,'PUT',{config,secret})
    setSecret('');setAuthorized(false);await load();setNotice('Provedor salvo.')
    if(secret||!models.length)await testApi()
   })}}>
    <div className="form-grid">
     <label>Provedor<select disabled={busy} value={config.provider} onChange={e=>{
      const provider=e.target.value
      select(provider)
      const next=snapshot.providers[provider]
      if((next.configured||provider==='ollama')&&!next.models?.length)void run(async()=>{
       const result=await api<{models:string[];billing:Record<string,string>}>(endpoint+'/providers/'+provider+'/discover','POST',{})
       setCatalogue({provider,...result})
      })
     }}>{Object.entries(data.names).map(([id,name])=><option key={id} value={id}>{name}{data.providers[id]?.configured?' · chave salva':''}</option>)}</select></label>
     {config.provider!=='ollama'&&<label>Chave de API<input type="password" autoComplete="new-password" value={secret} disabled={busy} onChange={e=>{setCatalogue(null);setSecret(e.target.value);setAuthorized(false);setNotice('')}} placeholder={profile.configured?'Chave já salva':'Chave da sua conta de teste'}/></label>}
     <label className="ai-model-field">Modelo<select disabled={busy} value={manualModel?'!manual':config.model} onChange={e=>{
      setManualModel(e.target.value==='!manual')
      update({model:e.target.value==='!manual'?'':e.target.value})
     }}><option value="">Escolha um modelo</option>
      {config.model&&!models.includes(config.model)&&<option value={config.model}>{config.model} (fora do catálogo carregado)</option>}
      {models.map(model=><option key={model} value={model}>{model} ({tiers[billing[model]||'unknown']})</option>)}
      <option value="!manual">Informar identificador manualmente</option>
     </select></label>
     {manualModel&&<label>Identificador do modelo<input value={config.model} maxLength={100} onChange={e=>update({model:e.target.value})}/></label>}
    </div>
    <details>
     <summary>Ajustes avançados e orçamento</summary>
     <div className="form-grid">
      <label>Profundidade da análise<select value={config.mode} onChange={e=>update({mode:e.target.value})}><option>econômico</option><option>inteligente</option><option>aprofundado</option></select></label>
      {limits.map(([id,label])=><label key={id}>{label}<input type="number" step={id.includes('price')?'any':1} min={id.includes('price')?0:1} value={config[id]??''} onChange={e=>update({[id]:e.target.value===''?null:Number(e.target.value)})}/></label>)}
      <label>Tentativas mensais<input type="number" required min={1} max={1000} value={config.requests_month} onChange={e=>update({requests_month:Number(e.target.value)})}/></label>
      <label>Tokens reserváveis por análise<input type="number" required min={1000} max={24000} value={config.tokens_run} onChange={e=>update({tokens_run:Number(e.target.value)})}/></label>
      <label>Tokens reserváveis por mês<input type="number" required min={1000} max={24000000} value={config.tokens_month} onChange={e=>update({tokens_month:Number(e.target.value)})}/></label>
     </div>
     <p className="hint">Origem: valores informados por você. Os controles locais renovam em UTC e não representam o saldo do provedor.</p>
    </details>
    {config.provider!=='ollama'&&<label className="check"><input type="checkbox" checked={config.allow_paid} onChange={e=>update({allow_paid:e.target.checked})}/>Autorizo chamadas com a chave deste provedor dentro do orçamento aplicado</label>}
    <div className="row-actions">
     <button className="primary" disabled={busy}>Salvar configuração</button>
     <button type="button" className="secondary" disabled={busy||(!secret.trim()&&!profile.configured&&config.provider!=='ollama')} onClick={()=>run(()=>testApi(secret))}>Testar API</button>
    </div>
   </form>
   <p className="hint">Testar API consulta o catálogo. Salve para guardar a configuração.</p>
   {notice&&<p className="feedback" role="status">{notice}</p>}
   <details><summary>Testar a resposta do modelo</summary>
   <label className="check"><input type="checkbox" checked={authorized} onChange={e=>setAuthorized(e.target.checked)}/>Autorizo uma pequena análise de teste. Pode consumir cota do provedor.</label>
   <button type="button" className="secondary" disabled={busy||!applicable||!authorized} onClick={()=>run(async()=>{
    const result=await api<Sample>(endpoint+'/providers/'+config.provider+'/sample','POST',{authorized:true})
    setAuthorized(false);await load();setNotice('Teste: '+result.status)
   })}>Testar modelo salvo</button>
   {profile.sample&&<p>Último teste em {new Date(profile.sample.checked).toLocaleString('pt-BR')} · {profile.sample.quality}/2 classificações corretas · {show(profile.sample.elapsed_ms)} ms · entrada {show(profile.sample.input_tokens)} · saída {show(profile.sample.output_tokens)}.</p>}
   </details>
  </section>
  <details className="panel"><summary>Ativação e recomendações</summary>
   <div className="form-grid">
    <label>Modo<select value={mode} onChange={e=>{setMode(e.target.value as FormMode);setResults(null)}}><option value="automatic">Recomendar com base na operação</option><option value="manual">Escolher manualmente</option></select></label>
    <label>Estratégia<select value={strategy} onChange={e=>{setStrategy(e.target.value as Strategy);setResults(null)}}>{Object.entries(strategies).map(([key,label])=><option key={key} value={key}>{label}</option>)}</select></label>
    <label>Orçamento mensal para seleção (USD)<input type="number" min=".01" max="10000" step="any" value={budget} onChange={e=>{setBudget(e.target.value);setResults(null)}} placeholder="Opcional no modo gratuito"/></label>
    <label>Modelo de reserva<select value={reserve} onChange={e=>{setReserve(e.target.value);setResults(null)}}><option value="">Somente motor nativo</option>{Object.entries(data.providers).filter(([,p])=>p.revision&&p.sample?.quality===2).map(([name,p])=><option key={name} value={name}>{data.names[name]} · {p.config?.model}</option>)}</select></label>
   </div>
   {mode==='automatic'?<>
    <button className="primary" disabled={busy} onClick={()=>run(async()=>{
     const result=await api<Data>(endpoint+(budget?'?budget_usd='+encodeURIComponent(budget):''))
     setData(result);setResults(result.recommendations[strategy])
    })}>Encontrar melhor configuração</button>
    {results&&(!recommendation?<p>Dados insuficientes para recomendar um modelo. O motor nativo está disponível. Teste um modelo salvo para medir compatibilidade e tempo de resposta.</p>:<>
     <p><strong>{data.names[recommendation.provider]} · {recommendation.model}</strong></p>
     <p>{recommendation.quality}/2 classificações no teste · {show(recommendation.elapsed_ms)} ms · custo mensal projetado {usd(recommendation.projected_cost)}.</p>
     <p>{recommendation.risk?'A projeção indica risco de atingir um limite conhecido.':'A comparação considerou compatibilidade, resposta observada e limites informados.'} A troca vale para a avaliação de novas ofertas.</p>
     <p className="hint">{results.length} opção(ões) elegível(is). A recomendação não executa testes nem ativa o modelo.</p>
     <button className="primary" disabled={busy} onClick={()=>run(()=>apply(recommendation.provider,recommendation.revision))}>Aplicar configuração recomendada</button>
    </>)}
   </>:<button className="primary" disabled={busy||!applicable} onClick={()=>run(()=>apply(config.provider,profile.revision!))}>Aplicar modelo selecionado</button>}
  </details>
  <section className="panel">
   <h3>Consumo da seleção de ofertas</h3>
   <div className="ai-center-metrics">
    <div><span>Tentativas hoje</span><strong>{data.usage_today.calls}</strong></div>
    <div><span>Tokens informados hoje</span><strong>{show(data.usage_today.measured?data.usage_today.input+data.usage_today.output:null)}</strong></div>
    <div><span>Tokens informados no mês</span><strong>{show(data.usage_month.reported)}</strong></div>
   </div>
   <details><summary>Previsão de uso e limites</summary>
   <p>Estimativa em {forecast.observed_days} dia(s) com uso registrado · {show(forecast.calls_daily)} chamadas/dia · entrada {show(forecast.input_daily)} e saída {show(forecast.output_daily)} tokens/dia.</p>
   <p>Até o fim do mês: {show(lowCalls)} chamadas no cenário de menor uso · {show(projectedCalls)} no provável · {show(peakCalls)} no de pico. Reserva provável: {show(projectedTokens)} tokens.</p>
   <p>Limites locais do modelo ativo: {show(data.active.requests_day)} chamadas/dia · {show(data.active.requests_minute)} chamadas/min. Um pico curto pode atingir o limite por minuto mesmo com margem diária.</p>
   {data.known_limits&&<p>Groq informou em {new Date(data.known_limits.at).toLocaleString('pt-BR')}: {show(data.known_limits.limits.requests_day)} chamadas/dia · {show(data.known_limits.limits.tokens_minute)} tokens/min.</p>}
   <p>{fits===null?'Ainda faltam dados para estimar se o uso cabe no mês.':fits?'A projeção cabe no orçamento local de chamadas e tokens.':'A projeção ultrapassa o orçamento local de chamadas ou tokens.'} Cota restante não verificável automaticamente.</p>
   <p className="hint">Reserva financeira registrada: {usd(data.usage_month.reserved_usd)}. Reservas são estimativas operacionais e o provedor pode registrar uso fora do Filiauto.</p>
   </details>{forecast.history_daily.length>0&&<details><summary>Tentativas recentes por dia UTC</summary><ul className="ai-center-history">{forecast.history_daily.map(point=>
    <li key={point.day}><time>{point.day}</time><meter aria-label={'Tentativas em '+point.day} min={0} max={maximumCalls} value={point.calls}/><span>{point.calls}</span></li>)}</ul></details>}
   {data.history.length>0&&<details><summary>Histórico de modelos aplicados</summary><ul>{data.history.map(h=><li key={h.at+h.model}>{new Date(h.at).toLocaleString('pt-BR')} · {data.names[h.provider]?data.names[h.provider]+' · ':''}{h.model}</li>)}</ul></details>}
  </section>
 </div>
}
