"""Small, authorized operating summary; unknown financial metrics remain null."""
from zoneinfo import ZoneInfo
from google.cloud import firestore
from .repository import key, now
from .group_operation import automation_access, has_automation, mode
from .web_whatsapp import observed_status
def install(app,current_session):
    from fastapi import Depends
    @app.get('/api/v1/workspaces/{tid}/overview')
    def overview(tid:str,include_financial:bool=True,session=Depends(current_session)):
        p=app.state.repository;p.require(session['uid'],tid,'offers');t=p.db.collection('tenants').document(tid)
        def count(col,field=None,value=None):
            q=t.collection(col)
            if field:q=q.where(filter=firestore.FieldFilter(field,'==',value))
            return q.count().get()[0][0].value
        q=p.db.collection('distributionJobs').where(filter=firestore.FieldFilter('tenantId','==',tid)).where(filter=firestore.FieldFilter('actor','==',session['uid']))
        connections=[]
        for provider in ('shopee','openai','gemini'):
            saved=t.collection('connections').document(provider).get().to_dict()
            connections.append({'provider':provider,'configured':bool(saved),'status':saved.get('status','saved') if saved else 'not_configured'})
        result={'drafts':count('offers','status','draft'),'active_destinations':count('destinations','status','active'),
            'scheduled_own':q.where(filter=firestore.FieldFilter('state','in',['pending','review'])).where(filter=firestore.FieldFilter('dueAt','>',now())).count().get()[0][0].value,
            'real_publications':None,'sales_cents':None,'commission_cents':None,'connections':connections,'real_delivery':False,'updatedAt':now()}
        result['queued_own']=q.where(filter=firestore.FieldFilter('state','in',['review','pending','running'])).count().get()[0][0].value
        scoped=p.db.collection('distributionJobs').where(filter=firestore.FieldFilter('tenantId','==',tid))
        pending=scoped.where(filter=firestore.FieldFilter('state','in',['review','pending','running']))
        for workflow in ('manual','automated'):
            result[workflow+'_pending']=pending.where(filter=firestore.FieldFilter('workflow','==',workflow)).count().get()[0][0].value
        result['real_publications']=scoped.where(filter=firestore.FieldFilter('state','==','sent')).count().get()[0][0].value
        result['simulated_own']=q.where(filter=firestore.FieldFilter('state','==','simulated')).count().get()[0][0].value
        result['automation_access']=automation_access(p.features(tid)['features'])
        groups=[]
        result['scout_found_today']=None
        result['recent_activity']=[]
        if p.features(tid)['features'].get('destinations'):
            from .automations import Automations
            from .operational_logs import page
            automation=Automations(app.state.operations)
            today=now().astimezone(ZoneInfo('America/Sao_Paulo')).date().isoformat()
            destinations={item.id:item.to_dict() for item in t.collection('destinations').where(
                filter=firestore.FieldFilter('status','==','active')).stream()}
            destinations={did:group for did,group in destinations.items() if has_automation(group)}
            ids={key(tid+':'+key('group-automation:'+did)[:32]):did for did in destinations}
            refs=[p.db.collection('automationSchedules').document(sid) for sid in ids]
            schedules={ids[item.id]:item.to_dict() for item in p.db.get_all(refs)
                       if item.exists} if refs and result['automation_access'] else {}
            for did,group in destinations.items():
                schedule=schedules.get(did,{})
                active=result['automation_access'] and mode(group)=='automated'
                phase=((schedule.get('phase') or 'waiting') if schedule.get('enabled') else 'not_scheduled') if active else 'paused'
                if phase in {'searching','analyzing','preparing'} and schedule.get('leaseUntil',now())<=now():phase='waiting'
                coverage=automation.coverage(tid,did,group,schedule) if active else None
                groups.append({'id':did,'name':group['name'],'active':active,'phase':phase,
                               'coverage_minutes':coverage['minutes'] if coverage else None,
                               'pending':automation.active_jobs(tid,did).count().get()[0][0].value if result['automation_access'] else None})
            if result['automation_access']:
                result['scout_found_today']=sum(s['foundToday'] for s in schedules.values() if s.get('foundDay')==today)
            events=page(p,tid,'','', '',24,'','','')['items'] if result['automation_access'] else []
            for event in events:
                details=event['details']
                code=event['code']
                if code in {'message_ai','scout_ai'}:
                    if details.get('reason') not in {'ai_completed','ai_reserve'} or details.get('outcome')!='accepted':continue
                elif code not in {'sent','scout_finished','scout_wait','uncertain','waiting_connection','offer_photo_failure'}:continue
                result['recent_activity'].append({
                    'id':event['id'],'at':event['at'],'code':code,'message':event['message'],
                    'group':destinations.get(event.get('group'),{}).get('name'),
                    'queued':details.get('queued'),'provider':details.get('provider')})
                if len(result['recent_activity'])==6:break
        result['groups']=sorted(groups,key=lambda row:row['name'].casefold())
        result['enabled_automations']=sum(row['active'] for row in groups)
        result['paused_automations']=len(groups)-result['enabled_automations']
        result['channels']=[{'name':row['name'],'provider':row['provider'],
            'status':observed_status(row) if row['provider']=='whatsapp_web' else row['status']}
            for row in (r.to_dict() for r in t.collection('channelConnections').limit(20).get())]
        result['financial']=None
        if include_financial and p.tenant_context(session['uid'],tid).role=='owner' and p.features(tid)['features'].get('reports'):
            try:
                from datetime import timedelta
                from .results import Results
                report=Results(app.state.operations).report(session['uid'],tid,now()-timedelta(days=30),now())
                result['financial']={'coverage':report['coverage'],'orders':report['totals']['orders'],'commission_cents':report['totals']['commission_cents']}
            except ValueError:pass
            except Exception as error:
                from fastapi import HTTPException
                if not isinstance(error,HTTPException) or error.status_code!=503:raise
        p.require(session['uid'],tid,'offers');return result
