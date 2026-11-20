"""Private lifecycle contracts; synthetic events never prove real account pairing."""
import base64
from io import BytesIO
from datetime import timedelta
import unittest
from unittest.mock import patch
from PIL import Image
from google.cloud import firestore
from tests import test_platform as h
from server.web_whatsapp import WebWhatsApp,Connect,Change
from server.groups import Groups,GroupInput
from server.repository import AccessDenied,now


class WebWhatsAppTest(unittest.TestCase):
    setUpClass=classmethod(h.PlatformTest.setUpClass.__func__)
    setUp=h.PlatformTest.setUp
    account=h.PlatformTest.account;login=h.PlatformTest.login;call=h.PlatformTest.call;image=h.PlatformTest.image
    def tearDown(self):
        for row in self.repo.db.collection('webSessions').where(filter=firestore.FieldFilter('tenantId','==',self.ta)).stream():row.reference.update({'active':False})
        h.PlatformTest.tearDown(self)
    def service(self):return WebWhatsApp(self.operations)
    def connect(self):return self.service().connect(self.a['localId'],self.ta,Connect(unofficial_accepted=True))
    def event(self,connection,**event):self.service().event({'key':self.ta+':'+connection['id'],'revision':connection['revision'],**event})
    def test_consent_role_csrf_quota_and_cross_tenant(self):
        root='/workspaces/'+self.ta+'/whatsapp-web/connect'
        self.assertEqual(self.call(root,{}).status_code,400)
        self.assertEqual(self.client.post('/api/v1'+root,json={'unofficial_accepted':True}).status_code,403)
        self.repo.db.collection('tenants').document(self.ta).update({'limits':{'channel_connections':1}})
        conn=self.connect()
        with self.assertRaises(ValueError):self.connect()
        with self.assertRaises(AccessDenied):self.service().state(self.b['localId'],self.tb,conn['id'])
        self.repo.db.collection('tenants').document(self.ta).collection('members').document(self.a['localId']).update({'role':'operator'})
        with self.assertRaises(AccessDenied):self.service().state(self.a['localId'],self.ta,conn['id'])

    def test_qr_is_private_encrypted_expiring_png_not_json_secret(self):
        conn=self.connect();buffer=BytesIO();Image.new('RGB',(4,4),'white').save(buffer,format='PNG')
        png=buffer.getvalue();encoded='data:image/png;base64,'+base64.b64encode(png).decode()
        self.event(conn,state='qr',qr=encoded)
        response=self.call('/workspaces/'+self.ta+'/whatsapp-web/'+conn['id'],method='GET')
        self.assertEqual(response.status_code,200);self.assertIs(response.json()['qr'],True)
        self.assertNotIn(encoded,response.text)
        ref=self.service().ref(self.a['localId'],self.ta,conn['id']);stored=ref.get().to_dict()
        self.assertNotIn(encoded,str(stored))
        image=self.call('/workspaces/'+self.ta+'/whatsapp-web/'+conn['id']+'/qr',method='GET')
        self.assertEqual(image.content,png);self.assertEqual(image.headers['cache-control'],'no-store')
        ref.update({'observedAt':now()-timedelta(seconds=60)})
        self.assertFalse(self.service().state(self.a['localId'],self.ta,conn['id'])['qr'])
        self.assertEqual(self.call('/workspaces/'+self.ta+'/whatsapp-web/'+conn['id']+'/qr',method='GET').status_code,404)

    def test_real_group_binding_is_inventory_scoped_and_never_simulation(self):
        conn=self.connect();self.event(conn,state='connected',number='+5500000000000',groups=[{'id':'123456789@g.us','name':'Grupo de contrato'}])
        groups=Groups(self.operations)
        eligible=groups.eligible(self.a['localId'],self.ta,conn['id'])
        self.assertFalse(eligible[0]['simulated'])
        data=GroupInput(connection_id=conn['id'],external_id=eligible[0]['id'],name='Meu grupo',niche='Casa')
        saved=groups.save(self.a['localId'],self.ta,data)
        record=self.repo.db.collection('tenants').document(self.ta).collection('destinations').document(saved['id']).get().to_dict()
        self.assertEqual(record['channel'],'whatsapp_group');self.assertEqual(record['address'],'123456789@g.us')
        self.assertFalse(saved['simulated'])
        with self.assertRaises(ValueError):groups.save(self.a['localId'],self.ta,data.model_copy(update={'external_id':'999999999@g.us'}))
        with self.assertRaises(ValueError):groups.save(self.a['localId'],self.ta,data.model_copy(update={'enabled':True,'consent':True,'expected_revision':saved['revision']}),saved['id'])

    def test_group_avatar_is_private_and_tracks_synced_name(self):
        conn=self.connect()
        group_id='123456789@g.us'
        url='https://pps.whatsapp.net/picture?fixture=1'
        self.event(conn,state='connected',groups=[{'id':group_id,'name':'Nome sincronizado'}],photos={group_id:url})
        saved=Groups(self.operations).save(self.a['localId'],self.ta,GroupInput(connection_id=conn['id'],external_id=group_id,name='Nome anterior',niche='Casa'))
        root='/workspaces/'+self.ta
        destination=root+'/groups/'+saved['id']
        identity=self.call(destination+'/identity',method='GET')
        self.assertEqual(identity.json()['name'],'Nome sincronizado')
        self.assertTrue(identity.json()['has_photo'])
        self.assertNotIn(url,self.call(root+'/whatsapp-web/'+conn['id'],method='GET').text)
        with patch('server.group_photos.fetch_cdn_image',return_value=self.image()) as fetch:
            thumbnail=self.call(destination+'/avatar',method='GET')
            self.assertEqual(thumbnail.status_code,200)
            self.assertIn('no-store',thumbnail.headers['cache-control'])
            self.assertEqual(thumbnail.headers['content-type'],'image/png')
            fetch.assert_called_once()
            denied=self.call('/workspaces/'+self.tb+'/groups/'+saved['id']+'/avatar',method='GET')
            self.assertEqual(denied.status_code,404)
            self.event(conn,state='connected',groups=[{'id':group_id,'name':'Nome sincronizado'}],photos={group_id:'https://whatsapp.net.example.test/private'})
            self.assertEqual(self.call(destination+'/avatar',method='GET').status_code,404)
            fetch.assert_called_once()

    def test_disconnect_fences_late_events_and_reconnect_keeps_separate_identity(self):
        conn=self.connect();uid=self.a['localId']
        self.event(conn,state='connected',number='+5500000000000',groups=[])
        changed=self.service().change(uid,self.ta,conn['id'],Change(action='disconnect',expected_revision=conn['revision']))
        self.event(conn,state='qr',qr='data:image/png;base64,YQ==')
        self.assertEqual(self.service().state(uid,self.ta,conn['id'])['status'],'disconnecting')
        self.event(changed,state='disconnected')
        self.assertEqual(self.service().state(uid,self.ta,conn['id'])['status'],'disconnected')
        reconnected=self.service().connect(uid,self.ta,Connect(unofficial_accepted=True,connection_id=conn['id'],expected_revision=changed['revision']))
        self.assertEqual(conn['id'],reconnected['id']);self.assertNotEqual(conn['revision'],reconnected['revision'])

    def test_suspension_revocation_and_provider_changes_deny_events(self):
        conn=self.connect();ref=self.service().ref(self.a['localId'],self.ta,conn['id'])
        from server.private_bot import PrivateBot
        from server.models import ChannelConnection
        with self.assertRaises(ValueError):PrivateBot(self.operations).save_connection(self.a['localId'],self.ta,ChannelConnection(name='Não substituir',expected_revision=conn['revision']),conn['id'])
        self.repo.db.collection('tenants').document(self.ta).update({'status':'suspended'})
        with self.assertRaises(AccessDenied):self.event(conn,state='connected',number='+5500000000000',groups=[])
        self.assertEqual(ref.get().to_dict()['status'],'connecting')
