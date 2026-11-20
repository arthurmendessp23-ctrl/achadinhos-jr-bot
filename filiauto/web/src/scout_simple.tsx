import {ScoutFilters,emptyScoutCriteria,scoutPayload} from './scout_filters'
import {useEffect,useState} from 'react'
import {api,errorMessage,money,type Workspace,type Offer} from './api'
import {ProductPhoto} from './ui'
type Candidate={id:string;name:string;price_cents:number;image_url?:string|null;commission_cents?:number|null;discount_percent:number|null;url:string}
export function ScoutPanel({workspace,onEdit,onArt}:{workspace:Workspace;onEdit:(offer:Offer)=>void;onArt:(offer:Offer)=>void}){
 const root='/workspaces/'+workspace.tenant_id,[criteria,setCriteria]=useState(emptyScoutCriteria),[keyword,setKeyword]=useState(''),[items,setItems]=useState<Candidate[]>([]),[next,setNext]=useState<number|null>(null),[busy,setBusy]=useState(false),[notice,setNotice]=useState('')
 async function search(page=1){setBusy(true);setNotice('');try{const p=await api<{items:Candidate[];next:{page:number}|null}>(root+'/scout/discover','POST',{...scoutPayload(criteria),keyword,page});setItems(p.items);setNext(p.next?.page||null);if(!p.items.length)setNotice('Nenhum produto retornado para estes critérios. Ajuste o nicho ou palavra-chave.')}catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}}
 async function prepare(id:string){setBusy(true);setNotice('');try{
  const p=await api<{results:{offer_id?:string;detail?:string}[]}>(root+'/scout/approve','POST',{ids:[id]})
  const oid=p.results[0]?.offer_id
  if(!oid){setNotice(p.results[0]?.detail||'Não foi possível preparar este produto.');return}
  await api(root+'/links/from-offer','POST',{offer_id:oid})
  setNotice('Produto adicionado às Ofertas manuais.')
 }catch(e){setNotice(errorMessage(e))}finally{setBusy(false)}}

 return <div className="reference-scout"><section className="panel"><h2>Pesquisar produtos</h2><form onSubmit={e=>{e.preventDefault();search()}}><div className="form-grid"><label>Produto ou palavra-chave<input maxLength={120} placeholder="O que você procura?" value={keyword} onChange={e=>setKeyword(e.target.value)}/></label></div><ScoutFilters value={criteria} change={setCriteria}/><button className="primary" disabled={busy||workspace.role!=='owner'}>Encontrar ofertas</button></form><details><summary>Sobre as fontes</summary><p className="hint">Promoções dedicadas aguardam comprovação do contrato da API; descontos só aparecem quando informados pela fonte. O ranking da página equilibra nicho, vendas e comissão, sem promessa de conversão.</p></details></section>{notice&&<p className="feedback" role="status">{notice} {notice.startsWith('Produto adicionado')&&<a href="/app?area=offers">Abrir Ofertas manuais</a>}</p>}<div className="scout-results">{items.map(item=><article className="scout-result" key={item.id}><ProductPhoto src={item.image_url?'/api/v1'+root+'/scout/candidates/'+item.id+'/image':null} name={item.name}/><h3>{item.name}</h3><strong className="scout-price">{money(item.price_cents)}</strong>{item.discount_percent!=null&&item.discount_percent>0&&<span className="tag">{item.discount_percent}% informado pela API</span>}{item.commission_cents!=null&&<small>Comissão estimada: {money(item.commission_cents)}</small>}<div className="row-actions"><button className="primary" disabled={busy||workspace.role!=='owner'} onClick={()=>prepare(item.id)}>Adicionar às ofertas manuais</button></div></article>)}</div>{next&&<button className="secondary" disabled={busy} onClick={()=>search(next)}>Mais produtos</button>}</div>
}
