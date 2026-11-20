"""Independent group routines with a shared catalogue gate and simulated transport."""
from datetime import timedelta
from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4

from server import models
from server.automations import Automations
from server.billing import Billing
from server.distribution import Distribution
from server.groups import GroupInput, Groups
from server.private_bot import PrivateBot
from server.repository import key, now
from server.scout import candidate
from tests.test_definitive import DefinitiveTest as Harness
from tests.test_scout import node


class AutomationCenterTest(TestCase):
    setUpClass=classmethod(Harness.setUpClass.__func__)
    setUp=Harness.setUp
    tearDown=Harness.tearDown
    account=Harness.account
    login=Harness.login
    call=Harness.call
    pro=Harness.pro
    product=Harness.product

    def test_three_groups_work_independently_and_expired_trial_preserves_state(self):
        self.pro()
        uid,tid=self.a['localId'],self.ta
        tenant=self.repo.db.collection('tenants').document(tid)
        root='/workspaces/'+tid
        self.operations.save_integration(uid,tid,models.Integration(provider='shopee',app_id='fixture',secret='simulated-only'))
        specs=[('Cozinha',5,'sales','panela cozinha','Panela de pressão'),
               ('Tecnologia',15,'commission','teclado','Teclado mecânico'),
               ('Moda',10,'relevance','blusa feminina','Blusa feminina de algodão')]
        groups=[]
        prefs={}
        for niche,interval,order,_,_ in specs:
            conn=PrivateBot(self.operations).save_connection(uid,tid,models.ChannelConnection(name='Simulador '+niche))
            group=Groups(self.operations).save(uid,tid,GroupInput(name=niche,connection_id=conn['id'],external_id='sandbox-offers',niche=niche))
            path=root+'/group-automations/'+group['id']
            payload={'niche':niche,'interval_minutes':interval,'order':order,'start':'00:00','end':'23:59',
                     'expected_revision':group['revision'],'template':'Oferta de '+niche+': {nome}\n{link}'}
            response=self.call(path,payload)
            self.assertEqual(response.status_code,200,response.text)
            groups.append(response.json())
            prefs[group['id']]=payload
            duplicate=self.call(path,{**payload,'expected_revision':response.json()['revision']})
            self.assertEqual(duplicate.status_code,400)
        path=root+'/group-automations'
        configured=self.call(path,method='GET').json()['items']
        self.assertEqual(len(configured),3)
        self.assertTrue(all(row['registered'] and row['mode']=='stopped' for row in configured))
        self.login(self.b)
        self.assertEqual(self.call(path,method='GET').status_code,404)
        self.login(self.a)
        for group in groups:
            response=self.call(root+'/groups/'+group['id']+'/operation',{'mode':'automated','expected_revision':group['revision']},'PUT')
            self.assertEqual(response.status_code,200,response.text)
            group.update(response.json())
        feeds={search:[node(index*10+j,productName=name+' '+str(j)) for j in (1,2)]
               for index,(_,_,_,search,name) in enumerate(specs,1)}
        def lookup(_uid,_tid,url,**_):
            raw=next(item for feed in feeds.values() for item in feed if item['offerLink']==url)
            item={**candidate(raw),'source':'shopee','photo_asset':None,'verifiedAt':now()}
            sid=uuid4().hex
            tenant.collection('productSnapshots').document(sid).set(item)
            return {**item,'verification_id':sid}
        automations=Automations(self.operations)
        distribution=Distribution(self.operations)
        with (
            patch('server.shopee.search',side_effect=lambda term,*_:{'nodes':feeds.get(term,[]),'has_next':False}) as provider,
            patch.object(self.operations,'lookup',side_effect=lookup),
        ):
            for _ in groups:self.assertTrue(automations.tick(tenant_id=tid))
            self.assertTrue(3<=provider.call_count<=9)
        kitchen=groups[0]['id']
        before=distribution.page(uid,tid,destination_id=kitchen,workflow='automated',upcoming=True)['items']
        changed=self.call(path+'/'+kitchen,{**prefs[kitchen],'expected_revision':groups[0]['revision'],'minimum_cents':1},'PUT')
        self.assertEqual(changed.status_code,200,changed.text)
        groups[0].update(changed.json())
        latest=tenant.collection('destinations').document(kitchen).get().to_dict()
        self.assertTrue(all(not distribution.destination_matches(job,latest) for job in before))
        self.assertTrue(all(distribution.may_rebind_automatic(job,latest) for job in before))
        shuffle=root+'/distribution/automated/'+kitchen+'/shuffle'
        response=self.call(shuffle,{})
        self.assertEqual((response.status_code,response.json().get('reordered')),(200,2))
        after=distribution.page(uid,tid,destination_id=kitchen,workflow='automated',upcoming=True)['items']
        self.assertEqual([job['id'] for job in after],list(reversed([job['id'] for job in before])))
        self.assertEqual({job['id']:(job['dueAt'],job['calendarAt'],job['fence']) for job in before},
                         {job['id']:(job['dueAt'],job['calendarAt'],job['fence']) for job in after})
        self.assertEqual(distribution.schedule(uid,tid,kitchen,'automated')['next_id'],after[0]['id'])
        self.login(self.b)
        self.assertEqual(self.call(shuffle,{}).status_code,404)
        self.login(self.a)
        for group,(niche,interval,*_) in zip(groups,specs):
            jobs=distribution.page(uid,tid,destination_id=group['id'],workflow='automated')['items']
            self.assertEqual(len(jobs),2)
            self.assertTrue(all(job['state']=='pending' and job['snapshot']['niche']==niche and niche in job['message'] for job in jobs))
            schedule=distribution.schedule(uid,tid,group['id'],'automated')
            slots=sorted(schedule['slots'].values())
            self.assertEqual((slots[1]-slots[0]).total_seconds(),interval*60)
        for _ in groups:self.assertTrue(distribution.tick(tenant_id=tid,actor=uid))
        self.assertFalse(distribution.tick(tenant_id=tid,actor=uid))
        self.assertEqual(distribution.job(uid,tid,after[0]['id'])['state'],'simulated')
        self.assertEqual(distribution.job(uid,tid,after[1]['id'])['state'],'pending')
        stopped=self.call(root+'/groups/'+groups[0]['id']+'/operation',{'mode':'stopped','expected_revision':groups[0]['revision']},'PUT').json()
        edit=self.call(path+'/'+groups[0]['id'],{**prefs[groups[0]['id']],'expected_revision':stopped['revision'],'interval_minutes':30},'PUT')
        self.assertEqual(edit.status_code,200,edit.text)
        rows={row['id']:row for row in self.call(path,method='GET').json()['items']}
        self.assertEqual([rows[g['id']]['mode'] for g in groups],['stopped','automated','automated'])
        self.assertEqual([rows[g['id']]['settings']['interval_minutes'] for g in groups],[30,15,10])
        self.assertTrue(all(rows[g['id']]['simulated']==1 for g in groups))
        clock=now()+timedelta(minutes=10,seconds=5)
        with patch('server.distribution.now',return_value=clock),patch('server.destinations.now',return_value=clock):
            self.assertTrue(distribution.tick(tenant_id=tid,actor=uid))
            self.assertFalse(distribution.tick(tenant_id=tid,actor=uid))
        summary=self.call(root+'/overview',method='GET').json()
        self.assertEqual((summary['enabled_automations'],summary['paused_automations']),(2,1))
        self.assertEqual(len(distribution.page(uid,tid,destination_id=groups[2]['id'],state='simulated')['items']),2)
        Billing(self.repo).subscription(tid).update({'trial_end':now()-timedelta(seconds=1)})
        self.assertEqual(self.call(path,method='GET').status_code,404)
        overview=self.call(root+'/overview',method='GET').json()
        self.assertEqual((overview['enabled_automations'],overview['paused_automations']),(0,3))
        clock=now()+timedelta(minutes=16)
        with patch('server.distribution.now',return_value=clock):
            self.assertFalse(distribution.tick(tenant_id=tid,actor=uid))
        tech=distribution.page(uid,tid,destination_id=groups[1]['id'],workflow='automated')['items']
        self.assertEqual(sorted(job['state'] for job in tech),['pending','simulated'])
        for group in groups[1:]:
            aid=key('group-automation:'+group['id'])[:32]
            self.repo.db.collection('automationSchedules').document(key(tid+':'+aid)).update({'dueAt':now()})
        for _ in groups[1:]:self.assertTrue(automations.tick(tenant_id=tid))
        for group in groups:
            self.assertEqual(tenant.collection('destinations').document(group['id']).get().to_dict()['operationMode'],'stopped')
            self.assertEqual(len(distribution.page(uid,tid,destination_id=group['id'])['items']),2)

    def test_quota_and_removal_keep_group_and_hide_only_the_routine(self):
        self.pro()
        uid,tid=self.a['localId'],self.ta
        tenant=self.repo.db.collection('tenants').document(tid)
        tenant.update({'limits.automations':1})
        root='/workspaces/'+tid
        group_service=Groups(self.operations)
        groups=[]
        for n in range(2):
            conn=PrivateBot(self.operations).save_connection(uid,tid,models.ChannelConnection(name=f'Simulador {n}'))
            groups.append(group_service.save(uid,tid,GroupInput(name=f'Cozinha {n}',connection_id=conn['id'],external_id='sandbox-offers',niche='Cozinha')))
        path=root+'/group-automations/'
        data={'niche':'Cozinha','interval_minutes':5,'start':'08:00','end':'22:00'}
        first=self.call(path+groups[0]['id'],{**data,'expected_revision':groups[0]['revision']})
        self.assertEqual(first.status_code,200,first.text)
        second=self.call(path+groups[1]['id'],{**data,'expected_revision':groups[1]['revision']})
        self.assertEqual(second.status_code,400,second.text)
        removed=self.call(path+groups[0]['id']+'/remove',{'expected_revision':first.json()['revision']})
        self.assertEqual(removed.status_code,200,removed.text)
        self.assertEqual(tenant.collection('destinations').document(groups[0]['id']).get().to_dict()['status'],'active')
        self.assertEqual(self.call(path+groups[1]['id'],{**data,'expected_revision':groups[1]['revision']}).status_code,200)
