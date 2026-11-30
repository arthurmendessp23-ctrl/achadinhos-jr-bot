from unittest import TestCase
from unittest.mock import patch
from uuid import uuid4
from google.cloud import firestore

from server import message_styles, models, shopee
from server.groups import AutomationPreferences, GroupInput, Groups
from server.private_bot import PrivateBot
from tests.test_definitive import DefinitiveTest as Harness


LINK='https://shopee.com.br/product/123/456?utm_source=fixture'
PRODUCT={'name':'Kit com 5 potes herméticos com tampa de 500 mL',
         'price_cents':3990,'price_scope':'single','source':'shopee','url':LINK,
         'product_key':'123:456','affiliate_link_provided':True}
BODY={**PRODUCT,'name':'Kit 3 Body Feminino Manga Mula Body Feminino Drapeado Um Ombro Só Bory Feminino Suplex Premium',
      'price_cents':7100}
BODY_CAPTION='\n\n'.join((
    '🔥 *3 BODYS FEMININOS POR R$ 71,00!*','💰 *CADA UM SAI POR APROX. R$ 23,67!*',
    '🛒 *COMPRE AQUI*\n'+LINK,
))


class MessageFactsTest(TestCase):
    def test_fixed_homogeneous_kit_and_all_styles(self):
        facts=message_styles.commercial_facts(PRODUCT)
        self.assertEqual((facts['quantity'],facts['unit_cents'],facts['unit']),(5,798,'pote'))
        messages={message_styles.render(style,PRODUCT)[0] for style in message_styles.STYLES if style!='auto'}
        self.assertEqual(len(messages),5)
        for reply in messages:
            self.assertIn('R$ 39,90',reply)
            self.assertIn('R$ 7,98',reply)
            self.assertNotIn('Publicidade',reply)
            self.assertTrue(reply.endswith('COMPRE AQUI*\n'+LINK))
            self.assertEqual(reply.count(LINK),1)
        self.assertEqual(message_styles.render('auto',PRODUCT),message_styles.render('direct',PRODUCT))
        self.assertEqual(message_styles.commercial_facts({**PRODUCT,'price_cents':3993})['unit_cents'],799)

    def test_ambiguous_ranges_and_mixed_kits(self):
        for name in ('Kit com 5 peças diferentes','5 potes e 2 panelas','5 potes de 100 mL e 500 mL',
                     'Potes herméticos','Kit 5 potes ou 10 potes','2 pacotes com 100 fraldas',
                     '5 potes + colher','Kit com 5 potes, 1 colher','5 potes com 1 colher'):
            with self.subTest(name=name):
                self.assertIsNone(message_styles.commercial_facts({**PRODUCT,'name':name})['unit_cents'])
        for style in message_styles.STYLES:
            message,_=message_styles.render(style,{**PRODUCT,'maximum_price_cents':8990,'price_scope':'range_min'})
            self.assertIn('a partir de',message.casefold())
            self.assertNotIn('por a partir de',message.casefold())
            self.assertNotIn('R$ 7,98',message)
        self.assertIsNone(message_styles.commercial_facts({**PRODUCT,'price_scope':'unknown'})['unit_cents'])

    def test_ai_cannot_omit_quantity_or_specifications(self):
        examples=[
            (PRODUCT,'Potes herméticos'),
            ({**PRODUCT,'name':'Carregador USB-C de 65 W bivolt'},'Carregador USB-C'),
            ({**PRODUCT,'name':'Panela de pressão 4,5 L de aço inox'},'Panela de pressão'),
        ]
        for offer,short in examples:
            self.assertEqual(message_styles.presentation_title(offer,short),offer['name'])
        a,_=message_styles.render('interest',PRODUCT)
        b,_=message_styles.render('interest',PRODUCT,previous_opening=message_styles.opening_key(a))
        self.assertNotEqual(message_styles.opening_key(a),message_styles.opening_key(b))

    def test_native_short_titles_and_exact_body_caption(self):
        examples=(
            (BODY['name'],'Kit com 3 bodys femininos'),
            ('Kit 5 Potes Hermeticos Para Cozinha Organizadores Alimentos','Kit com 5 potes herméticos'),
            ('Carregador Turbo Rapido USB Tipo C 65w Smartphone','Carregador USB-C de 65 W'),
            ('Pacote 100 fraldas tamanho G','Pacote com 100 fraldas tamanho G'),
            ('Panela de pressão 4,5 L aço inox modelo XP500','Panela de pressão 4,5 L aço inox modelo XP500'),
        )
        for source,title in examples:
            with self.subTest(source=source):self.assertEqual(message_styles.native_title(source),title)
        self.assertEqual(message_styles.render('auto',BODY),(BODY_CAPTION,'Kit com 3 bodys femininos'))
        self.assertNotIn('23,67',message_styles.render('auto',{**BODY,'maximum_price_cents':8999})[0])
        for style in message_styles.STYLES:
            caption,title=message_styles.render(style,BODY)
            self.assertEqual(title,'Kit com 3 bodys femininos')
            self.assertNotIn('**',caption)
            self.assertNotIn('#publi',caption)
            self.assertEqual(caption.splitlines()[-1],LINK)


class OfferPreviewTest(TestCase):
    setUpClass=classmethod(Harness.setUpClass.__func__)
    setUp=Harness.setUp
    tearDown=Harness.tearDown
    account=Harness.account
    login=Harness.login
    call=Harness.call
    image=Harness.image
    product=Harness.product
    pro=Harness.pro

    def test_product_preview_isolated_with_one_ai_call_and_native_fallback(self):
        self.pro()
        uid,tid=self.a['localId'],self.ta
        tenant=self.repo.db.collection('tenants').document(tid)
        self.operations.save_integration(uid,tid,models.Integration(provider='shopee',app_id='fixture',secret='fixture'))
        tenant.collection('settings').document('offerAdvisor').set({
            'revision':uuid4().hex,'uses':{'messages':True},'budget_usd':1,
            'config':{'provider':'groq','model':'fixture','allow_paid':True,'input_price_million':1,'output_price_million':1},
            'encrypted':self.repo.vault.encrypt(tid+':offerAdvisor','fixture'),
        })
        path='/workspaces/'+tid+'/ai-center/workspace/product-preview'
        offer={**PRODUCT,'name':PRODUCT['name']+' uso doméstico','image_url':'https://cf.shopee.com.br/fixture'}
        with (patch('server.shopee.lookup',side_effect=lambda *_:dict(offer)) as shop,
              patch('server.shopee.fetch_image',return_value=self.image()),
              patch('server.selection_ai.provider_result',return_value=(
                 {'headline':PRODUCT['name'],'detail':''},[80,15])) as provider):
            native=self.call(path,{'url':LINK,'compare':True}).json()
            self.assertFalse(native['variants']['auto']['applied'])
            self.assertEqual(native['product']['unit_cents'],798)
            self.assertTrue(native['product']['photo'].startswith('data:image/jpeg;base64,'))
            self.assertEqual(native['product']['url'],LINK)
            provider.assert_not_called()
            assisted=self.call(path,{'url':LINK,'compare':True,'use_ai':True}).json()
            self.assertEqual(set(native['variants']),set(message_styles.STYLES))
            for style in message_styles.STYLES:
                self.assertTrue(assisted['variants'][style]['applied'],(style,assisted))
                for version in (assisted,native):
                    self.assertTrue(version['variants'][style]['message'].endswith('COMPRE AQUI*\n'+LINK))
                    self.assertNotRegex(version['variants'][style]['message'].casefold(),r'publi|comiss|disponibilidade')
            self.assertEqual(assisted['ai']['output_tokens'],15)
            provider.assert_called_once()
            provider.side_effect=ValueError('Resposta controlada inválida.')
            refused=self.call(path,{'url':LINK,'use_ai':True,'compare':True}).json()
            self.assertEqual(refused['variants'],native['variants'])
            self.assertTrue(refused['product']['unit_cents']==798)
            fallback=self.call(path,{'url':LINK,'use_ai':True,'manual_only':True,'manual_name':'Kit com 5 potes',
                                        'manual_price_cents':3990,'manual_quantity':5}).json()
            self.assertEqual(fallback['product']['source'],'preview_manual')
            self.assertIsNone(fallback['product']['unit_cents'])
            self.assertEqual(shop.call_count,3)
        for name in ('offers','productSnapshots','media'):
            self.assertEqual(list(tenant.collection(name).limit(1).stream()),[])
        self.assertEqual(self.call(path,{'url':'https://example.test/product/123/456'}).status_code,400)
        self.login(self.b)
        self.assertEqual(self.call(path,{'url':LINK}).status_code,404)

    def test_automation_preflight_is_read_only_and_blocks_missing_media(self):
        self.pro()
        uid,tid=self.a['localId'],self.ta
        self.operations.save_integration(uid,tid,models.Integration(provider='shopee',app_id='fixture',secret='fixture'))
        channel=PrivateBot(self.operations).save_connection(uid,tid,models.ChannelConnection(name='Simulador'))
        groups=Groups(self.operations)
        group=groups.save(uid,tid,GroupInput(name='Cozinha',connection_id=channel['id'],external_id='sandbox-offers',
                                       niche='Cozinha',start='00:00',end='00:00',all_day=True,interval_minutes=10))
        groups.configure_automation(uid,tid,group['id'],AutomationPreferences(expected_revision=group['revision'],
            niche='Cozinha',start='00:00',end='00:00',all_day=True,interval_minutes=10),'create')
        path='/workspaces/'+tid+'/group-automations/'+group['id']+'/preflight'
        item={**PRODUCT,'image_url':'https://cf.shopee.com.br/fixture'}
        with (patch('server.shopee.lookup',side_effect=lambda *_:dict(item)),
              patch('server.shopee.fetch_image',return_value=self.image()),
              patch('server.distribution.simulate_transport',return_value={'state':'simulated'}) as simulated):
            response=self.call(path,{'url':LINK})
            self.assertEqual(response.status_code,200,response.text)
            self.assertTrue(response.json()['passed'],response.text)
            self.assertIn(LINK,response.json()['message'])
            simulated.assert_called_once()
            self.assertEqual(simulated.call_args.args[0]['message'],response.json()['message'])
            item.pop('image_url')
            response=self.call(path,{'url':LINK}).json()
            self.assertFalse(response['passed'])
            self.assertEqual(next(step['status'] for step in response['steps'] if step['id']=='media'),'failed')
            self.assertEqual(simulated.call_count,1)
        jobs=self.repo.db.collection('distributionJobs').where(filter=firestore.FieldFilter('tenantId','==',tid))
        self.assertEqual(list(jobs.limit(1).stream()),[])

    def test_body_caption_matches_preview_and_simulated_transport(self):
        self.pro()
        uid,tid=self.a['localId'],self.ta
        self.operations.save_integration(uid,tid,models.Integration(provider='shopee',app_id='fixture',secret='fixture'))
        channel=PrivateBot(self.operations).save_connection(uid,tid,models.ChannelConnection(name='Simulador'))
        groups=Groups(self.operations)
        group=groups.save(uid,tid,GroupInput(name='Moda',connection_id=channel['id'],external_id='sandbox-offers',
                                            niche='Moda',start='00:00',end='00:00',all_day=True,interval_minutes=10))
        groups.configure_automation(uid,tid,group['id'],AutomationPreferences(expected_revision=group['revision'],
            niche='Moda',start='00:00',end='00:00',all_day=True,interval_minutes=10),'create')
        root='/workspaces/'+tid
        def lookup(*_):
            return {**BODY,'nicheEvidence':{'categoryLabel':'Moda feminina'},'image_url':'https://cf.shopee.com.br/fixture'}
        with (patch('server.shopee.lookup',side_effect=lookup),
              patch('server.shopee.fetch_image',return_value=self.image()),
              patch('server.distribution.simulate_transport',return_value={'state':'simulated'}) as simulated):
            preview=self.call(root+'/ai-center/workspace/product-preview',{'url':LINK}).json()
            self.assertEqual(preview['variants']['auto']['message'],BODY_CAPTION)
            result=self.call(root+'/group-automations/'+group['id']+'/preflight',{'url':LINK}).json()
            self.assertTrue(result['passed'],result)
            self.assertEqual(simulated.call_args.args[0]['message'],BODY_CAPTION)
