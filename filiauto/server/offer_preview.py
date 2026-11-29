"""Read-only offer preparation and an isolated simulation using the production renderer."""
from base64 import b64encode
from datetime import timedelta

from fastapi import Depends
from pydantic import Field

from . import message_styles, models, shopee
from .lookup_errors import LookupError
from .repository import AccessDenied, now


class Preview(models.Command):
    url: str = Field(min_length=1,max_length=2000)
    style: message_styles.Style = 'auto'
    use_ai: bool = False
    compare: bool = False
    manual_only: bool = False
    manual_name: str = Field('',max_length=300)
    manual_price_cents: int | None = Field(None,gt=0,le=100_000_000)
    manual_quantity: int | None = Field(None,gt=0,le=10_000)


def read_offer(op,uid,tid,data):
    from .short_links import validate
    validate(data.url)
    error=None
    offer=None
    if not data.manual_only:
        try:
            offer=op.lookup(uid,tid,data.url,preview=True)
        except shopee.RequestWait as wait:
            error='A Shopee pediu uma pausa nas consultas.' if wait.code=='shopee_rate' else 'A consulta aguarda capacidade da Shopee.'
        except (LookupError,shopee.ProductNotReturned) as failure:
            error=str(failure)
    if not offer and data.manual_name.strip() and data.manual_price_cents:
        from .affiliate_links import AffiliateLinks
        offer=AffiliateLinks(op.platform,tid).offer(uid,{'name':data.manual_name.strip(),'price_cents':data.manual_price_cents,
               'price_scope':'single','source':'preview_manual','url':data.url})
    if offer and data.manual_quantity:
        if not message_styles.commercial_facts(offer)['quantity']:
            offer['manual_quantity']=data.manual_quantity
    return offer,error


def install(app,current_session):
    base='/api/v1/workspaces/{tid}'

    @app.post(base+'/ai-center/workspace/product-preview')
    def preview(tid:str,data:Preview,session=Depends(current_session)):
        from .ai import AI
        from .operational_logs import record, safe_model
        op=app.state.operations
        p=op.platform
        uid=session['uid']
        p.require(uid,tid,'ai',owner=True,write=True)
        p.require(uid,tid,'integrations',owner=True,write=True)
        offer,error=read_offer(op,uid,tid,data)
        if not offer:return {'product':None,'reason':error or 'Informe o nome e o preço para gerar uma prévia manual.'}
        photo=offer.pop('preview_photo',None)
        copy=None
        stats={}
        if data.use_ai and offer.get('source')=='shopee':
            p.limit_auth(uid,'ai.connection')
            copy,_,stats=AI(p).styled_copy(uid,tid,offer,'auto' if data.compare else data.style,preview=True)
        facts=message_styles.commercial_facts(offer)
        styles=list(message_styles.STYLES) if data.compare else [data.style]
        variants={}
        for style in dict.fromkeys(styles):
            message,title=message_styles.render(style,offer,copy)
            applied=bool(copy and message!=message_styles.render(style,offer)[0] and stats.get('calls'))
            variants[style]={'message':message,'title':title,'applied':applied}
        evidence=stats.get('evidence') or {}
        model=evidence.get('model')
        trace={field:evidence[field] for field in ('provider','input_tokens','output_tokens','elapsed_ms','outcome')
               if field in evidence}
        if safe_model(model):trace['model']=model
        if data.use_ai and evidence:
            applied=any(item['applied'] for item in variants.values())
            record(p.db,'preview_ai',operation=tid,task='copy',calls=evidence.get('calls'),
                   reason='ai_completed' if applied else 'ai_fallback',**trace)
            if not applied and stats.get('status')=='concluído':
                stats['status']='A resposta não alterou a mensagem com os dados confirmados.'
        return {'product':{'name':offer['name'],'price_cents':offer['price_cents'],'source':offer['source'],
                            'url':offer['url'],'original_url':data.url,'photo':'data:image/jpeg;base64,'+b64encode(photo).decode('ascii') if photo else None,
                            'variant_confirmed':bool(offer.get('variant_key')),
                            **facts,'manual_quantity':offer.get('manual_quantity')},
                'reason':error or (stats.get('status') if data.use_ai else None),
                'variants':variants,'ai':{**trace,'at':now(),'task':'copy'} if trace else None}

    @app.post(base+'/group-automations/{did}/preflight')
    def preflight(tid:str,did:str,data:Preview,session=Depends(current_session)):
        from .automations import Automations
        from .destinations import Destinations
        from .distribution import publication_key, repeat_allowed, simulate_transport
        from .group_operation import automation_access, has_automation
        from .offer_media import automatic_caption, automatic_message
        from .offer_selection import evaluate
        from .scout import explain
        from .scout_niches import classify
        from .short_links import validate
        from .templates import Templates, render_message
        op=app.state.operations
        p=op.platform
        uid=session['uid']
        p.require(uid,tid,'destinations',owner=True,write=True)
        p.require(uid,tid,'integrations',owner=True,write=True)
        if not automation_access(p.features(tid)['features']):raise AccessDenied
        destination=Destinations(op).get(uid,tid,did)
        if not has_automation(destination):raise ValueError('Cadastre as preferências da automação antes do teste.')
        config=destination.get('groupConfig') or {}
        dependent=('product','niche','price','quantity','media','selection','message','prepare','queue','publish')
        try:
            validate(data.url)
        except ValueError as error:
            return {'steps':[{'id':'link','status':'failed','text':str(error)},*[
                {'id':id,'status':'skipped','text':'A validação depende do link.'} for id in dependent]],
                'message':None,'passed':False}
        offer,error=read_offer(op,uid,tid,Preview(url=data.url))
        facts=message_styles.commercial_facts(offer) if offer else {}
        media=bool(offer and offer.pop('preview_photo',None))
        steps=[
            {'id':'link','status':'done','text':'Endereço oficial da Shopee.'},
            {'id':'product','status':'done' if offer else 'failed','text':error or 'Produto retornado pelo catálogo.'},
        ]
        def step(id,status,text):
            steps.append({'id':id,'status':status,'text':text})

        accepted=False
        if offer:
            instant=now()
            offer['verifiedAt']=instant
            offer['niche']=config.get('niche','')
            offer['brand']=p.tenant_context(uid,tid).display_name
            # Same listing, niche and commercial rules as the managed scout.
            matched=classify(offer['niche'],offer)=='compatible'
            thresholds=models.ScoutProfile(**{k:config[k] for k in models.ScoutProfile.model_fields if k in config and k not in {'name','keywords','interval_minutes'}},
                                           name=destination['name'],keywords=[])
            _,filters=explain(offer,thresholds)
            context=Automations(op).selection_context(tid,did)
            outcome=evaluate(offer,offer['niche'],context,[],instant)
            tenant=p.db.collection('tenants').document(tid)
            group=tenant.collection('destinations').document(did)
            history=group.collection('productPublications').document(publication_key(offer)).get().to_dict()
            queued=any(row.get('listing') and row['listing']==offer.get('product_key') for row in context)
            allowed=not queued and repeat_allowed(history,offer,destination) and outcome['status']=='elegível'
            step('niche','done' if matched else 'failed','Nicho compatível.' if matched else 'O produto não teve o nicho confirmado.')
            step('price','done' if not filters else 'failed','Dados comerciais atendem aos filtros.' if not filters else '; '.join(filters))
            step('quantity','done' if facts.get('quantity') else 'skipped','Quantidade identificada no título.' if facts.get('quantity') else 'Quantidade não identificada.')
            step('media','done' if media else 'failed','Imagem compatível verificada.' if media else 'Imagem indisponível ou incompatível.')
            step('selection','done' if allowed else 'failed','Candidato elegível na seleção nativa.' if allowed else 'O produto é repetido ou não passou na seleção nativa.')
            if matched and not filters and media and allowed:
                previous=(group.collection('settings').document('messageEngine').get().to_dict() or {}).get('opening','')
                snap=Templates(op).presentation(uid,tid,offer,destination,group=did,previous_opening=previous)
                template=destination.get('automationMessageTemplate')
                if template and p.features(tid)['features'].get('custom_messages'):
                    snap['message']=render_message(template,offer)
                message=automatic_message(snap,automatic_caption(snap['message']))
                accepted=offer['url'] in message and bool(message.strip())
                step('message','done' if accepted else 'failed','Texto preparado pelo motor nativo.' if accepted else 'A mensagem falhou na validação.')
                if accepted:
                    step('prepare','done','Oferta validada em memória.')
                    step('queue','done','Entrada simulada em memória.')
                    simulate_transport({'id':'preflight','message':message,'snapshot':snap,'simulated':True})
                    step('publish','done','Transporte simulado concluído.')
                    return {'steps':steps,'message':message,'passed':True}
        for id in dependent:
            if not any(item['id']==id for item in steps):step(id,'skipped','A validação depende de uma etapa anterior.')
        return {'steps':steps,'message':None,'passed':False}
