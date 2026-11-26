"""Workspace AI configuration and forecasts. Recommendations never execute inference."""
from calendar import monthrange
from datetime import timedelta
import json
import math
import secrets
from zoneinfo import ZoneInfo

from fastapi import Depends, Query
from google.cloud import firestore
import httpx
from pydantic import Field

from .group_operation import automation_access, mode
from .models import Command
from .repository import key, now
from .selection_ai import Advice, AdvisorConfig, PROVIDERS, Provider, cost, discover, free_model, local_allowed


LABELS = dict(openai='OpenAI', gemini='Google Gemini', groq='Groq', ollama='Ollama local',
              anthropic='Anthropic Claude', mistral='Mistral', deepseek='DeepSeek',
              openrouter='OpenRouter', compatible='Endpoint compatível com OpenAI')
STRATEGIES = ('free', 'balanced', 'quality')


class Profile(Command):
    config: AdvisorConfig
    secret: str = Field('', max_length=1024)


class Apply(Command):
    provider: Provider
    reserve: Provider | None = None
    strategy: str = Field(pattern='^(free|balanced|quality)$')
    revision: str
    reserve_revision: str | None = None
    budget_usd: float | None = Field(None, gt=0, le=10000, allow_inf_nan=False)


class Sample(Command):
    authorized: bool = False


class CatalogueRequest(Command):
    secret: str = Field('', max_length=1024)


def publication_capacity(group, day):
    """Scheduled slots, independent of whether an eligible product is found."""
    interval = max(1, group.get('interval_minutes', 30))
    windows = group.get('windows') or []
    if not windows:
        return math.ceil(1440 / interval)
    total = 0
    for window in windows:
        start, end = (int(h) * 60 + int(m) for h, m in (window['start'].split(':'), window['end'].split(':')))
        if day.weekday() in window['weekdays'] and end != start:
            total += math.ceil(((end - start) % 1440) / interval)
    return total


def projections(groups, usage, instant):
    today = instant.astimezone(ZoneInfo('America/Sao_Paulo')).date()
    length = monthrange(today.year, today.month)[1]
    entry = [{'name':g.get('name','Grupo'), 'slots_today':publication_capacity(g,today), 'slots_month':sum(
        publication_capacity(g,today.replace(day=d)) for d in range(1,length+1))} for g in groups]
    # UTC is the actual storage period. Only completed days with activity inform the rate.
    history = [r for r in usage if r['at'].date() < instant.date() and not r.get('benchmarks')]
    days = {r['at'].date() for r in history}
    measured = sum(r.get('measured',0) for r in history)
    calls = sum(r.get('calls',0) for r in history)
    future = monthrange(instant.year,instant.month)[1]-instant.day
    average = lambda field: round(sum(r.get(field,0) for r in history)/len(days),2) if days else None
    by_day=sorted({r['at'].date() for r in usage})
    daily=[{'day':day.isoformat(),'calls':sum(r.get('calls',0) for r in usage if r['at'].date()==day)} for day in by_day]
    return {'groups':len(groups),'by_group':entry,'slots_today':sum(x['slots_today'] for x in entry),
            'slots_month':sum(x['slots_month'] for x in entry),'days_left_utc':future,
            'history_daily':daily[-14:],
            'low_calls_daily':min((sum(r.get('calls',0) for r in history if r['at'].date()==day) for day in days),default=None),
            'observed_days':len(days),'calls_daily':average('calls'),'reserved_daily':average('reserved'),
            'input_daily':average('input') if measured and measured==calls else None,
            'output_daily':average('output') if measured and measured==calls else None,
            'peak_calls_daily':max((sum(r.get('calls',0) for r in history if r['at'].date()==day) for day in days),default=None)}


def recommend(providers, strategy, forecast, monthly, budget):
    eligible=[]
    for name,item in providers.items():
        cfg=AdvisorConfig(**item.get('config',{}))
        sample=item.get('sample') or {}
        if cfg.provider!=name or not cfg.model or sample.get('quality')!=2 or not local_allowed(name,cfg.model):
            continue
        if sample['checked']<now()-timedelta(days=30):continue
        if item.get('catalog_status')=='listed' and cfg.model not in item.get('models',[]):continue
        free=free_model(name,cfg.model)
        if name!='ollama' and (not item.get('configured') or not cfg.allow_paid):
            continue
        if name=='openrouter' and free and cfg.model not in item.get('models',[]):
            continue
        if not free and (strategy=='free' or not budget):
            continue
        calls=forecast['calls_daily']
        daily_in,daily_out=forecast['input_daily'],forecast['output_daily']
        measured_model=forecast.get('measured_models')==[(name,cfg.model)]
        expected=cost(cfg,daily_in,daily_out) if measured_model else None
        projected_cost=round(monthly.get('reserved_usd',0)+expected*forecast['days_left_utc'],6) if expected is not None else None
        if not free and (projected_cost is None or projected_cost>budget):
            continue
        peak=forecast['peak_calls_daily']
        risk=bool((cfg.requests_day and peak is not None and peak>cfg.requests_day) or (calls is not None and
                  monthly.get('calls',0)+calls*forecast['days_left_utc']>cfg.requests_month) or
                  (cfg.tokens_day and daily_in is not None and daily_out is not None and daily_in+daily_out>cfg.tokens_day))
        duration=sample.get('elapsed_ms') or 0
        eligible.append({'provider':name,'model':cfg.model,'revision':item['revision'],'quality':sample['quality'],
                         'elapsed_ms':duration,'projected_cost':0 if name=='openrouter' and free else projected_cost,'risk':risk})
    return sorted(eligible,key=lambda r:(r['risk'],not free_model(r['provider'],r['model']) if strategy=='free' else False,
                  (r['projected_cost'] or 0,r['elapsed_ms']) if strategy=='balanced' else (r['elapsed_ms'],r['projected_cost'] or 0)))


def install(app, current_session):
    base='/api/v1/workspaces/{tid}/ai-center'

    def context(uid,tid,write=False):
        p=app.state.repository
        p.require(uid,tid,'integrations',owner=True,write=write)
        p.require(uid,tid,'ai',write=write)
        t=p.db.collection('tenants').document(tid)
        return p,t,t.collection('settings').document('offerAdvisor')

    def selected(p,t,ref,provider):
        if provider not in PROVIDERS:raise ValueError('Selecione um provedor válido.')
        item=ref.collection('providers').document(provider).get().to_dict() or {}
        old=ref.get().to_dict() or {}
        same=old.get('config',{}).get('provider')==provider
        if not item and same:
            item={k:old[k] for k in ('config','revision') if k in old}
        secret=''
        if item.get('encrypted'):
            secret=p.vault.decrypt(t.id+':ai-center:'+provider,item['encrypted'])
        elif same and old.get('encrypted') and not item.get('own_key'):
            secret=p.vault.decrypt(t.id+':offerAdvisor',old['encrypted'])
        elif provider in {'openai','gemini'}:
            connection=t.collection('connections').document(provider).get().to_dict() or {}
            if connection.get('encrypted'):secret=json.loads(p.vault.decrypt(t.id+':'+provider,connection['encrypted']))['secret']
        return item,secret

    def public(item,secret):
        return {k:v for k,v in item.items() if k in {'config','revision','models','billing','checked','sample','catalog_status'}} | {'configured':bool(secret)}

    @app.get(base)
    def dashboard(tid:str,budget_usd:float|None=Query(None,gt=0,le=10000),session=Depends(current_session)):
        p,t,ref=context(session['uid'],tid)
        active=ref.get().to_dict() or {}
        providers={provider:public(*selected(p,t,ref,provider)) for provider in PROVIDERS}
        active_model=active.get('config',{})
        known_limits=None
        if active_model.get('provider')=='groq' and active.get('encrypted'):
            secret=p.vault.decrypt(tid+':offerAdvisor',active['encrypted'])
            scope=key(key('groq:'+secret)[:24]+':'+active_model['model'])[:24]
            known_limits=ref.collection('usage').document('provider-'+scope).get().to_dict()
            if known_limits:
                known_limits['limits']={k:v for k,v in known_limits['limits'].items() if not k.startswith('remaining_')}
        groups=[]
        if automation_access(p.features(tid)['features']):
            groups=[g for row in t.collection('destinations').where(filter=firestore.FieldFilter('status','==','active')).limit(100).stream()
                    if mode(g:=row.to_dict())=='automated']
        instant=now()
        usage=[r.to_dict() for r in ref.collection('usage').where(filter=firestore.FieldFilter('at','>=',instant-timedelta(days=30))).limit(500).stream()]
        daily=[r for r in usage if r['at'].date()==instant.date()]
        month=ref.collection('usage').document('monthly-'+instant.strftime('%Y-%m')).get().to_dict() or {}
        history=[{k:r.get(k) for k in ('provider','model','at')} for r in ref.collection('changes').order_by('at',direction='DESCENDING').limit(10).stream()]
        forecast=projections(groups,usage,instant)
        forecast['measured_models']=sorted({(r['provider'],r['model']) for r in usage if r.get('measured') and not r.get('benchmarks')})
        forecasts={name:recommend(providers,name,forecast,month,budget_usd or active.get('budget_usd')) for name in STRATEGIES}
        return {'names':LABELS,'providers':providers,'active':active.get('config',{}),'strategy':active.get('strategy','free'),
                'reserve':active.get('reserve'),'usage_today':{k:sum(r.get(k,0) for r in daily) for k in ('calls','reserved','input','output','measured')},
                'budget_usd':active.get('budget_usd'),'legacy':bool(active_model.get('model') and not active.get('strategy')),
                'usage_month':month,'forecast':forecast,'recommendations':forecasts,
                'history':history,'known_limits':known_limits}

    @app.put(base+'/providers/{provider}')
    def save(tid:str,provider:Provider,data:Profile,session=Depends(current_session)):
        p,t,ref=context(session['uid'],tid,True)
        if provider!=data.config.provider:raise ValueError('Selecione o provedor do modelo.')
        item,secret=selected(p,t,ref,provider)
        secret=data.secret.strip() or secret
        if provider!='ollama' and not secret:raise ValueError('Cadastre uma chave para este provedor.')
        if provider=='ollama' and not local_allowed(provider,data.config.model):raise ValueError('Habilite um modelo local no Ollama.')
        saved={k:item[k] for k in ('models','billing','checked','catalog_status') if k in item and not data.secret.strip()}
        saved.update(config=data.config.model_dump(),revision=secrets.token_hex(16),own_key=bool(secret))
        if secret:saved['encrypted']=p.vault.encrypt(tid+':ai-center:'+provider,secret)
        ref.collection('providers').document(provider).set(saved)
        return public(saved,secret)

    @app.post(base+'/providers/{provider}/discover')
    def catalogue(tid:str,provider:Provider,data:CatalogueRequest,session=Depends(current_session)):
        uid=session['uid'];p,t,ref=context(uid,tid,True)
        p.limit_auth(uid,'ai.connection')
        item,secret=selected(p,t,ref,provider)
        temporary=data.secret.strip()
        secret=temporary or secret
        if provider!='ollama' and not secret:raise ValueError('Cadastre a chave antes de consultar os modelos.')
        try:models,billing=discover(provider,secret,with_billing=True)
        except httpx.HTTPStatusError as error:
            code=error.response.status_code
            if code in {401,403}:raise ValueError('O provedor recusou o acesso. Confira a chave e suas permissões.') from None
            if code==429:raise ValueError('O provedor limitou as consultas. Tente novamente mais tarde.') from None
            raise ValueError('O provedor não respondeu com um catálogo disponível.') from None
        except (ValueError,httpx.HTTPError,TypeError,KeyError,AttributeError):
            raise ValueError('O catálogo deste provedor está indisponível. Você pode informar o modelo manualmente.') from None
        if temporary:return {'models':models,'billing':billing}
        target=ref.collection('providers').document(provider)
        @firestore.transactional
        def store(tx):
            current=target.get(transaction=tx).to_dict() or {}
            if not current:return
            if current.get('revision')!=item.get('revision'):raise ValueError('A configuração mudou durante a consulta.')
            tx.update(target,{'models':models,'billing':billing,'checked':now(),'catalog_status':'listed'})
        store(p.db.transaction())
        return {'models':models,'billing':billing}

    @app.post(base+'/providers/{provider}/sample')
    def sample(tid:str,provider:Provider,data:Sample,session=Depends(current_session)):
        uid=session['uid'];p,t,ref=context(uid,tid,True)
        if not data.authorized or p.profile.name!='development':raise ValueError('Autorize explicitamente a análise curta com sua conta de teste.')
        p.limit_auth(uid,'ai.connection')
        target=ref.collection('providers').document(provider)
        item,secret=selected(p,t,ref,provider)
        if not item.get('config') or not target.get().exists:raise ValueError('Salve o modelo na central antes do teste.')
        config=AdvisorConfig(**item['config'])
        if not config.model:raise ValueError('Escolha e salve um modelo antes do teste.')
        sample_items=[('fixture-in',['Panela de inox','Casa e cozinha']),('fixture-out',['Tênis infantil','Calçados'])]
        decisions,stats=Advice(p.db,ref,config,secret,item['revision']).run(sample_items,authorized=True,
            niche_guide='Nicho Casa e cozinha. Uma panela é relevante, tênis está fora do nicho.',
            active=lambda:(target.get().to_dict() or {}).get('revision')==item['revision'],task='sample')
        result={**stats,'quality':sum(decisions.get(k,{}).get('decision')==expected for k,expected in
            [('fixture-in','aprovar'),('fixture-out','rejeitar')]),'checked':now()}
        @firestore.transactional
        def store(tx):
            current=target.get(transaction=tx).to_dict() or {}
            if current.get('revision')!=item['revision']:raise ValueError('A configuração mudou durante o teste.')
            tx.update(target,{'sample':result})
        if stats.get('calls') or decisions:store(p.db.transaction())
        return result

    @app.post(base+'/apply')
    def apply(tid:str,data:Apply,session=Depends(current_session)):
        uid=session['uid'];p,t,ref=context(uid,tid,True)
        if data.reserve==data.provider:raise ValueError('Escolha um provedor de reserva diferente.')
        primary,secret=selected(p,t,ref,data.provider)
        if not primary.get('config'):raise ValueError('Salve o provedor na central.')
        @firestore.transactional
        def store(tx):
            p.require(uid,tid,'integrations',owner=True,write=True,tx=tx)
            p.require(uid,tid,'ai',write=True,tx=tx)
            active=ref.get(transaction=tx).to_dict() or {}
            saved=ref.collection('providers').document(data.provider).get(transaction=tx).to_dict() or {}
            other=ref.collection('providers').document(data.reserve).get(transaction=tx).to_dict() or {} if data.reserve else {}
            if saved.get('revision')!=data.revision or (data.reserve and other.get('revision')!=data.reserve_revision):
                raise ValueError('A configuração mudou. Atualize a central.')
            chosen=AdvisorConfig(**saved['config'])
            if data.reserve and (other.get('sample',{}).get('quality')!=2 or
                    other['sample']['checked']<now()-timedelta(days=30)):
                raise ValueError('Teste o modelo de reserva antes de aplicar.')
            configs=[chosen]+([AdvisorConfig(**other['config'])] if data.reserve else [])
            for config in configs:
                if not config.model or not local_allowed(config.provider,config.model):
                    raise ValueError('Confirme um modelo válido e disponível antes de aplicar.')
                if config.provider!='ollama' and not config.allow_paid:
                    raise ValueError('Autorize a execução de chamadas neste provedor.')
                free=free_model(config.provider,config.model)
                if config.provider=='openrouter' and free:
                    profile=saved if config.provider==data.provider else other
                    if config.model not in profile.get('models',[]):
                        raise ValueError('Consulte o catálogo para confirmar a variante gratuita.')
                if not free and (data.strategy=='free' or not data.budget_usd
                        or config.input_price_million is None or config.output_price_million is None):
                    raise ValueError('Informe as tarifas e o orçamento. Priorizar gratuito aceita Ollama local ou uma variante gratuita listada no OpenRouter.')
            value={'config':chosen.model_dump(),'revision':secrets.token_hex(16),'strategy':data.strategy,'budget_usd':data.budget_usd,
                   'reserve':data.reserve,'reserve_revision':data.reserve_revision}
            value['encrypted']=p.vault.encrypt(tid+':offerAdvisor',secret) if secret else None
            previous=active.get('config',{})
            name=previous.get('provider')
            if name in PROVIDERS and name!=data.provider and active.get('encrypted'):
                prior=ref.collection('providers').document(name)
                if not prior.get(transaction=tx).exists:
                    previous_key=p.vault.decrypt(tid+':offerAdvisor',active['encrypted'])
                    tx.set(prior,{'config':previous,'revision':secrets.token_hex(16),'own_key':True,
                                  'encrypted':p.vault.encrypt(tid+':ai-center:'+name,previous_key)})
            tx.set(ref,value)
            tx.create(ref.collection('changes').document(),{'provider':chosen.provider,'model':chosen.model,'at':now()})
        store(p.db.transaction())
        return {'saved':True}

    @app.post(base+'/native')
    def native(tid:str,session=Depends(current_session)):
        uid=session['uid'];p,t,ref=context(uid,tid,True)
        current=ref.get().to_dict() or {}
        previous=current.get('config',{})
        # Preserve the original single-provider key using its new per-provider slot.
        @firestore.transactional
        def stop(tx):
            p.require(uid,tid,'integrations',owner=True,write=True,tx=tx)
            p.require(uid,tid,'ai',write=True,tx=tx)
            if (ref.get(transaction=tx).to_dict() or {}).get('revision')!=current.get('revision'):
                raise ValueError('A configuração mudou. Atualize a central.')
            if previous.get('provider') in PROVIDERS and current.get('encrypted'):
                name=previous['provider']
                prior=ref.collection('providers').document(name)
                if not prior.get(transaction=tx).exists:
                    secret=p.vault.decrypt(tid+':offerAdvisor',current['encrypted'])
                    tx.set(prior,{'config':previous,'revision':secrets.token_hex(16),'own_key':True,
                                  'encrypted':p.vault.encrypt(tid+':ai-center:'+name,secret)})
            tx.set(ref,{'config':AdvisorConfig().model_dump(),'revision':secrets.token_hex(16),'strategy':'free'})
            tx.create(ref.collection('changes').document(),{'provider':'none','model':'Motor nativo','at':now()})
        stop(p.db.transaction())
        return {'saved':True}
