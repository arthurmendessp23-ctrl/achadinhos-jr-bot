"""Focused DOM acceptance; no screenshots or external calls. Synthetic account only."""
from uuid import uuid4
from hashlib import sha256
from playwright.sync_api import sync_playwright,expect
from check_v2 import BASE,AUTH,call


def main():
    uid=None
    expect.set_options(timeout=30000)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome')
            context=browser.new_context(viewport={'width':1440,'height':1000})
            page=context.new_page();errors=[]
            page.on('pageerror',lambda _:errors.append('javascript_error'))
            if '--app-only' not in __import__('sys').argv:
                page.goto(BASE+'/demo')
                nav=page.get_by_role('navigation',name='Demonstração',exact=True)
                nav.get_by_role('button',name='Ofertas',exact=True).click()
                page.get_by_role('button',name='Usar links de exemplo',exact=True).click()
                page.get_by_role('button',name='Processar links',exact=True).click()
                # Navigation must not own or interrupt backend processing.
                page.reload();nav.get_by_role('button',name='Ofertas',exact=True).click()
                add=page.get_by_role('button',name='Adicionar à fila',exact=True)
                expect(add).to_have_count(3,timeout=90000)
                add.first.click(timeout=30000)
                page.get_by_role('button',name='Enviar próxima',exact=True).click()
                expect(page.get_by_text('Publicação simulada',exact=False)).to_be_visible(timeout=90000)
                nav.get_by_role('button',name='Criar arte',exact=True).click()
                page.get_by_role('combobox',name='Produto da arte demonstrativa').select_option(index=1)
                page.get_by_role('button',name='Gerar PNG',exact=True).click()
                download=page.get_by_role('link',name='Baixar PNG',exact=True)
                expect(download).to_be_visible(timeout=90000)
                response=page.request.get(BASE+download.get_attribute('href'))
                assert response.ok and response.body().startswith(b'\x89PNG\r\n\x1a\n')
                page.set_viewport_size({'width':390,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                second=browser.new_context();other=second.new_page();other.goto(BASE+'/demo')
                expect(other.get_by_role('heading',name='Sua operação',exact=True)).to_be_visible()
                assert other.request.get(BASE+'/api/v1/demo/state').json()['products']==[]
                second.close()

            email='operating-dom-'+uuid4().hex+'@example.test';password='Senha sintetica operacao Filiauto'
            call(BASE+'/api/v1/auth/register',{'email':email,'password':password,'password_confirmation':password,'display_name':'Pessoa sintética operacional','terms_accepted':True},{'Origin':BASE})
            account=call(AUTH+'signInWithPassword?key=emulator',{'email':email,'password':password,'returnSecureToken':True});uid=account['localId'];tid=sha256(uid.encode()).hexdigest()
            call(AUTH+'update?key=emulator',{'localId':uid,'emailVerified':True},{'Authorization':'Bearer owner'})
            assert page.request.post(BASE+'/api/v1/auth/login',data={'email':email,'password':password},headers={'Origin':BASE}).ok
            page.goto(BASE+'/')
            public_nav=page.get_by_role('navigation',name='Site público')
            page.set_viewport_size({'width':1440,'height':900})
            expect(public_nav.get_by_role('link',name='Minha operação')).to_be_visible()
            expect(page.get_by_role('heading',name='Filiauto, a melhor plataforma para afiliados')).to_be_visible()
            expect(page.get_by_role('link',name='Experimentar o Filiauto')).to_have_attribute('href','/demo')
            def verify_landing():
                assert page.evaluate("""() => {
                    const blocks = [...document.querySelectorAll('.landing-header,.landing-showcase,.landing-features,.landing-plans')];
                    const rects = blocks.map(block => block.getBoundingClientRect());
                    return rects.length === 4 && rects.every(rect =>
                        Math.abs(rect.left + rect.right - document.documentElement.clientWidth) < 3 &&
                        Math.abs(rect.width - rects[0].width) < 3);
                }""")
            verify_landing()
            artwork=page.get_by_alt_text('Arte demonstrativa de tênis esportivo gerada pelo Filiauto')
            artwork.scroll_into_view_if_needed()
            assert artwork.evaluate('image=>image.decode().then(()=>image.naturalWidth===1080&&image.naturalHeight===1080)')
            page.evaluate('scrollTo(0,0)')
            page.emulate_media(reduced_motion='reduce')
            page.get_by_role('button',name='WhatsApp',exact=True).click()
            expect(page.get_by_role('button',name='WhatsApp',exact=True)).to_have_attribute('aria-pressed','true')
            page.set_viewport_size({'width':390,'height':844})
            verify_landing()
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            page.set_viewport_size({'width':1440,'height':900})
            page.reload()
            expect(public_nav.get_by_role('link',name='Minha operação')).to_be_visible()
            page.goto(BASE+'/entrar')
            page.wait_for_url(BASE+'/app')
            expect(page.get_by_role('button',name='Primeiros passos')).to_have_count(0)
            root=BASE+'/api/v1/workspaces/'+tid
            headers={'Origin':BASE}
            connection=page.request.post(root+'/channels',data={'name':'Conexão sintética DOM'},headers=headers)
            assert connection.ok
            group=page.request.post(root+'/groups',data={'connection_id':connection.json()['id'],'external_id':'sandbox-offers','name':'Grupo DOM Casa','niche':'Casa','start':'00:00','end':'23:59'},headers=headers)
            assert group.ok
            page.goto(BASE+'/app?area=offers')
            navigation=page.get_by_role('navigation',name='Ofertas manuais')
            expect(navigation.get_by_role('button')).to_have_count(3)
            expect(navigation.get_by_role('button',name='Ler links')).to_have_attribute('aria-pressed','true')
            navigation.get_by_role('button',name='Histórico').click()
            expect(page.get_by_role('heading',name='Histórico de envios')).to_be_visible()
            expect(navigation.get_by_role('button',name='Histórico')).to_have_attribute('aria-pressed','true')
            navigation.get_by_role('button',name='Enviar ofertas').click()
            expect(page.get_by_role('heading',name='Próximas ofertas')).to_be_visible()
            navigation.get_by_role('button',name='Ler links').click()
            for width,columns in ((1440,3),(390,1)):
                page.set_viewport_size({'width':width,'height':900})
                assert navigation.evaluate('element=>getComputedStyle(element).gridTemplateColumns.split(" ").length')==columns
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            page.set_viewport_size({'width':1440,'height':900})
            expect(page.get_by_role('combobox',name='Grupo de destino',exact=True)).to_have_count(0)
            page.get_by_label('Cole seus links de afiliado, um por linha',exact=True).fill('https://shopee.com.br/product/1/2?affiliate=preservado\ninvalid-link')
            page.get_by_role('button',name='Ler produtos',exact=True).click()
            expect(page.get_by_text('1 links não aceitos',exact=True)).to_be_visible()
            page.locator('summary[aria-label="Ações do produto"]').first.click(timeout=30000)
            page.get_by_role('button',name='Informar dados',exact=True).click(timeout=30000)
            row=page.locator('.operating-product').first
            row.get_by_label('Nome',exact=True).fill('Produto corrigido no próprio fluxo')
            row.get_by_label('Preço (R$)',exact=True).fill('19.90')
            row.get_by_role('button',name='Salvar oferta',exact=True).click()
            expect(row.get_by_text('Produto corrigido no próprio fluxo',exact=True)).to_be_visible()
            page.get_by_role('button',name='Preparar para envio').click()
            page.get_by_role('combobox',name='Grupo de destino',exact=True).select_option(group.json()['id'])
            page.get_by_role('button',name='Adicionar à fila deste grupo',exact=True).click()
            def verify_vertical_operation():
                assert page.evaluate("""() => {
                    const main = document.querySelector('.operation-summary').getBoundingClientRect();
                    const list = document.querySelector('.operation-queue').getBoundingClientRect();
                    return main.bottom <= list.top && Math.abs(main.left - list.left) < 2 &&
                        Math.abs(main.width - list.width) < 2;
                }""")
            page.locator('.operation-summary').wait_for()
            verify_vertical_operation()
            page.get_by_role('button',name='Iniciar envio',exact=True).click()
            page.wait_for_function("async(root)=>{const r=await fetch(root+'/distribution');return (await r.json()).items.some(j=>j.state==='simulated')}",arg='/api/v1/workspaces/'+tid,timeout=45000)
            page.reload()
            expect(page.locator('.operating-product').first.get_by_text('Produto corrigido no próprio fluxo',exact=True)).to_be_visible()
            assert page.request.get(BASE+'/api/v1/workspaces/'+tid+'/links').json()['items'][0]['product']['url']=='https://shopee.com.br/product/1/2?affiliate=preservado'
            page.goto(BASE+'/app?area=automations&group='+group.json()['id'])
            expect(page.get_by_role('button',name='Editar preferências',exact=True)).to_be_visible()
            expect(page.get_by_role('button',name='Iniciar automação',exact=True)).to_be_visible()
            expect(page.get_by_role('heading',name='Atividade automática')).to_be_visible()
            for width in (1440,390):
                page.set_viewport_size({'width':width,'height':900})
                verify_vertical_operation()
            page.set_viewport_size({'width':1440,'height':900})
            expect(page.get_by_text('Produto corrigido no próprio fluxo',exact=True)).to_have_count(0)
            page.goto(BASE+'/app?area=integrations')
            expect(page.get_by_role('button',name='Conectar WhatsApp',exact=True)).to_be_visible()
            expect(page.get_by_role('link',name='Conectar pela API oficial')).to_have_count(0)
            page.goto(BASE+'/app?area=brand&panel=messages')
            preference=page.request.get(root+'/message-preference').json()
            if not preference['enabled']:
                expect(page.get_by_role('link',name='Ver opções do Pro')).to_be_visible()
                catalog=page.request.get(root+'/billing/catalog').json()['plans']
                pro=next(plan for plan in catalog if plan['access_type']!='free' and plan['trial_days']>0)
                checkout=page.request.post(root+'/billing/checkout',headers=headers,data={
                    'plan_id':pro['id'],'plan_version':pro['version'],'interval':'monthly','request_key':uuid4().hex})
                assert checkout.ok,checkout.status
                page.reload()
            editor=page.get_by_role('textbox',name='Seu modelo')
            editor.fill('Oferta do painel: *{nome}*\nDe ~{preco_original}~\n{link}')
            expect(page.get_by_label('Prévia da mensagem').locator('strong',has_text='Fone de ouvido')).to_be_visible()
            expect(page.get_by_label('Prévia da mensagem').locator('s')).to_have_text('R$ 89,90')
            page.get_by_role('button',name='Salvar modelo',exact=True).click()
            expect(page.get_by_text('Modelo salvo para os próximos envios.')).to_be_visible()
            page.reload()
            expect(editor).to_have_value('Oferta do painel: *{nome}*\nDe ~{preco_original}~\n{link}')
            page.set_viewport_size({'width':390,'height':844})
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            page.goto(BASE+'/app?area=results')
            expect(page.locator('.results-kpis section')).to_have_count(4)
            expect(page.get_by_role('heading',name='Evolução das comissões',exact=True)).to_be_visible()
            expect(page.get_by_role('heading',name='Produtos mais vendidos',exact=True)).to_be_visible()
            for width in (1440,390):
                page.set_viewport_size({'width':width,'height':900})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
            assert not errors
            browser.close()
        print('DOM app OK: lote parcial, correção inline, persistência após recarga, fila no grupo, WhatsApp sem Meta, Resultados desktop/mobile. Sem integrações externas.' if '--app-only' in __import__('sys').argv else 'DOM completo OK: demo isolada/PNG, ofertas, integrações e Resultados desktop/mobile. Sem integrações externas.')
    finally:
        if uid:call(AUTH+'update?key=emulator',{'localId':uid,'disableUser':True},{'Authorization':'Bearer owner'})


if __name__=='__main__':main()
