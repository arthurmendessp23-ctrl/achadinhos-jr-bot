import {useState,type FormEvent} from 'react'
import {api,errorMessage,money} from './api'
import {WhatsAppText} from './message_preferences'

type Style={id:string;name:string}
type Variation={message:string;title:string;applied:boolean}
type Preview={
 product:{name:string;price_cents:number;quantity:number|null;manual_quantity:number|null;unit_cents:number|null;unit:string;
  price_scope:string;variant_confirmed:boolean;source:string;photo:string|null;url:string;specs:string[];unit_approximate?:boolean}|null
 variants?:Record<string,Variation>
 reason?:string
 ai?:{provider:string;model?:string;at:string;input_tokens?:number;output_tokens?:number;elapsed_ms?:number}
}

export function ProductMessagePreview({root,style,styles,choose,save,canUseModel}:{
 root:string;style:string;styles:Style[];choose:(id:string)=>void;save:(id:string)=>Promise<void>;canUseModel:boolean
}){
 const [url,setUrl]=useState(''),[useModel,setUseModel]=useState(false),[manual,setManual]=useState(false)
 const [name,setName]=useState(''),[price,setPrice]=useState(''),[quantity,setQuantity]=useState('')
 const [data,setData]=useState<Preview|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState('')
 const [compare,setCompare]=useState(false)
 async function generate(event:FormEvent){
  event.preventDefault()
  if(!url.trim()||busy)return
  const authorized=useModel&&canUseModel&&!manual
  if(authorized&&!window.confirm('Autorizar uma geração com o modelo salvo? A chamada pode consumir a cota ou o orçamento da operação.'))return
  setBusy(true);setError('');setData(null);setCompare(false)
  try{
   setData(await api<Preview>(root+'/ai-center/workspace/product-preview','POST',{
    url:url.trim(),style:style||'auto',use_ai:authorized,compare:true,manual_only:manual,
    manual_name:name,manual_price_cents:price?Math.round(Number(price)*100):null,manual_quantity:quantity?Number(quantity):null,
   },AbortSignal.timeout(65000)))
  }catch(error){setError(errorMessage(error))}
  finally{setBusy(false)}
 }
 const product=data?.product
 const current=data?.variants?.[style]||Object.values(data?.variants||{})[0]
 function engine(item:Variation){
  return item.applied&&data?.ai?.model?'Gerado com IA — '+data.ai.provider.toUpperCase()+' / '+data.ai.model:'Gerado pelo motor nativo — sem IA'
 }
 return <section className="ai-glass product-message-preview" aria-labelledby="product-preview-heading">
  <h2 id="product-preview-heading">Teste sua mensagem com um produto real</h2>
  <p>Cole um link da Shopee e veja como sua oferta ficará.</p>
  <form onSubmit={generate}>
   <label>Link do produto<input type="url" required value={url} maxLength={2000} disabled={busy}
    placeholder="Cole o link da Shopee aqui..." onChange={event=>{setUrl(event.target.value);setData(null);setError('')}}/></label>
   {canUseModel&&<label className="check"><input type="checkbox" checked={useModel} disabled={busy||manual}
    onChange={event=>setUseModel(event.target.checked)}/> Usar o modelo salvo</label>}
   <details><summary>Preencher dados manualmente</summary>
    <label>Nome do produto<input value={name} onChange={event=>setName(event.target.value)} maxLength={300}/></label>
    <label>Preço informado (R$)<input type="number" step=".01" min=".01" max="1000000" value={price} onChange={event=>setPrice(event.target.value)}/></label>
    <label>Quantidade informada<input type="number" min="1" max="10000" value={quantity} onChange={event=>setQuantity(event.target.value)}/></label>
    <label className="check"><input type="checkbox" checked={manual} onChange={event=>setManual(event.target.checked)}/> Usar somente os dados informados</label>
   </details>
   <div className="row-actions"><button className="primary" disabled={busy}>{busy?'Gerando prévia…':'Gerar prévia'}</button>
    <button className="secondary" type="button" disabled={busy||!product} onClick={()=>setCompare(value=>!value)}>Comparar estilos</button></div>
  </form>
  {error&&<p className="feedback" role="alert">{error}</p>}
  {data?.reason&&<p role="status">{data.reason}</p>}
  {product&&current&&<>
   <div className="ai-bubble">
    {product.photo?<img className="ai-example-photo" src={product.photo} alt={product.name}/>:<p>Fotografia indisponível.</p>}
    <small>{engine(current)} · Prévia local</small>
    <WhatsAppText message={current.message}/>
   </div>
   <dl className="offer-preview-facts">
    <div><dt>Nome original</dt><dd>{product.name}</dd></div>
    <div><dt>Nome apresentado</dt><dd>{current.title}</dd></div>
    <div><dt>Preço</dt><dd>{product.price_scope==='range_min'?'A partir de ':''}{money(product.price_cents)}
     {product.source==='preview_manual'?' · informado manualmente':' · catálogo Shopee'}</dd></div>
    <div><dt>Quantidade</dt><dd>{product.quantity||product.manual_quantity||'Não identificada'}
     {(product.manual_quantity||product.source==='preview_manual'&&product.quantity)?' · informada manualmente':product.quantity?' · título do anúncio':''}</dd></div>
    <div><dt>Preço por unidade</dt><dd>{product.unit_cents==null?'Dados insuficientes':(product.unit_approximate?'Aprox. ':'')+money(product.unit_cents)+' por '+product.unit}</dd></div>
    <div><dt>Variante</dt><dd>{product.variant_confirmed?'Identificada':'Não identificada pela API'}</dd></div>
    <div><dt>Estilo escolhido</dt><dd>{styles.find(item=>item.id===style)?.name||style}</dd></div>
    {product.specs.length>0&&<div><dt>Características do título</dt><dd>{product.specs.join(' · ')}</dd></div>}
   </dl>
   {data?.ai&&<small>{new Date(data.ai.at).toLocaleString('pt-BR')}
    {data.ai.input_tokens!=null&&data.ai.output_tokens!=null?' · '+(data.ai.input_tokens+data.ai.output_tokens)+' tokens':''}
    {data.ai.elapsed_ms!=null?' · '+data.ai.elapsed_ms+' ms':''}</small>}
   {compare&&<div className="offer-preview-styles">{styles.filter(item=>item.id!=='auto').map(item=>{
    const result=data?.variants?.[item.id]
    return result&&<details key={item.id}><summary>{item.name}</summary>
     <WhatsAppText message={result.message}/><small>{engine(result)}</small>
     <button type="button" className="secondary" onClick={()=>{choose(item.id);void save(item.id)}}>Salvar como meu estilo</button>
    </details>
   })}</div>}
  </>}
 </section>
}

type Step={id:string;status:string;text:string}
export function AutomationPreflight({root,group}:{root:string;group:string}){
 const [url,setUrl]=useState(''),[steps,setSteps]=useState<Step[]>([]),[message,setMessage]=useState('')
 const [busy,setBusy]=useState(false),[error,setError]=useState('')
 async function run(event:FormEvent){
  event.preventDefault();setBusy(true);setSteps([]);setMessage('');setError('')
  try{
   const value=await api<{steps:Step[];message:string|null}>(root+'/group-automations/'+group+'/preflight','POST',
    {url:url.trim()},AbortSignal.timeout(55000))
   setSteps(value.steps);setMessage(value.message||'')
  }catch(error){setError(errorMessage(error))}
  finally{setBusy(false)}
 }
 return <details className="automation-preflight">
  <summary>Testar antes de ativar</summary>
  <p>Teste as regras do grupo com um link da Shopee e transporte simulado.</p>
  <form onSubmit={run}><label>Link da Shopee<input type="url" required maxLength={2000} value={url} onChange={event=>setUrl(event.target.value)}/></label>
   <button className="secondary" disabled={busy}>{busy?'Validando…':'Executar teste'}</button></form>
  {error&&<p role="alert">{error}</p>}
  {steps.length>0&&<ol aria-label="Etapas do teste">{steps.map(item=><li key={item.id} data-result={item.status}>
   <strong>{item.status==='done'?'Concluído':item.status==='failed'?'Falhou':'Não executado'}</strong> · {item.text}
  </li>)}</ol>}
  {message&&<WhatsAppText message={message}/>}
 </details>
}
