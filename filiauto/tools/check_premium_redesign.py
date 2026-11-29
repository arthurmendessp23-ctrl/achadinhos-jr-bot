"""Chrome DOM acceptance against a local Vite preview and controlled API responses."""
import os
from datetime import datetime, timezone
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


BASE = os.environ.get('FILIAUTO_BROWSER_PREVIEW', 'http://127.0.0.1:18769')
TENANT = 'a' * 64
GROUP = 'b' * 32
STAMP = datetime.now(timezone.utc).isoformat()
NAMES = {'groq':'Groq','gemini':'Google Gemini','openai':'OpenAI','anthropic':'Anthropic Claude',
         'openrouter':'OpenRouter','deepseek':'DeepSeek','mistral':'Mistral','xai':'xAI',
         'ollama':'Ollama local','compatible':'Endpoint compatível com OpenAI'}
CONFIG = {'provider':'groq','model':'fixture','allow_paid':True,'mode':'econômico',
          'requests_month':None,'tokens_run':6000,'tokens_month':None}
COVERAGE = {'ready':2,'minutes':20,'target_minutes':120,'minimum_minutes':60,'critical_minutes':30}
ROUTINE = {'id':GROUP,'name':'Grupo de validação','registered':True,'mode':'automated','revision':'fixture',
           'channel':'simulation','settings':{'niche':'tecnologia','interval_minutes':10,'maximum_cents':100000000,
                                              'start':'08:00','end':'20:00'},
           'coverage':COVERAGE,'phase':'catalogue_error','pending':2,'sent':0,
           'message_engine':{'source':'ai_completed','provider':'groq','model':'fixture','at':STAMP}}
TEST = {'passed':True,'connected':True,'tasks':{'copy':{
    'steps':dict.fromkeys(('connection','generation','integration','validation'),'done'),
    'reason':'concluído','evidence':{'provider':'groq','model':'fixture','input_tokens':30,'output_tokens':10,'calls':1}}}}
STYLES={'auto':'Escolher automaticamente','natural':'Natural e chamativo','direct':'Promoção direta',
        'interest':'Desperta interesse','minimal':'Minimalista','spontaneous':'Espontâneo'}
LINK='https://shopee.com.br/product/123/456?utm_source=fixture'
SAMPLE={'product':{'name':'Kit com 5 potes herméticos','price_cents':3990,'quantity':5,'unit_cents':798,
                    'unit':'pote','price_scope':'single','source':'shopee','url':LINK,'specs':[]},
        'variants':{name:{'message':'*5 POTES POR R$ 39,90*\nR$ 7,98 por pote\n'+LINK,
                          'title':'Kit com 5 potes herméticos','applied':False} for name in STYLES}}


def fixtures():
    features=dict.fromkeys(('offers','arts','destinations','scout','automations','scout_automatic',
                            'distribution','ai','reports','integrations','custom_messages'),True)
    return {
        '/me':{'email':'fixture@example.test','workspaces':[{'tenant_id':TENANT,'role':'owner','display_name':'Operação de validação'}]},
        '/platform/status':{'owner':False,'mfa_required':False},
        '/policy':{'features':features},'/acquisition':{'financial_access':True,'selection':None},
        '/welcome':{'eligible':False,'status':'completed'},'/offers':[],'/history':[],
        '/library':{'all_total':0,'favorite_total':0},'/channels':[],'/integrations':[],
        '/overview':{'real_publications':0,'manual_pending':1,'automated_pending':2,'enabled_automations':1,
                     'scout_found_today':12,'groups':[{'id':GROUP,'name':ROUTINE['name'],'active':True,
                       'pending':2,'coverage_minutes':20,'phase':'catalogue_error'}],
                     'recent_activity':[{'id':'event','code':'scout_finished','at':STAMP,'queued':2,'group':ROUTINE['name']}]},
        '/group-automations':{'items':[ROUTINE]},'/destinations':{'items':[],'next_cursor':None},
        '/groups/'+GROUP+'/identity':{'name':ROUTINE['name'],'has_photo':False},
        '/groups/'+GROUP+'/operation':{'mode':'automated','revision':'fixture'},
        '/groups/'+GROUP+'/activity':{'phase':'catalogue_error','coverage':COVERAGE,'found':12,'eligible':4,
            'last_at':STAMP,'last_search':STAMP,'next_search':STAMP,'queued':2,'prepared':2,'sent':0,
            'last':{'queued':2},'reasons':{'Fora das preferências':2}},
        '/distribution/schedule':{'server_time':STAMP,'timezone':'America/Sao_Paulo','status':'scheduled',
                                  'slots':{},'next_id':None,'advance_ids':[],'interval_minutes':10},
        '/distribution':{'items':[],'next_cursor':None},'/links':{'items':[],'next_cursor':None},
        '/operational-diagnostics':{'backend':'ready','database':'responding','whatsapp':'simulation'},
        '/operational-logs':{'items':[],'next_cursor':None},
        '/studio/palettes':{'items':[],'revision':0},'/templates/arts':{'items':[],'next_cursor':None},
        '/brand':{'brand':'Marca de validação','color':'#7c3aed','secondary_color':'#eeaaff','logo_asset':None},
        '/results/shopee':{'coverage':'fixture','totals':{'orders':0},'breakdowns':{},'daily_utc':[],'operational':{}},
        '/billing':{'subscription':None,'invoices':[],'history':[],'usage':{},'entitlements':{'limits':{}}},
        '/billing/catalog':{'plans':[]},'/billing/history':{'items':[],'next_cursor':None},
        '/message-styles':{'style':None,'revision':0,'recommended':'auto',
          'options':[{'id':id,'name':name,'description':'Estilo de teste','example':'Fone Bluetooth'} for id,name in STYLES.items()]},
        '/ai-center/workspace/product-preview':SAMPLE,
        '/group-automations/'+GROUP+'/preflight':{'steps':[{'id':'publish','status':'done','text':'Transporte simulado concluído.'}],
                                                  'passed':True,'message':'Oferta de teste'},
        '/ai-center/workspace':{'names':NAMES,'providers':{name:{'configured':name=='groq'} for name in NAMES}|
             {'groq':{'configured':True,'config':CONFIG}},'active':CONFIG,'budget_usd':1,'revision':'fixture',
             'uses':{'messages':True,'selection':False},'legacy_provider':None,'runtime':{'status':'key_saved'}},
        '/ai-center/workspace/analyze':None,'/ai-center/workspace/full-test':TEST,
    }


def main():
    records=fixtures()
    errors=[]
    def reply(route):
        path=urlsplit(route.request.url).path.removeprefix('/api/v1').removeprefix('/workspaces/'+TENANT)
        if path in records:
            route.fulfill(json=records[path])
        else:
            route.fulfill(status=404,json={'detail':'Fixture indisponível.'})

    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel='chrome')
        page=browser.new_page()
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.route('**/api/v1/**',reply)
        routes={'/app':'Olá, Operação de validação','/app?area=automations':'Automações',
                '/app?area=scout':'Garimpo','/app?area=offers':'Ofertas manuais','/app?area=studio':'Criar arte',
                '/app?area=smartflow':'SmartFlow','/app?area=results':'Resultados','/app?area=destinations':'Meus grupos',
                '/app?area=ai':'Inteligência artificial','/app?area=brand':'Configurações','/conta/assinatura':'Minha conta'}
        for width in (1440,1024,390,360):
            page.set_viewport_size({'width':width,'height':900})
            for path,heading in routes.items():
                page.goto(BASE+path,wait_until='domcontentloaded')
                expect(page.get_by_role('heading',name=heading,exact=True).first).to_be_visible()
                expect(page.locator('.premium-heading-icon').first).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,path)
                if path=='/app':
                    expect(page.locator('.dashboard-kpi')).to_have_count(4)
                    expect(page.get_by_text('Fila reabastecida · +2 ofertas')).to_be_visible()
                    assert page.locator('.dashboard-kpi').first.evaluate("el=>getComputedStyle(el).backgroundImage==='none'")
                if path.endswith('automations'):
                    expect(page.locator('.automation-card')).to_contain_text('Falha no catálogo')
                    expect(page.locator('.automation-card progress')).to_have_attribute('value','20')
                if path.endswith('smartflow'):
                    expect(page.locator('.smartflow-pipeline li')).to_have_count(5)
            if width<761:
                page.goto(BASE+'/app')
                expect(page.locator('.sidebar').get_by_role('button',name='Início')).to_be_visible()
                page.get_by_role('button',name='Mais áreas').click()
                expect(page.get_by_role('dialog',name='Navegar no Filiauto')).to_be_visible()
                page.keyboard.press('Escape')

        page.goto(BASE+'/app?area=ai')
        provider=page.get_by_label('Provedor')
        for key,name in NAMES.items():
            provider.select_option(key)
            is_local=key=='ollama'
            if not is_local:
                page.locator('input[autocomplete=new-password]').fill('chave-ficticia-preservada')
            page.get_by_role('button',name='Como configurar Ollama?' if is_local else 'Como conseguir minha chave API?').click()
            dialog=page.get_by_role('dialog',name=name)
            expect(dialog).to_be_visible()
            expect(dialog.get_by_role('progressbar')).to_have_attribute('value','1')
            if key!='compatible':
                assert dialog.get_by_role('link',name='Documentação oficial').get_attribute('href').startswith('https://')
            dialog.get_by_role('button',name='Próximo').click()
            expect(dialog.get_by_role('progressbar')).to_have_attribute('value','2')
            dialog.get_by_role('button',name='Voltar').click()
            dialog.get_by_role('button',name='Já configurei' if is_local else 'Já tenho minha chave').click()
            expect(dialog).not_to_be_visible()
            if not is_local:
                expect(page.locator('input[autocomplete=new-password]')).to_have_value('chave-ficticia-preservada')
        page.reload()
        page.once('dialog',lambda dialog:dialog.accept())
        page.get_by_role('button',name='Testar funcionamento completo').click()
        expect(page.get_by_text('Teste completo aprovado — integração preparada para uso.')).to_be_visible()
        expect(page.get_by_text('IA FUNCIONANDO',exact=True)).not_to_be_visible()
        evidence={'at':STAMP,'details':{'provider':'groq','model':'fixture','task':'copy','input_tokens':30,'output_tokens':10}}
        records['/ai-center/workspace']['runtime']={'status':'working','last_success':evidence}
        page.get_by_role('button',name='Atualizar estado').click()
        expect(page.get_by_text('IA FUNCIONANDO',exact=True)).to_be_visible()
        expect(page.get_by_text('Groq / fixture',exact=False)).to_contain_text('40 tokens')
        failed={'at':STAMP,'details':{'provider':'groq','model':'fixture','task':'copy','outcome':'http','provider_code':503}}
        records['/ai-center/workspace']['runtime']={'status':'fallback','last_success':evidence,'latest':failed}
        page.get_by_role('button',name='Atualizar estado').click()
        expect(page.get_by_text('Fallback nativo',exact=True)).to_be_visible()
        expect(page.get_by_text('O provedor retornou HTTP 503',exact=True)).to_be_visible()
        preview=page.get_by_role('region',name='Teste sua mensagem com um produto real')
        preview.get_by_label('Link do produto').fill(LINK)
        preview.get_by_role('button',name='Gerar prévia').click()
        expect(preview.get_by_text('Gerado pelo motor nativo — sem IA · Prévia local')).to_be_visible()
        expect(preview.get_by_text('R$ 7,98 por pote',exact=True).first).to_be_visible()
        preview.get_by_role('button',name='Comparar estilos').click()
        for name in list(STYLES.values())[1:]:
            expect(preview.locator('.offer-preview-styles').get_by_text(name,exact=True)).to_be_visible()
        page.goto(BASE+'/app?area=automations')
        page.get_by_text('Testar antes de ativar',exact=True).click()
        page.get_by_label('Link da Shopee').fill(LINK)
        page.get_by_role('button',name='Executar teste',exact=True).click()
        expect(page.get_by_text('Transporte simulado concluído.',exact=False)).to_be_visible()
        page.goto(BASE+'/')
        expect(page.locator('.landing-premium')).to_be_visible()
        expect(page.locator('.landing-glow')).not_to_be_visible()
        page.goto(BASE+'/app?area=scout')
        page.get_by_role('button',name='Encontrar ofertas').click()
        expect(page.get_by_text('Fixture indisponível.',exact=True)).to_be_visible()
        browser.close()
    assert not errors,errors
    print(f'{len(routes)} rotas em 4 larguras, {len(NAMES)} tutoriais e teste completo verificados no Chrome.')


if __name__=='__main__':
    main()
