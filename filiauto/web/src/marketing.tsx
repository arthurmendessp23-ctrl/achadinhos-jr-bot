import {useEffect,useState} from 'react'
import {api,errorMessage,money} from './api'
import {Access} from './access'
import {LegalPage,type PublicPlan} from './commercial'
import {Brand,Icon,Notice} from './ui'
import {DemoOperating as Demo2} from './demo_operating'
import './landing_showcase.css'
import demoArtwork from './assets/landing-oferta-demo.png'
type Catalogue={platform_name:string;description:string;registration_open:boolean;maintenance:boolean;notice:string;contact_email:string;published_plan_ids?:string[];recommended_plan_id:string|null;plans:(PublicPlan&{description?:string;seed?:string})[];faq:{question:string;answer:string}[];social_links:{label:string;url:string}[];legal_notice:string}
const features=[
 ['offers','Ofertas manuais','Cole seus links e escolha quando enviar.'],
 ['scout','Garimpo','Filtre e selecione os produtos que quer indicar.'],
 ['automations','Automação de grupos','Defina o nicho, a frequência e o grupo.'],
 ['studio','Criação de artes','Gere um PNG com a foto e o preço conferido.'],
 ['results','Resultados','Acompanhe vendas e comissões por período.'],
]
const demoProducts=[
 {id:'appliance',name:'Forno elétrico',price:24990}, {id:'headphones',name:'Fone de ouvido',price:7990}, {id:'phone',name:'Smartphone',price:129900},
]
const demoImage=(id:string)=>'/api/v1/public/demo/products/'+id+'/image'
const rolePreviews=[
 <div className="feature-preview feature-stack"><code>https://s.shopee.com.br/exemplo</code><div className="feature-product"><img src={demoImage('beauty')} alt="Cosmético" loading="lazy"/><span>Cosmético<br/><strong>{money(4990)} · Identificado</strong></span></div></div>,
 <div className="feature-preview feature-stack">{demoProducts.slice(1).map(item=><div className="feature-product" key={item.id}><img src={demoImage(item.id)} alt={item.name} loading="lazy"/><span>{item.name}<br/><strong>{money(item.price)}</strong></span></div>)}</div>,
 <div className="feature-preview feature-stack"><span>Grupo Casa e cozinha</span><div className="feature-timing"><strong>Próxima oferta em</strong><b>00:04:30</b></div><small>Intervalo de 5 minutos · 2 ofertas na fila</small></div>,
 <div className="feature-preview feature-art"><img src={demoArtwork} alt="Arte demonstrativa de tênis esportivo gerada pelo Filiauto" loading="lazy"/><div><strong>Vitrine Moderna</strong><p>PNG em formato quadrado</p></div></div>,
 <div className="feature-preview feature-stack"><div className="feature-timing"><span>Comissões confirmadas</span><strong>{money(5640)}</strong></div><svg viewBox="0 0 330 56" preserveAspectRatio="none" role="img" aria-label="Exemplo de evolução de comissões"><path d="M1 51 50 39 98 44 147 22 202 31 252 15 329 4" fill="none" stroke="currentColor" strokeWidth="3" vectorEffect="non-scaling-stroke"/></svg></div>,
]

function LandingFlow(){
 const [step,setStep]=useState(0)
 const [manual,setManual]=useState(false)
 const [seconds,setSeconds]=useState(4)
 const stages=[['Shopee','Produto encontrado','scout'],['Filiauto','Oferta preparada','offers'],['Fila','Na fila do grupo','results'],['Contagem','Horário previsto','automations'],['WhatsApp','Mensagem demonstrativa','whatsapp']]
 useEffect(()=>{
  const motion=matchMedia('(prefers-reduced-motion: reduce)')
  setSeconds(4)
  if(motion.matches||manual)return
  const start=performance.now()
  const timer=window.setInterval(()=>{
    const remaining=Math.max(0,4-Math.floor((performance.now()-start)/1000))
    setSeconds(remaining)
    if(remaining===0)setStep(value=>(value+1)%stages.length)
  },250)
  const stop=()=>setManual(true)
  motion.addEventListener('change',stop)
  return()=>{window.clearInterval(timer);motion.removeEventListener('change',stop)}
 },[step,manual])
 const product=demoProducts[0]
 return <section className="landing-showcase" aria-label="Demonstração de uma oferta">
  <div className="showcase-chrome"><span><Icon name="automations" size={17}/> Fluxo de uma oferta</span><small>Demonstração</small></div>
  <div className="showcase-layout">
   <nav aria-label="Etapas da demonstração" className="showcase-steps">
    {stages.map(([label,description,icon],index)=><button key={label} aria-label={label} aria-pressed={step===index} onClick={()=>{setManual(true);setStep(index)}}>
     <span><Icon name={icon} size={18}/></span><span><strong>{label}</strong><small>{description}</small></span>
    </button>)}
   </nav>
   <div className="showcase-offer">
    <div className="showcase-result" key={step}>
     <img src={demoImage(product.id)} alt={product.name}/>
     <div><small>{stages[step][1]}</small><h2>{product.name}</h2><strong>{money(product.price)}</strong>
      {step===1&&<p>🔥 Olha esse achado da Shopee! Seu link de afiliado acompanha a mensagem.</p>}
      {step===2&&<p>Grupo de demonstração · pronta para o próximo horário</p>}
      {step===3&&<p className="showcase-clock">00:0{seconds}</p>}
      {step===4&&<p className="showcase-message">🔥 Olha esse achado da Shopee!<br/>Por {money(product.price)}<br/>🛒 Compre aqui</p>}
     </div>
    </div>
    <small>Produto e preço ilustrativos</small>
   </div>
  </div>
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
    {!!plan.benefits.length&&<ul>{plan.benefits.map(benefit=><li key={benefit}><Icon name="check" size={16}/>{benefit}</li>)}</ul>}
    {data.registration_open&&price!=null&&<a className="secondary inline" href={'/cadastro?plano='+encodeURIComponent(plan.id)+'&periodo='+(!isFree&&annual?'annual':'monthly')}>Escolher {isFree?'Gratuito':'Pro'}</a>}
   </article>
  })}</div>:<p>O administrador ainda não publicou os planos.</p>}
 </section>
}

export function PublicSite2(){const [data,setData]=useState<Catalogue|null>(null),[error,setError]=useState(''),[annual,setAnnual]=useState(false),[signedIn,setSignedIn]=useState<boolean|null>(null);const path=location.pathname;const invite=new URLSearchParams(location.search).get('invite');const panel=invite?'/app?invite='+encodeURIComponent(invite):'/app';useEffect(()=>{let active=true;api('/me').then(()=>{if(active){setSignedIn(true);if(path==='/entrar'||path==='/cadastro')location.replace(panel)}}).catch(()=>{if(active)setSignedIn(false)});return()=>{active=false}},[path,panel]);const legal=path==='/termos'||path==='/privacidade';useEffect(()=>{api<Catalogue>('/public/commercial').then(setData).catch(e=>setError(errorMessage(e)))},[]);useEffect(()=>{document.title='Filiauto 2.0 — da descoberta à sua vitrine';if(data&&path==='/planos')document.getElementById('planos')?.scrollIntoView()},[data,path]);useEffect(()=>{if(!data)return;const observer=new IntersectionObserver(entries=>entries.forEach(e=>{if(e.isIntersecting){e.target.classList.add('revealed');observer.unobserve(e.target)}}),{threshold:.08});document.querySelectorAll('.reveal').forEach(e=>observer.observe(e));return()=>observer.disconnect()},[data]);const known=['/','/planos','/demo','/entrar','/cadastro','/termos','/privacidade','/manutencao'].includes(path)
return <div className="marketing-v2 landing-premium"><a className="skip-link" href="#public-main">Pular para conteúdo</a><header className="landing-header"><Brand/><nav aria-label="Site público">{signedIn===true?<a href={panel}>Minha operação</a>:signedIn===false?<><a href="/entrar">Entrar</a><a href="/cadastro" className="landing-signup">Cadastrar</a></>:null}</nav></header><main id="public-main">
{error?<section className="public-section"><h1>Precisamos de um instante.</h1><p role="alert">{error}</p><button className="primary" onClick={()=>location.reload()}>Tentar novamente</button></section>:!known?<section className="public-section"><p className="eyebrow">404</p><h1>Esse caminho ainda não existe.</h1><p>Volte para a sua operação ou conheça o Filiauto.</p><a href="/" className="primary inline">Ir para o início</a></section>:!data?<section className="public-section" role="status"><div className="skeleton" style={{height:250}}/>Preparando sua experiência…</section>:legal?<LegalPage privacy={path==='/privacidade'}/>:path==='/manutencao'||data.maintenance&&path!=='/entrar'?<section className="public-section"><p className="eyebrow">ESTAMOS PREPARANDO O PRÓXIMO PASSO</p><h1>Uma pausa para cuidar da sua experiência.</h1><p>{data.notice}</p><a href="/entrar" className="primary inline">Acessar minha conta</a></section>:['/entrar','/cadastro'].includes(path)?signedIn!==false?<p role="status">Verificando sessão…</p>:<><Notice>Sandbox protegido · sem cobranças reais</Notice>{path==='/cadastro'&&!data.registration_open?<section className="public-section"><h1>Novos cadastros estão pausados.</h1><a href="/entrar">Entrar na conta existente</a></section>:<Access initialMode={path==='/cadastro'?'register':'login'} registrationOpen={data.registration_open} plans={data.plans} onLogin={async()=>{const invite=new URLSearchParams(location.search).get('invite');location.assign(invite?'/app?invite='+encodeURIComponent(invite):'/app')}}/>}</>:path==='/demo'?<Demo2/>:<>
<section className="landing-hero landing-showcase-hero"><div className="landing-glow" aria-hidden="true"/><h1>Filiauto, a melhor plataforma para afiliados</h1><p>Encontre produtos, prepare suas ofertas e automatize seus grupos em um só lugar.</p><a href="/demo" className="landing-cta">Experimentar o Filiauto <Icon name="arrow" size={19}/></a><LandingFlow/></section>
<section className="landing-features" id="funcionalidades"><div className="landing-section-title"><h2>Da descoberta à divulgação</h2><p>Prévia com produtos e valores ilustrativos.</p></div><div className="showcase-features">{features.map(([icon,title,text],index)=><article key={title}>
 <Icon name={icon}/><h3>{title}</h3><p>{text}</p>
 {rolePreviews[index]}
</article>)}</div></section>
<LandingPlans data={data} annual={annual} setAnnual={setAnnual}/>
</>}</main><footer className="landing-footer"><Brand/><nav aria-label="Informações"><a href="/termos">Termos</a><a href="/privacidade">Privacidade</a>{data?.contact_email&&<a href={'mailto:'+data.contact_email}>Contato</a>}</nav></footer></div>}
