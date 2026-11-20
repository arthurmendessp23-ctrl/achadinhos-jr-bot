"""Discovery contracts use synthetic API responses; never live credentials."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import unittest
from unittest.mock import patch
from uuid import uuid4
import httpx
from tests import test_platform as helpers
from server import models,shopee
from server.repository import now,key,AccessDenied
from server.scout import Scout,candidate,explain


def node(item=2,**changes):
    return {'shopId':1,'itemId':item,'productName':'Produto de laboratório','priceMin':'100.00',
        'offerLink':f'https://shopee.com.br/product/1/{item}','commissionRate':'0.12',
        'sales':120,'ratingStar':'4.8','priceDiscountRate':15,**changes}


class ScoutTest(unittest.TestCase):
    setUpClass=classmethod(helpers.PlatformTest.setUpClass.__func__)
    setUp=helpers.PlatformTest.setUp
    tearDown=helpers.PlatformTest.tearDown
    account=helpers.PlatformTest.account
    login=helpers.PlatformTest.login
    call=helpers.PlatformTest.call

    def scout(self):return Scout(self.operations)
    def make_profile(self,**changes):
        self.operations.save_integration(self.a['localId'],self.ta,models.Integration(provider='shopee',app_id='fixture',secret='simulated-only'))
        return self.scout().save_profile(self.a['localId'],self.ta,models.ScoutProfile(name='Cozinha de teste',keywords=['cafeteira'],**changes))['id']
    def feed(self,nodes=None,has_next=False):return {'nodes':nodes or [node()],'has_next':has_next}
    def run_search(self,pid,feed=None,**args):
        with patch('server.shopee.search',return_value=feed or self.feed()) as provider:
            result=self.scout().search(self.a['localId'],self.ta,pid,**args)
        return result,provider.call_count

    def test_filters_preserve_unknowns_and_decimal_estimates(self):
        item=candidate(node(priceMin='19.99',commissionRate='0.105'))
        self.assertEqual(item['commission_cents'],209)
        missing=candidate(node(commissionRate=None,sales=None,ratingStar='NaN'))
        self.assertIsNone(missing['commission_cents']);self.assertIsNone(missing['sales']);self.assertIsNone(missing['rating'])
        _,failed=explain(missing,models.ScoutProfile(name='Filtro',minimum_rate_percent=1,minimum_rating=4))
        self.assertEqual(len(failed),2)
        self.assertIsNone(candidate(node(offerLink='https://attacker.invalid/test')))
        self.assertIsNone(candidate(node(priceMin='Infinity')))

    def test_cache_budget_dedup_paging_and_tenant_boundaries(self):
        pid=self.make_profile(daily_requests=1,minimum_rating=4)
        result,calls=self.run_search(pid,self.feed([node(),node(3,ratingStar='3')],True))
        self.assertEqual(calls,1);self.assertEqual(result['accepted'],1);self.assertEqual(result['rejected'],1)
        self.assertEqual(result['next']['page'],2)
        again,calls=self.run_search(pid)
        self.assertEqual(calls,0);self.assertTrue(again['cached']);self.assertEqual(again['duplicates'],1)
        with self.assertRaises(ValueError):self.run_search(pid,page=2)
        self.assertEqual(self.scout().page(self.a['localId'],self.ta,'scoutCandidates')['items'][0]['id'],result['items'][0]['id'])
        self.login(self.b)
        self.assertEqual(self.call('/workspaces/'+self.ta+'/scout/search',{'profile_id':pid}).status_code,404)
        self.assertEqual(self.client.get('/api/v1/workspaces/'+self.ta+'/scout/candidates').status_code,404)
        own=self.scout().save_profile(self.b['localId'],self.tb,models.ScoutProfile(name='Outro cliente'))
        with self.assertRaises(ValueError):self.scout().search(self.b['localId'],self.tb,own['id'])

    def test_cursor_history_favorites_and_reader_permissions(self):
        pid=self.make_profile()
        first,_=self.run_search(pid,self.feed([node(i) for i in range(2,22)],True))
        self.run_search(pid,self.feed([node(22)]),page=2)
        first_page=self.scout().page(self.a['localId'],self.ta,'scoutCandidates')
        self.assertEqual(len(first_page['items']),20);self.assertIsNotNone(first_page['next_cursor'])
        tail=self.scout().page(self.a['localId'],self.ta,'scoutCandidates',first_page['next_cursor'])
        self.assertEqual(len(tail['items']),1)
        cid=first['items'][0]['id']
        self.scout().favorite(self.a['localId'],self.ta,cid,True)
        self.assertEqual(self.scout().page(self.a['localId'],self.ta,'scoutCandidates',favorite=True)['items'][0]['id'],cid)
        tenant=self.repo.db.collection('tenants').document(self.ta)
        tenant.collection('members').document(self.b['localId']).set({'role':'reader','active':True})
        self.assertEqual(self.scout().page(self.b['localId'],self.ta,'scoutCandidates',favorite=True)['items'],[])
        with self.assertRaises(AccessDenied):self.scout().search(self.b['localId'],self.ta,pid)
        with self.assertRaises(AccessDenied):self.scout().save_profile(self.b['localId'],self.ta,models.ScoutProfile(name='Sem permissão'))
        runs=self.scout().page(self.a['localId'],self.ta,'scoutRuns')
        self.assertEqual(len(runs['items']),2)

    def test_approval_rechecks_and_deduplicates_without_overwriting_edits(self):
        pid=self.make_profile(minimum_rate_percent=5)
        result,_=self.run_search(pid)
        cid=result['items'][0]['id']
        def fresh(*_,catalogue_url):
            self.assertEqual(catalogue_url,'https://shopee.com.br/product/1/2')
            data={**candidate(node()),'source':'shopee','photo_asset':None,'brand':'Teste','verifiedAt':now()}
            sid=uuid4().hex
            self.repo.db.collection('tenants').document(self.ta).collection('productSnapshots').document(sid).set(data)
            return {**data,'verification_id':sid}
        with patch.object(self.operations,'lookup',side_effect=fresh) as lookup,ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(lambda _:self.scout().approve(self.a['localId'],self.ta,[cid]),range(2)))
        oid=results[0]['results'][0]['offer_id']
        self.assertEqual(oid,results[1]['results'][0]['offer_id'])
        self.operations.save_draft(self.a['localId'],self.ta,models.Draft(name='Edição que deve permanecer',price_cents=10000),oid)
        with patch.object(self.operations,'lookup',side_effect=AssertionError('Do not re-query an already approved offer')):
            retried=self.scout().approve(self.a['localId'],self.ta,[cid])
        self.assertEqual(retried['results'][0]['status'],'existing')
        self.assertEqual(self.operations.draft(self.a['localId'],self.ta,oid)['name'],'Edição que deve permanecer')
        self.assertEqual(self.repo.db.collection('tenants').document(self.ta).collection('offers').count().get()[0][0].value,1)

    def test_credential_rotation_revocation_and_profile_edit_during_lookup(self):
        pid=self.make_profile()
        def rotate(*_):
            self.operations.save_integration(self.a['localId'],self.ta,models.Integration(provider='shopee',app_id='fixture',secret='another-simulated-key'))
            return self.feed()
        with patch('server.shopee.search',side_effect=rotate),self.assertRaises(ValueError):
            self.scout().search(self.a['localId'],self.ta,pid)
        result,_=self.run_search(pid)
        cid=result['items'][0]['id']
        def change(*_,catalogue_url):
            self.scout().save_profile(self.a['localId'],self.ta,models.ScoutProfile(name='Novo perfil'),pid)
            return {**candidate(node()),'source':'shopee','photo_asset':None}
        with patch.object(self.operations,'lookup',side_effect=change):
            approved=self.scout().approve(self.a['localId'],self.ta,[cid])
        self.assertEqual(approved['results'][0]['status'],'error')
        self.assertEqual(self.repo.db.collection('tenants').document(self.ta).collection('offers').count().get()[0][0].value,0)

    def test_durable_automatic_collection_only_after_opt_in(self):
        pid=self.make_profile()
        schedule=self.repo.db.collection('scoutSchedules').document(key(self.ta+':'+pid))
        with patch('server.shopee.search',side_effect=AssertionError('Opt-in required')):self.scout().tick(tenant_id=self.ta,actor=self.a['localId'])
        self.scout().save_profile(self.a['localId'],self.ta,models.ScoutProfile(name='Coleta autorizada',automatic=True),pid)
        schedule.update({'dueAt':now()-timedelta(seconds=1)})
        with patch('server.shopee.search',return_value=self.feed()) as provider:self.scout().tick(tenant_id=self.ta,actor=self.a['localId'])
        self.assertEqual(provider.call_count,1)
        self.assertEqual(schedule.get().to_dict()['lastStatus'],'completed')
        self.assertEqual(self.repo.db.collection('tenants').document(self.ta).collection('offers').count().get()[0][0].value,0)
        self.assertEqual(len(self.scout().page(self.a['localId'],self.ta,'scoutCandidates')['items']),1)
        self.scout().save_profile(self.a['localId'],self.ta,models.ScoutProfile(name='Pausado',automatic=False),pid)
        schedule.update({'dueAt':now()-timedelta(seconds=1)})
        with patch('server.shopee.search',side_effect=AssertionError('Paused')):self.scout().tick(tenant_id=self.ta,actor=self.a['localId'])

    def test_graphql_adapter_uses_variables_and_safe_failure(self):
        real_client=httpx.Client
        def reply(request):
            import json
            data=json.loads(request.content)
            self.assertEqual(data['variables']['keyword'],'teste " seguro')
            return httpx.Response(200,json={'data':{'productOfferV2':{'nodes':[node()],'pageInfo':{'hasNextPage':True}}}})
        with patch('server.shopee.httpx.Client',side_effect=lambda **kw:real_client(transport=httpx.MockTransport(reply),**kw)):
            result=shopee.search('teste " seguro',1,{'app_id':'simulated','secret':'simulated'})
        self.assertTrue(result['has_next'])
        with patch('server.shopee.httpx.Client',side_effect=lambda **kw:real_client(transport=httpx.MockTransport(lambda req:httpx.Response(429,text='sensitive body')),**kw)):
            with self.assertRaisesRegex(ValueError,'catálogo autorizado'):shopee.search('',1,{'app_id':'simulated','secret':'simulated'})

    def test_destination_rules_are_applied_and_rechecked_on_approval(self):
        from server.destinations import Destinations
        destination=Destinations(self.operations).save(self.a['localId'],self.ta,models.Destination(name='Somente comissão alta',status='active',minimum_rate_percent=10))
        pid=self.make_profile(destination_id=destination['id'])
        result,_=self.run_search(pid,self.feed([node(),node(3,commissionRate='0.05')]))
        self.assertEqual(result['accepted'],1);self.assertEqual(result['rejected'],1)
        Destinations(self.operations).save(self.a['localId'],self.ta,models.Destination(name='Pausado',status='paused'),destination['id'])
        with self.assertRaisesRegex(ValueError,'pausado'):self.run_search(pid)


if __name__=='__main__':unittest.main()
