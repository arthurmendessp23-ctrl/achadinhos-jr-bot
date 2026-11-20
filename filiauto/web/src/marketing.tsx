import {useEffect,useState} from 'react'
import {api,errorMessage,money} from './api'
import {Access} from './access'
import {LegalPage,type PublicPlan} from './commercial'
import {Brand,Icon,Notice} from './ui'
import {DemoOperating as Demo2} from './demo_operating'
type Catalogue={platform_name:string;description:string;registration_open:boolean;maintenance:boolean;notice:string;contact_email:string;published_plan_ids?:string[];recommended_plan_id:string|null;plans:(PublicPlan&{description?:string;seed?:string})[];faq:{question:string;answer:string}[];social_links:{label:string;url:string}[];legal_notice:string}
const features=[
 ['offers','Ofertas manuais','Cole seus links e escolha quando enviar.'],
 ['scout','Garimpo','Filtre e selecione os produtos que quer indicar.'],
 ['automations','Automação de grupos','Defina o nicho, a frequência e o grupo.'],
 ['studio','Criação de artes','Gere um PNG com a foto e o preço conferido.'],
 ['results','Resultados','Acompanhe vendas e comissões da sua operação.'],
]
const demoProducts=[
 {id:'appliance',name:'Air Fryer Digital',price:24990}, {id:'headphones',name:'Fone Bluetooth',price:3990}, {id:'phone',name:'Smartphone',price:79990},
]
const demoImage=(id:string)=>'/api/v1/public/demo/products/'+id+'/image'

function LandingFlow(){
 const [step,setStep]=useState(0)
 useEffect(()=>{
  const motion=matchMedia('(prefers-reduced-motion: reduce)')
  let timer:ReturnType<typeof setInterval>|undefined
  const schedule=()=>{clearInterval(timer);if(!motion.matches)timer=setInterval(()=>setStep(value=>(value+1)%3),4200)}
  schedule();motion.addEventListener('change',schedule)
  return()=>{clearInterval(timer);motion.removeEventListener('change',schedule)}
 },[])
 const product=demoProducts[step]
 return <section className="landing-flow" aria-label="Demonstração de uma oferta">
  <div className="landing-flow-labels" aria-label="Etapas da demonstração">{['Shopee','Filiauto','WhatsApp'].map((label,index)=><button key={label} aria-pressed={step===index} onClick={()=>setStep(index)}><Icon name={['offers','automations','whatsapp'][index]} size={17}/>{label}</button>)}</div>
  <div className="landing-demo-grid">
   <article className="landing-demo-card"><small>Garimpo</small><img src={demoImage(product.id)} alt={product.name}/><strong>{product.name}</strong><span>{money(product.price)}</span></article>
   <article className="landing-demo-card landing-preparing"><small>Mensagem preparada</small><div><Icon name="automations" size={22}/><p>🔥 Olha esse achado da Shopee!</p><strong>{product.name}</strong><p>Por {money(product.price)}</p><span className="landing-demo-link">Seu link de afiliado</span></div></article>
   <article className="landing-demo-card landing-chat"><small>Grupo de ofertas · prévia</small><div><img src={demoImage(product.id)} alt={product.name}/><strong>{product.name}</strong><span>Por {money(product.price)}</span></div></article>
  </div>
  <p className="landing-demo-note">Demonstração com produtos e preços fictícios</p>
 </section>
}

function LandingPlans({data,annual,setAnnual}:{data:Catalogue;annual:boolean;setAnnual:(value:boolean)=>void}){
 const free=data.plans.find(plan=>plan.access_type==='free')
 const pro=data.plans.find(plan=>plan.access_type!=='free'&&plan.name.toLowerCase().includes('pro'))
 const plans=[free,pro].filter((plan):plan is Catalogue['plans'][number]=>!!plan)
 return <section className="landing-plans" id="planos"><div className="landing-section-title"><h2>Seu próximo passo</h2><p>Escolha como quer trabalhar.</p></div>
  {pro&&<div className="period-toggle" role="group" aria-label="Período dos planos"><button aria-pressed={!annual} onClick={()=>setAnnual(false)}>Mensal</button><button aria-pressed={annual} onClick={()=>setAnnual(true)}>Anual</button></div>}
  {plans.length?<div className="pricing-grid">{plans.map(plan=>{
   const isFree=plan.access_type==='free'
   const price=isFree?0:annual?plan.annual_cents:plan.monthly_cents
   return <article className={'pricing-card '+(isFree?'':'recommended')} key={plan.id}><h3>{isFree?'Gratuito':'Filiauto Pro'}</h3><div className="plan-price">{price==null?'Em definição':money(price)}{!isFree&&price!=null&&<small> / {annual?'ano':'mês'}</small>}</div>
    <p>{isFree?'Gratuito permanente':annual?'Conforme configuração do administrador':'Preço mensal provisório'}</p>
    {!isFree&&!!plan.trial_days&&<strong>{plan.trial_days} dias de teste</strong>}
    <ul><li>{isFree?'Ofertas manuais':'Garimpo e envio automático'}</li><li>{isFree?'Garimpo e criação de artes':'Automação por grupo'}</li></ul>
    {data.registration_open&&price!=null&&<a className="secondary inline" href={'/cadastro?plano='+encodeURIComponent(plan.id)+'&periodo='+(!isFree&&annual?'annual':'monthly')}>Escolher {isFree?'Gratuito':'Pro'}</a>}
   </article>
  })}</div>:<p>O administrador ainda não publicou os planos.</p>}
 </section>
}

export function PublicSite2(){const [data,setData]=useState<Catalogue|null>(null),[error,setError]=useState(''),[annual,setAnnual]=useState(false),[signedIn,setSignedIn]=useState<boolean|null>(null);const path=location.pathname;const invite=new URLSearchParams(location.search).get('invite');const panel=invite?'/app?invite='+encodeURIComponent(invite):'/app';useEffect(()=>{let active=true;api('/me').then(()=>{if(active){setSignedIn(true);if(path==='/entrar'||path==='/cadastro')location.replace(panel)}}).catch(()=>{if(active)setSignedIn(false)});return()=>{active=false}},[path,panel]);const legal=path==='/termos'||path==='/privacidade';useEffect(()=>{api<Catalogue>('/public/commercial').then(setData).catch(e=>setError(errorMessage(e)))},[]);useEffect(()=>{document.title='Filiauto 2.0 — da descoberta à sua vitrine';if(data&&path==='/planos')document.getElementById('planos')?.scrollIntoView()},[data,path]);useEffect(()=>{if(!data)return;const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('revealed');observer.unobserve(e.target)}}),{threshold:.08});document.querySelectorAll('.reveal').forEach(e=>observer.observe(e));return()=>observer.disconnect()},[data]);const known=['/','/planos','/demo','/entrar','/cadastro','/termos','/privacidade','/manutencao'].includes(path)
return <div className="marketing-v2 landing-premium"><a className="skip-link" href="#public-main">Pular para conteúdo</a><header className="landing-header"><Brand/><nav aria-label="Site público">{signedIn===true?<a href={panel}>Minha operação</a>:signedIn===false?<><a href="/entrar">Entrar</a><a href="/cadastro" className="landing-signup">Cadastrar</a></>:null}</nav></header><main id="public-main">
{error?<section className="public-section"><h1>Precisamos de um instante.</h1><p role="alert">{error}</p><button className="primary" onClick={()=>location.reload()}>Tentar novamente</button></section>:!known?<section className="public-section"><p className="eyebrow">404</p><h1>Esse caminho ainda não existe.</h1><p>Volte para a sua operação ou conheça o Filiauto.</p><a href="/" className="primary inline">Ir para o início</a></section>:!data?<section className="public-section" role="status"><div className="skeleton" style={{height:250}}/>Preparando sua experiência…</section>:legal?<LegalPage privacy={path==='/privacidade'}/>:path==='/manutencao'||data.maintenance&&path!=='/entrar'?<section className="public-section"><p className="eyebrow">ESTAMOS PREPARANDO O PRÓXIMO PASSO</p><h1>Uma pausa para cuidar da sua experiência.</h1><p>{data.notice}</p><a href="/entrar" className="primary inline">Acessar minha conta</a></section>:['/entrar','/cadastro'].includes(path)?signedIn!==false?<p role="status">Verificando sessão…</p>:<><Notice>Sandbox protegido · sem cobranças reais</Notice>{path==='/cadastro'&&!data.registration_open?<section className="public-section"><h1>Novos cadastros estão pausados.</h1><a href="/entrar">Entrar na conta existente</a></section>:<Access initialMode={path==='/cadastro'?'register':'login'} registrationOpen={data.registration_open} plans={data.plans} onLogin={async()=>{const invite=new URLSearchParams(location.search).get('invite');location.assign(invite?'/app?invite='+encodeURIComponent(invite):'/app')}}/>}</>:path==='/demo'?<Demo2/>:<>
<section className="landing-hero"><div className="landing-glow" aria-hidden="true"/><span className="landing-kicker">Automação para afiliados</span><h1>Filiauto, a melhor plataforma para afiliados</h1><p>Encontre produtos, prepare suas ofertas e organize os envios em um só lugar.</p><a href="/demo" className="landing-cta">Experimentar o Filiauto <Icon name="arrow" size={19}/></a></section>
<LandingFlow/>
<section className="landing-features" id="funcionalidades"><div className="landing-section-title"><h2>Da descoberta à divulgação</h2><p>Escolha os produtos ou deixe a automação buscar por você.</p></div><div className="landing-feature-grid">{features.map(([icon,title,text])=><article key={title}><span><Icon name={icon}/></span><h3>{title}</h3><p>{text}</p></article>)}</div></section>
<LandingPlans data={data} annual={annual} setAnnual={setAnnual}/>
</>}</main><footer className="landing-footer"><Brand/><nav aria-label="Informações"><a href="/termos">Termos</a><a href="/privacidade">Privacidade</a>{data?.contact_email&&<a href={'mailto:'+data.contact_email}>Contato</a>}</nav></footer></div>}
