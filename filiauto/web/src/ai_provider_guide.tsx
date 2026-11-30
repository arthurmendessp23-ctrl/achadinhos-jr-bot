import {useRef,useState} from 'react'
import {Icon} from './ui'

type Guide = {about:string; console?:string; docs?:string; costs?:string; account:string; create:string; limits:string}
const guides:Record<string,Guide>={
 groq:{
  about:'O GroqCloud oferece modelos de texto pela API.',
  console:'https://console.groq.com/keys',docs:'https://console.groq.com/docs/quickstart',costs:'https://console.groq.com/docs/rate-limits',
  account:'Entre no GroqCloud com uma conta elegível. Selecione o projeto. A criação de chaves exige que você seja proprietário da equipe ou tenha acesso de desenvolvedor.',
  create:'Em API Keys, escolha Create API Key. Dê um nome à chave, como Filiauto, e copie o valor exibido.',
  limits:'Confira os limites do modelo e as permissões do projeto. A cota disponível e a cobrança dependem do plano da sua conta.',
 },
 gemini:{
  about:'A Gemini API é configurada pelo Google AI Studio.',
  console:'https://aistudio.google.com/apikey',docs:'https://aistudio.google.com/docs/get-started',
  account:'Entre no Google AI Studio com uma conta elegível e aceite os termos. Escolha um projeto disponível ou use o projeto criado no primeiro acesso, quando oferecido.',
  create:'Abra API keys. Copie a chave do projeto ou escolha Create API key para gerar uma chave dedicada ao Filiauto.',
  limits:'Confira a cota no AI Studio para seu projeto e modelo. Os modelos e limites variam por região e plano. O uso pago exige configurar o faturamento do projeto.',
 },
 openai:{
  about:'A plataforma de API da OpenAI oferece modelos de texto com cobrança por uso.',
  console:'https://platform.openai.com/api-keys',docs:'https://developers.openai.com/api/docs/quickstart',
  account:'Entre na plataforma de API com uma conta elegível e selecione a organização e o projeto autorizados.',
  create:'Em API keys, crie uma nova chave secreta para o projeto. Copie o valor quando aparecer e conceda somente as permissões necessárias.',
  limits:'Confira uso, limites do projeto e faturamento na plataforma de API. Uma assinatura do ChatGPT é cobrada separadamente.',
 },
 anthropic:{
  about:'A Claude API disponibiliza os modelos Claude pela plataforma de desenvolvedores.',
  console:'https://platform.claude.com/',docs:'https://platform.claude.com/docs/en/get-api-key',
  account:'Entre na Claude Console com uma conta elegível e escolha a organização e o espaço de trabalho autorizados.',
  create:'Abra a área de chaves de API no Console. Crie uma chave para o espaço de trabalho e copie o valor exibido.',
  limits:'Consulte o faturamento, os créditos e os limites da organização no Console antes da geração.',
 },
 openrouter:{
  about:'O OpenRouter reúne modelos de vários fornecedores em uma API.',
  console:'https://openrouter.ai/workspaces/default/keys',docs:'https://openrouter.ai/developers',costs:'https://openrouter.ai/pricing',
  account:'Entre em uma conta elegível e selecione o espaço de trabalho que usará o Filiauto.',
  create:'Na área de chaves do espaço de trabalho, crie uma chave com nome próprio e, para uso pago autorizado, configure o limite de créditos. Copie o segredo imediatamente.',
  limits:'Identificadores com sufixo :free ainda têm limites de uso. Confira a disponibilidade do modelo e, para rotas pagas, os preços e créditos.',
 },
 deepseek:{
  about:'A DeepSeek oferece modelos de texto pela plataforma de API.',
  console:'https://platform.deepseek.com/api_keys',docs:'https://api-docs.deepseek.com/',
  account:'Entre na plataforma de API com uma conta elegível e confirme que ela tem acesso ao serviço.',
  create:'Abra API Keys na plataforma, crie uma chave dedicada e copie o valor exibido.',
  limits:'Consulte Models & Pricing e Rate Limit & Isolation na documentação. Confira o saldo da conta antes de testar a geração.',
 },
 mistral:{
  about:'O Mistral Studio gerencia os acessos aos modelos Mistral.',
  console:'https://console.mistral.ai/',docs:'https://docs.mistral.ai/getting-started/quickstarts/studio/activate-and-generate-api-key',
  account:'Entre no Studio com uma conta elegível em um plano com acesso à API. Selecione o workspace e confira os requisitos de faturamento.',
  create:'Abra API Keys, escolha New key, informe um nome, a validade e o menor acesso a conectores. Copie a chave antes de fechar o diálogo.',
  limits:'Confira no Studio o faturamento e os limites do workspace. Alguns planos exigem método de pagamento.',
 },
 xai:{
  about:'A API da xAI disponibiliza modelos Grok.',
  console:'https://console.x.ai/home',docs:'https://docs.x.ai/developers/quickstart',
  account:'Entre no console de API com uma conta elegível e escolha a equipe autorizada.',
  create:'Abra a área de chaves de API da equipe, crie uma chave para o Filiauto e copie o valor exibido. Restrinja o acesso se a equipe oferecer essa opção.',
  limits:'Veja uso, créditos e faturamento pelo console da equipe. Consulte também Pricing e Rate Limits na documentação.',
 },
 ollama:{
  about:'Ollama executa um modelo no computador que hospeda a integração.',
  console:'https://ollama.com/download',docs:'https://docs.ollama.com/quickstart',
  account:'Instale e inicie o Ollama no computador que executa o ambiente do Filiauto. A configuração local dispensa conta de nuvem.',
  create:'Escolha um modelo local no Ollama. Se a instalação for administrada, peça ao responsável para habilitar a integração local e confirmar que o serviço do Filiauto alcança o Ollama.',
  limits:'A capacidade depende de memória e processamento do computador. Modelos de nuvem ficam fora desta integração.',
 },
 compatible:{
  about:'Usa o serviço compatível com a API OpenAI configurado pelo administrador do Filiauto.',
  account:'Confirme com o administrador qual serviço está associado ao endpoint e consulte a documentação oficial desse serviço.',
  create:'Na área de API do fornecedor indicado, obtenha uma chave da conta autorizada. Copie a chave e cole apenas no campo seguro do Filiauto.',
  limits:'Tarifas, limites e requisitos de conta dependem do fornecedor. Confirme as condições com ele antes de autorizar a geração.',
 },
}

export function AIProviderGuide({provider,name,onReady}:{provider:string;name:string;onReady:()=>void}){
 const guide=guides[provider]
 const dialog=useRef<HTMLDialogElement>(null)
 const [step,setStep]=useState(0)
 if(!guide)return null
 const local=provider==='ollama'
 const steps=[
  [local?'Instale o Ollama':'Acesse sua conta',guide.account],
  [local?'Prepare um modelo local':'Crie e copie sua chave',guide.create],
  ['Configure o Filiauto',`${local?'Selecione Ollama local.':'Cole a chave no campo seguro.'} Use Testar IA para consultar o catálogo. Escolha um modelo de texto compatível e habilite as tarefas desejadas.`],
  ['Confira limites e custos',guide.limits],
  ['Valide a geração',`Use Analisar minha operação para verificar o catálogo e autorize Testar funcionamento completo. Depois, use Salvar e ativar. ${local?'Mantenha o serviço local acessível só no ambiente autorizado.':'Guarde a chave em local seguro. Em caso de exposição, revogue-a no fornecedor e substitua no Filiauto.'}`],
 ]
 return <>
  <button className="ai-outline" type="button" onClick={()=>{setStep(0);dialog.current?.showModal()}}>{local?'Como configurar Ollama?':'Como conseguir minha chave API?'}</button>
  <dialog ref={dialog} className="ai-help ai-guide" aria-labelledby="ai-guide-title">
   <header className="section-heading"><h2 id="ai-guide-title"><Icon name="help"/> {name}</h2>
    <button className="ai-outline" type="button" onClick={()=>dialog.current?.close()}>Fechar</button></header>
   <p>{guide.about}</p>
   <small>Etapa {step+1} de {steps.length}</small>
   <progress aria-label="Progresso do tutorial" value={step+1} max={steps.length}/>
   <div aria-live="polite"><h3>{steps[step][0]}</h3><p>{steps[step][1]}</p></div>
   <div className="row-actions">
    {guide.console&&<a href={guide.console} target="_blank" rel="noopener noreferrer">Abrir {name}</a>}
    {guide.docs&&<a href={guide.docs} target="_blank" rel="noopener noreferrer">Documentação oficial</a>}
    {guide.costs&&step===3&&<a href={guide.costs} target="_blank" rel="noopener noreferrer">Consultar condições</a>}
   </div>
   {guide.docs&&<small>Documentação consultada em 29/11/2026.</small>}
   <footer className="row-actions">
    <button type="button" className="ai-outline" disabled={step===0} onClick={()=>setStep(step-1)}>Voltar</button>
    <button type="button" className="ai-outline" disabled={step===steps.length-1} onClick={()=>setStep(step+1)}>Próximo</button>
    <button type="button" className="primary" onClick={()=>{dialog.current?.close();onReady()}}>{local?'Já configurei':'Já tenho minha chave'}</button>
   </footer>
  </dialog>
 </>
}
