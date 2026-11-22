"""Tenant-owned default and group-specific promotional copy."""
import re

from fastapi import Depends
from google.cloud import firestore
from pydantic import Field

from .models import Command
from .repository import AccessDenied, now
from .operations import identifier, promotional_message

DEFAULT_BODY = '🔥 *{chamada}*\n🛍️ *{nome}*\n\nDe ~{preco_original}~\nPor *{preco}*\n\n🛒 *COMPRE AQUI*\n{link}\n\n⚠️ Preço e disponibilidade podem mudar a qualquer momento.'
PREVIOUS_DEFAULT_BODY = DEFAULT_BODY + '\nLink de afiliado.'
SAMPLE = {'name':'Fone de ouvido','price_cents':3990,'description':'Fone sem fio com estojo',
          'url':'https://s.shopee.com.br/exemplo','source':'shopee',
          'conditions':{'confirmed':True,'previous_price_cents':8990,'coupon_code':''}}


class DraftTemplate(Command):
    body: str | None = Field(default=None,max_length=2000)
    revision: int = Field(default=0,ge=0)


def validate_body(body):
    from .templates import VARIABLES
    tokens=re.findall(r'\{([^{}]*)\}',body)
    remainder=re.sub(r'\{[^{}]*\}','',body)
    if set(tokens)-VARIABLES or '{' in remainder or '}' in remainder:
        raise ValueError('Use somente as variáveis do editor.')
    if 'link' not in tokens:
        raise ValueError('Inclua a variável {link} no modelo de mensagem.')


def current_body(body):
    return DEFAULT_BODY if body==PREVIOUS_DEFAULT_BODY else body


class MessagePreferences:
    def __init__(self,platform):
        self.p=platform
        self.db=platform.db

    def ref(self,tid,group):
        return self.db.collection('tenants').document(tid).collection('messagePreferences').document(identifier(group) if group else 'default')

    def enabled(self,tid,tx=None):
        return self.p.features(tid,tx)['features'].get('custom_messages',False)

    def state(self,uid,tid,group='',tx=None):
        self.p.require(uid,tid,'offers',owner=True,tx=tx)
        if group:
            tenant=self.db.collection('tenants').document(tid)
            self.p.require(uid,tid,'destinations',owner=True,tx=tx)
            group_data=tenant.collection('destinations').document(identifier(group)).get(transaction=tx).to_dict()
            if not group_data or group_data.get('status')=='archived':raise AccessDenied
        enabled=self.enabled(tid,tx)
        record=(self.ref(tid,group).get(transaction=tx).to_dict() or {}) if enabled else {}
        inherited=(self.ref(tid,'').get(transaction=tx).to_dict() or {}).get('body') if enabled and group else None
        if enabled and group and not record and group_data.get('message_template'):
            from .models import Destination
            previous=group_data['message_template']
            if previous!=Destination(name='Padrão').message_template:
                record={'body':previous}
        return {'enabled':enabled,'body':current_body(record.get('body')),'revision':record.get('revision',0),
                'default':DEFAULT_BODY,'inherited':current_body(inherited)}

    def save(self,uid,tid,group,data):
        self.p.require(uid,tid,'custom_messages',owner=True,write=True)
        body=current_body(data.body.strip()) if data.body else None
        if body is not None:validate_body(body)
        @firestore.transactional
        def update(tx):
            self.p.require(uid,tid,'custom_messages',owner=True,write=True,tx=tx)
            state=self.state(uid,tid,group,tx)
            if state['revision']!=data.revision:raise ValueError('O modelo mudou em outra sessão. Reabra antes de salvar.')
            tx.set(self.ref(tid,group),{'body':body,'revision':data.revision+1,'updatedAt':now(),'actor':uid})
            return {**state,'body':body,'revision':data.revision+1}
        return update(self.db.transaction())

    def render(self,tid,offer,tx=None,*,group='',legacy_body=None):
        from .templates import render_message
        if self.enabled(tid,tx):
            override=self.ref(tid,group).get(transaction=tx).to_dict() if group else None
            default=self.ref(tid,'').get(transaction=tx).to_dict() or {}
            body=(override or {}).get('body') or (legacy_body if override is None else None) or default.get('body')
            if body:
                try:return render_message(body,offer)
                except ValueError:pass  # Oversized legacy models must not stall offer creation.
        return promotional_message(offer)


def install(app,current_session):
    def service():return MessagePreferences(app.state.repository)
    @app.get('/api/v1/workspaces/{tid}/message-preference')
    def get(tid:str,group:str='',session=Depends(current_session)):
        return service().state(session['uid'],tid,group)
    @app.put('/api/v1/workspaces/{tid}/message-preference')
    def save(tid:str,data:DraftTemplate,group:str='',session=Depends(current_session)):
        return service().save(session['uid'],tid,group,data)
    @app.post('/api/v1/workspaces/{tid}/message-preference/preview')
    def preview(tid:str,data:DraftTemplate,session=Depends(current_session)):
        from .templates import render_message
        app.state.repository.require(session['uid'],tid,'custom_messages',owner=True)
        if data.body is None:return {'message':promotional_message(SAMPLE)}
        validate_body(data.body)
        return {'message':render_message(data.body,SAMPLE)}
