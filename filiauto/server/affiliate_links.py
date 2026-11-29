"""Generate and reuse Shopee tracking links under the operation's own credentials."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from . import shopee
from .repository import key, now
from .short_links import SHOP_HOSTS, SHORT_HOSTS, resolve

LINKS=re.compile(r'https?://[^\s<>\[\]"\x27]+',re.IGNORECASE)
LINK_SUFFIX=')*_~,.!?;:'


class AffiliateLinkError(ValueError):
    pass


def settings(tenant):
    return tenant.collection('settings').document('affiliateLinks')


def product_url(resolved):
    shop,item=shopee.product_ids(resolved)
    params=parse_qsl(urlsplit(resolved).query,max_num_fields=80)
    # Only forward listing/variant parameters, never tracking from another affiliate.
    query=urlencode([(name,value) for name,value in params if name.casefold() in {
        'modelid','model_id','variantid','variant_id','variationid','variation_id'}])
    return urlunsplit(('https','shopee.com.br',f'/product/{shop}/{item}',query,''))


def replace_link(message, previous, current):
    if not previous or previous==current:return message
    return LINKS.sub(lambda match:current+match[0][len(previous):]
                     if match[0].rstrip(LINK_SUFFIX)==previous else match[0],message)


class AffiliateLinks:
    def __init__(self, platform, tid):
        self.p=platform
        self.tid=tid
        self.tenant=platform.db.collection('tenants').document(tid)

    def convert(self, uid, url, *, resolved=None, reserve=None):
        if not url:return url
        try:host=urlsplit(url).hostname
        except ValueError:return url
        if host not in SHOP_HOSTS | SHORT_HOSTS:return url
        sub_id=(settings(self.tenant).get().to_dict() or {}).get('sub_id','')
        if not sub_id:return url
        connection_ref=self.tenant.collection('connections').document('shopee')
        connection=connection_ref.get().to_dict() or {}
        encrypted=connection.get('encrypted')
        if not encrypted:raise AffiliateLinkError('Conecte a Shopee para gerar o link de afiliado com o Sub ID ativo.')
        cache=self.tenant.collection('affiliateLinks')
        scope=key(encrypted)+':'+sub_id+':'
        reverse=cache.document(key(scope+'shared:'+url)).get().to_dict()
        if reverse:return url
        saved_input=cache.document(key(scope+'input:'+url)).get().to_dict() if not resolved else None
        if saved_input:return saved_input['url']
        try:
            canonical=product_url(resolved or resolve(url))
        except ValueError:
            raise AffiliateLinkError('Não foi possível identificar o produto para gerar o link de afiliado. Use o link completo da Shopee.') from None
        ref=cache.document(key(scope+'product:'+canonical))
        saved=ref.get().to_dict() or {}
        if saved.get('url'):
            if url!=canonical and not resolved:
                cache.document(key(scope+'input:'+url)).set({'url':saved['url'],'at':now()})
            return saved['url']
        from .shopee_gate import request_slot
        secret=json.loads(self.p.vault.decrypt(self.tid+':shopee',encrypted))
        try:
            with request_slot(self.p,uid,self.tid,encrypted,reserve=reserve):
                link=shopee.affiliate_link(canonical,sub_id,secret)
        except shopee.RequestWait:raise
        except ValueError as error:raise AffiliateLinkError(str(error)) from None
        if ((connection_ref.get().to_dict() or {}).get('encrypted')!=encrypted or
                (settings(self.tenant).get().to_dict() or {}).get('sub_id')!=sub_id):
            raise AffiliateLinkError('A integração mudou durante a conversão. Tente novamente.')
        batch=self.p.db.batch()
        batch.set(ref,{'url':link,'at':now()})
        batch.set(cache.document(key(scope+'shared:'+link)),{'at':now()})
        if url!=canonical:batch.set(cache.document(key(scope+'input:'+url)),{'url':link,'at':now()})
        batch.commit()
        return link

    def offer(self,uid,offer):
        url=offer.get('url','')
        trusted=offer.get('resolved_url') if offer.get('source')=='shopee' else None
        effective=self.convert(uid,url,resolved=trusted)
        message=self.text(uid,replace_link(offer.get('message') or '',url,effective),keep=effective)
        value={**offer,'message':message}
        if effective!=url:
            value.update(url=effective,original_url=offer.get('original_url') or url)
        return value

    def text(self,uid,message,*,keep=''):
        converted={}
        def rewrite(match):
            raw=match[0]
            url=raw.rstrip(LINK_SUFFIX)
            if url==keep:return raw
            if url not in converted:
                converted[url]=self.convert(uid,url)
            return converted[url]+raw[len(url):]
        return LINKS.sub(rewrite,message)
