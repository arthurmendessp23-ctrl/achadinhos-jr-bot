import {useEffect,useRef,useState} from 'react'
import {api,errorMessage,money,type Workspace} from './api'
import {Icon} from './ui'
import './ai_center.css'

type Config={provider:string;model:string;mode:string;requests_month:number;tokens_run:number;tokens_month:number;allow_paid:boolean;
 input_price_million?:number|null;output_price_million?:number|null;requests_day?:number|null;requests_minute?:number|null;tokens_day?:number|null;tokens_minute?:number|null}
type Catalogue={models:string[];billing:Record<string,string>}
type Profile=Partial<Catalogue>&{configured:boolean;config?:Config}
type Uses={messages:boolean;selection:boolean}
type State={names:Record<string,string>;providers:Record<string,Profile>;active:Partial<Config>;revision:string|null;
 uses:Uses;legacy_provider:string|null;budget_usd:number|null}
type Preview={mode:string;message:string;reason?:string}
const tiers:Record<string,string>={free:'Gratuito',paid:'Pago',quota:'Gratuito com cota / pago conforme a conta',local:'Local',unknown:'Preço a confirmar'}
const defaultConfig=(provider:string):Config=>({provider,model:'',mode:'econômico',requests_month:30,tokens_run:6000,tokens_month:50000,allow_paid:false})
const fields=[
 ['input_price_million','Entrada · USD por milhão',0,1000,'any'],['output_price_million','Saída · USD por milhão',0,1000,'any'],
 ['requests_month','Chamadas por mês',1,1000,1],['tokens_run','Tokens por análise',1000,24000,1],['tokens_month','Tokens por mês',1000,24000000,1],
 ['requests_day','Chamadas por dia',1,1000000,1],['requests_minute','Chamadas por minuto',1,100000,1],
 ['tokens_day','Tokens por dia',1,1000000000,1],['tokens_minute','Tokens por minuto',1,100000000,1],
] as const

export function AICenter({workspace}:{workspace:Workspace}){
 const root='/workspaces/'+workspace.tenant_id+'/ai-center'
 const [data,setData]=useState<State|null>(null),[config,setConfig]=useState<Config>(defaultConfig('groq'))
 const [uses,setUses]=useState<Uses>({messages:false,selection:false})
 const [secret,setSecret]=useState(''),[visible,setVisible]=useState(false),[manual,setManual]=useState(false)
 const [catalogue,setCatalogue]=useState<Catalogue|null>(null),[verified,setVerified]=useState('')
 const [budget,setBudget]=useState(''),[notice,setNotice]=useState(''),[busy,setBusy]=useState(false)
 const [preview,setPreview]=useState<Preview|null>(null)
 const help=useRef<HTMLDialogElement>(null),advanced=useRef<HTMLDetailsElement>(null)
 useEffect(()=>{
  const controller=new AbortController()
  api<State>(root+'/workspace','GET',undefined,controller.signal).then(state=>{
   if(controller.signal.aborted)return
   const provider=state.active.provider&&state.active.provider!=='none'?state.active.provider:state.legacy_provider||'groq'
   setData(state);setUses(state.uses);setBudget(String(state.budget_usd??''))
   setConfig({...defaultConfig(provider),...(state.providers[provider]?.config||{})})
  }).catch(error=>{if(!controller.signal.aborted)setNotice(errorMessage(error))})
  return()=>controller.abort()
 },[root])
 async function run(action:()=>Promise<void>){
  setBusy(true);setNotice('')
  try{await action()}catch(error){
   const message=errorMessage(error)
   if(message.includes('Opções avançadas')&&advanced.current)advanced.current.open=true
   setNotice(message)
  }finally{setBusy(false)}
 }
 const profile=data?.providers[config.provider]
 const models=catalogue?.models||profile?.models||[]
 const billing=catalogue?.billing||profile?.billing||{}
 const costLabel=tiers[billing[config.model]||'unknown']
 const activeLabel=uses.messages||uses.selection?'Salvar e ativar':'Salvar configuração'
 const previewReady=data?.uses.messages&&data.revision&&!data.legacy_provider&&
  data.active.provider===config.provider&&data.active.model===config.model&&!secret
 function changeModel(model:string){setConfig({...config,model});setVerified('');setPreview(null)}
 async function test(){
  const result=await api<Catalogue>(root+'/providers/'+config.provider+'/discover','POST',{secret},AbortSignal.timeout(35000))
  setCatalogue(result)
  const model=config.model||(!manual&&result.models.length===1?result.models[0]:'')
  if(model&&!config.model)setConfig({...config,model})
  setVerified(result.models.includes(model)?model:'')
  setNotice(model?(result.models.includes(model)?'Modelo encontrado no catálogo.':'API respondeu. O modelo selecionado não aparece no catálogo.'):
   result.models.length?'API respondeu. Escolha um dos '+result.models.length+' modelos.':'API respondeu sem listar modelos.')
 }
 return <div className="ai-studio" aria-busy={busy}>
  <header className="ai-page-header">
   <span className="ai-page-icon"><Icon name="ai" size={34}/></span>
   <div><h1>Inteligência artificial</h1><p>Escolha a IA e defina como usá-la no seu Filiauto.</p></div>
   <button className="ai-outline" onClick={()=>help.current?.showModal()}><Icon name="help" size={21}/> Como funciona?</button>
  </header>
  <dialog ref={help} className="ai-help" aria-labelledby="ai-help-title">
   <h2 id="ai-help-title">Como funciona?</h2>
   <p>Escolha o provedor, informe sua chave e use <strong>Testar IA</strong> para consultar o catálogo e conferir o modelo.</p>
   <p>Ative as tarefas que quiser. A IA pode sugerir uma chamada para sua mensagem e ajudar a avaliar produtos. O Filiauto confere preço, link e elegibilidade pelas regras do garimpo.</p>
   <p>O teste de acesso consulta o catálogo. A prévia gerada usa uma amostra fictícia e pode consumir sua cota.</p>
   <form method="dialog"><button className="ai-outline">Fechar</button></form>
  </dialog>
  {data?<div className="ai-page-grid">
   <form className="ai-glass ai-config" onSubmit={event=>{event.preventDefault();void run(async()=>{
    const saved=await api<{revision:string;profile:Profile}>(root+'/workspace','PUT',
     {config,secret,...uses,expected_revision:data.revision,budget_usd:budget?Number(budget):null})
    setData({...data,revision:saved.revision,active:config,uses,budget_usd:budget?Number(budget):null,legacy_provider:null,
     providers:{...data.providers,[config.provider]:saved.profile}})
    setSecret('');setVisible(false);setPreview(null);setNotice(uses.messages||uses.selection?'Preferências salvas e ativadas.':'Configuração salva. IA desativada.')
   })}}>
    <fieldset disabled={busy}>
     <h2>1. Qual IA você quer usar?</h2>
     <div className="ai-fields">
      <label>Provedor<select value={config.provider} onChange={e=>{
       const provider=e.target.value
       setConfig(data.providers[provider]?.config||defaultConfig(provider));setCatalogue(null);setSecret('')
       setVisible(false);setManual(false);setVerified('');setPreview(null);setNotice('')
      }}>{Object.entries(data.names).map(([id,name])=><option key={id} value={id}>{name}</option>)}</select></label>
      <label>Modelo<select value={manual?'!manual':config.model} onChange={e=>{setManual(e.target.value==='!manual');changeModel(e.target.value==='!manual'?'':e.target.value)}}>
       <option value="">Escolher modelo</option>
       {config.model&&!models.includes(config.model)&&<option value={config.model}>{config.model}</option>}
       {models.map(model=><option key={model} value={model}>{model} ({tiers[billing[model]||'unknown']})</option>)}
       <option value="!manual">Informar modelo</option>
      </select></label>
     </div>
     {manual&&<label>Identificador do modelo<input required maxLength={100} value={config.model} onChange={e=>changeModel(e.target.value)}/></label>}
     {config.provider!=='ollama'&&<label>Chave de API<span className="ai-password">
      <input type={visible?'text':'password'} autoComplete="new-password" spellCheck={false} maxLength={1024} value={secret}
       placeholder={profile?.configured?'Chave já salva':'Cole sua chave de API'} onChange={e=>{setSecret(e.target.value);setVerified('');setCatalogue(null);setNotice('')}}/>
      <button type="button" className="ai-outline" aria-label={visible?'Ocultar chave':'Mostrar chave'} aria-pressed={visible} onClick={()=>setVisible(!visible)}><Icon name="eye" size={18}/></button>
     </span></label>}
     <div className="ai-connection">
      <span className={verified?'ai-connected':'ai-hint'}>{verified?<><Icon name="check" size={17}/> Acesso ao modelo verificado no catálogo</>:profile?.configured?'Chave salva · teste o acesso':'Teste a chave para carregar os modelos'}</span>
      <button type="button" className="ai-outline" disabled={!profile?.configured&&!secret.trim()&&config.provider!=='ollama'} onClick={()=>run(test)}>Testar IA</button>
     </div>
     {config.model&&<small className="ai-hint">{costLabel}</small>}
     <h2 className="ai-tasks-title">2. Em quais tarefas a IA deve atuar?</h2>
     {([
      ['messages','Criar mensagens de ofertas','Sugere uma chamada para o texto da oferta.','whatsapp'],
      ['selection','Encontrar e classificar nichos','Ajuda a avaliar produtos para cada nicho.','offers'],
     ] as const).map(([id,title,text,icon])=><label className="ai-task" key={id}>
      <span className="ai-task-icon"><Icon name={icon} size={23}/></span><span><strong>{title}</strong><small>{text}</small></span>
      <input type="checkbox" role="switch" aria-label={title} checked={uses[id]} onChange={e=>setUses({...uses,[id]:e.target.checked})}/>
     </label>)}
     {(uses.messages||uses.selection)&&config.provider!=='ollama'&&<label className="ai-consent"><input type="checkbox" checked={config.allow_paid} onChange={e=>setConfig({...config,allow_paid:e.target.checked})}/> Autorizo o uso da chave dentro dos limites configurados.</label>}
     <details ref={advanced} className="ai-advanced"><summary>Opções avançadas</summary>
      <div className="ai-fields">
       <label>Orçamento mensal (USD)<input type="number" min=".01" max="10000" step="any" value={budget} onChange={e=>setBudget(e.target.value)}/></label>
       <label>Profundidade da análise<select value={config.mode} onChange={e=>setConfig({...config,mode:e.target.value})}><option>econômico</option><option>inteligente</option><option>aprofundado</option></select></label>
       {fields.map(([id,label,min,max,step])=><label key={id}>{label}<input type="number" min={min} max={max} step={step} required={['requests_month','tokens_run','tokens_month'].includes(id)} value={config[id]??''} onChange={e=>setConfig({...config,[id]:e.target.value===''?null:Number(e.target.value)})}/></label>)}
      </div>
      <small className="ai-hint">Use os valores informados pelo seu provedor. Modelos com possível cobrança exigem orçamento e tarifas.</small>
     </details>
     <button type="button" className="ai-outline ai-preview-button" disabled={!previewReady} onClick={()=>{
      if(window.confirm('Gerar uma prévia fictícia com a configuração salva? Pode consumir cota do provedor.'))void run(async()=>{
       const result=await api<Preview>(root+'/workspace/preview','POST',{authorized:true},AbortSignal.timeout(30000))
       setPreview(result)
      })
     }}><Icon name="eye"/> Gerar prévia de mensagem</button>
     {!previewReady&&<small className="ai-hint">Salve com mensagens ativadas para gerar uma prévia.</small>}
     <button type="submit" className="ai-save" disabled={!config.model}><Icon name="save"/> {activeLabel}</button>
    </fieldset>
    {notice&&<p role="status" className="ai-feedback">{notice}</p>}
   </form>
   <section className="ai-glass ai-preview" aria-labelledby="ai-preview-title">
    <header><span className="ai-preview-check"><Icon name="check" size={18}/></span><div><h2 id="ai-preview-title">Prévia da mensagem</h2><p>{preview?.mode?.startsWith('ai')?'Gerada com o modelo salvo.':preview?'Prévia gerada pelo motor nativo.':'Exemplo fictício de uma oferta.'}</p></div></header>
    <div className="ai-bubble" aria-live="polite">
     {preview?<div className="ai-preview-text">{preview.message.split(/(\*[^*\n]+\*)/g).map((part,index)=>part.startsWith('*')&&part.endsWith('*')?<strong key={index}>{part.slice(1,-1)}</strong>:part)}</div>:
     <><strong>🏠 Sua cozinha merece mais organização!</strong><p>Olha esse escorredor de louças em aço inox. Uma opção prática para o dia a dia!</p>
      <p><strong>💰 A partir de {money(7680)}</strong></p><p><strong>🛒 Confira a oferta</strong><br/><span className="ai-example-link">Link de afiliado ilustrativo</span></p><p>⚠️ Preço sujeito a alterações.</p></>}
     <small>{preview?'Produto de teste':'Demonstração'}</small>
    </div>
    {preview?.mode==='deterministic'&&<p className="ai-hint">{preview.reason}</p>}
   </section>
  </div>:<p role="status">{notice||'Carregando preferências…'}</p>}
 </div>
}
