"""Local browser acceptance for the Pro centre, with a synthetic account."""
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from check_v2 import AUTH, BASE, call


def main():
    uid = None
    headers = {'Origin': BASE}
    email = f'automations-dom-{uuid4().hex}@example.test'
    password = 'Senha sintetica central Filiauto'
    expect.set_options(timeout=20000)
    try:
        call(BASE+'/api/v1/auth/register', {
            'email': email, 'password': password, 'password_confirmation': password,
            'display_name': 'Pessoa sintética da central', 'terms_accepted': True,
        }, headers)
        account = call(AUTH+'signInWithPassword?key=emulator', {
            'email': email, 'password': password, 'returnSecureToken': True,
        })
        uid = account['localId']
        root = BASE+'/api/v1/workspaces/'+sha256(uid.encode()).hexdigest()
        call(AUTH+'update?key=emulator', {'localId': uid, 'emailVerified': True}, {'Authorization': 'Bearer owner'})
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            print('Relógio Chromium:',page.evaluate("""() => ({
                fuso: Intl.DateTimeFormat().resolvedOptions().timeZone,
                utc: new Date().toISOString(),
                saoPaulo: new Date().toLocaleTimeString('pt-BR',{timeZone:'America/Sao_Paulo'})
            })"""))
            errors = []
            page.on('pageerror', lambda _: errors.append('erro de JavaScript'))
            page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(BASE+'/') else route.abort())
            session = page.request.post(BASE+'/api/v1/auth/login', headers=headers, data={'email': email, 'password': password})
            assert session.ok
            center = BASE+'/app?area=automations'
            page.goto(BASE+'/entrar')
            page.wait_for_url(BASE+'/app')
            page.get_by_role('button', name='Pular apresentação').click()
            page.goto(center)
            expect(page.get_by_role('link', name='Ver Filiauto Pro')).to_be_visible()
            assert page.request.get(root+'/group-automations').status == 404
            plans = page.request.get(root+'/billing/catalog').json()['plans']
            pro = next(plan for plan in plans if plan['access_type'] != 'free' and plan['trial_days'] > 0)
            checkout = page.request.post(root+'/billing/checkout', headers=headers, data={
                'plan_id': pro['id'], 'plan_version': pro['version'], 'interval': 'monthly',
                'request_key': uuid4().hex,
            })
            assert checkout.ok
            names = ['Cozinha DOM', 'Tecnologia DOM', 'Moda DOM']
            groups = []
            for name in names:
                channel = page.request.post(root+'/channels', headers=headers, data={'name': name})
                assert channel.ok
                group = page.request.post(root+'/groups', headers=headers, data={
                    'connection_id': channel.json()['id'], 'external_id': 'sandbox-offers', 'name': name,
                    'niche': name.split()[0],
                })
                assert group.ok
                groups.append(group.json()['id'])
            page.reload()
            cards = page.locator('.automation-card')
            add = page.get_by_role('button', name='Adicionar automação')
            for group_id, name, interval in zip(groups, names, (5, 15, 10)):
                add.click()
                page.get_by_label('Grupo de destino').select_option(group_id)
                page.get_by_label('Nicho dos produtos').select_option('Casa e cozinha' if interval==5 else name.split()[0])
                page.get_by_label('Intervalo entre publicações').select_option(str(interval))
                if interval==5:
                    page.get_by_label('Horário inicial').fill('09:00')
                    page.get_by_label('Horário final').fill('21:00')
                elif interval==10:
                    page.get_by_label('Permitir publicações 24 horas').check()
                    expect(page.get_by_label('Horário inicial')).to_have_count(0)
                page.get_by_role('button', name='Criar automação').click()
                card = cards.filter(has_text=name)
                expect(card.get_by_role('button', name='Iniciar automação')).to_be_visible()
                card.get_by_role('button', name='Iniciar automação').click()
                expect(card.get_by_role('button', name='Pausar automação')).to_be_visible()
            for width in (1440, 390):
                page.set_viewport_size({'width': width, 'height': 900})
                expect(cards).to_have_count(3)
                assert page.evaluate('''() => {
                    const cards = [...document.querySelectorAll('.automation-card')].map(el => el.getBoundingClientRect());
                    return document.documentElement.scrollWidth <= innerWidth+1 &&
                        cards.every((card, i) => i === 0 || card.top >= cards[i-1].bottom);
                }''')
            if '--restart-backend' in sys.argv:
                compose = ['docker', 'compose', '-f', 'filiauto/compose.yaml']
                cwd = Path(__file__).resolve().parents[2]
                run([*compose, 'restart', 'backend'], cwd=cwd, check=True)
                run([*compose, 'up', '-d', '--no-deps', '--wait', 'backend'], cwd=cwd, check=True)
            page.goto(center)
            expect(page.get_by_role('button', name='Pausar automação')).to_have_count(3)
            expect(cards.filter(has_text=names[0]).get_by_text('09:00–21:00',exact=True)).to_be_visible()
            expect(cards.filter(has_text=names[2]).get_by_text('24 horas',exact=True)).to_be_visible()
            assert [cards.filter(has_text=name).inner_text().count(f'A cada {n} min')
                    for name, n in zip(names, (5, 15, 10))] == [1, 1, 1]
            for name in names:
                card = cards.filter(has_text=name)
                card.get_by_role('button', name='Pausar automação').click()
                expect(card.get_by_role('button', name='Iniciar automação')).to_be_visible()
            draft=page.request.post(root+'/offers',headers=headers,data={
                'name':'Frigideira do catálogo simulado','price_cents':4990,'url':'https://shopee.com.br/product/1/42',
            })
            assert draft.ok
            def catalogue(route):
                assert route.request.post_data_json['niche']=='Casa e cozinha'
                route.fulfill(json={'items':[{'id':'catalogue-fixture','name':'Frigideira do catálogo simulado','price_cents':4990,
                    'product_url':'https://shopee.com.br/product/1/42'}],'next':None,'cached':False})
            page.route('**/scout/discover',catalogue)
            page.route('**/scout/approve',lambda route:route.fulfill(json={'results':[{'offer_id':draft.json()['id']}]}))
            page.goto(BASE+'/app?area=scout')
            page.get_by_label('Nicho dos produtos').select_option('Casa e cozinha')
            page.get_by_role('button',name='Encontrar ofertas').click()
            expect(page.get_by_role('heading',name='Frigideira do catálogo simulado')).to_be_visible()
            page.get_by_role('button',name='Adicionar oferta',exact=True).click()
            page.get_by_role('link',name='Abrir Ofertas manuais').click()
            expect(page.get_by_text('Frigideira do catálogo simulado',exact=True)).to_be_visible()
            page.goto(center)
            cards.filter(has_text=names[0]).get_by_label('Ações de '+names[0]).click()
            page.get_by_role('link', name='Visualizar fila').click()
            expect(page.get_by_role('link', name='Todas as automações')).to_be_visible()
            expect(page.get_by_role('button', name='Embaralhar')).to_be_disabled()
            page.get_by_role('link', name='Visualizar histórico').click()
            expect(page.get_by_role('link', name='Visualizar fila')).to_be_visible()
            assert 'group='+groups[0] in page.url and 'view=history' in page.url
            for title in ('Panela sintética', 'Frigideira sintética', 'Chaleira sintética'):
                offer=page.request.post(root+'/offers',headers=headers,data={'name':title,'price_cents':3900})
                assert offer.ok
                job=page.request.post(root+'/distribution',headers=headers,data={
                    'offer_id':offer.json()['id'],'destination_id':groups[0],'stage_only':True,
                })
                assert job.ok
            page.goto(BASE+'/app?area=distribution&group='+groups[0])
            page.set_viewport_size({'width':1440,'height':900})
            page.get_by_role('button',name='Remover ofertas',exact=True).click()
            dialog=page.get_by_role('dialog',name='Remover ofertas')
            expect(dialog).to_be_visible()
            assert dialog.evaluate('el=>el.getBoundingClientRect().width<innerWidth')
            expect(dialog.get_by_role('button',name='Remover ofertas',exact=True)).to_be_disabled()
            dialog.get_by_role('searchbox',name='Pesquisar produto').fill('panela')
            dialog.get_by_role('checkbox',name='Panela sintética',exact=False).check()
            dialog.get_by_role('searchbox',name='Pesquisar produto').fill('frigideira')
            dialog.get_by_role('checkbox',name='Selecionar todos os resultados').check()
            page.set_viewport_size({'width':390,'height':844})
            assert dialog.evaluate('el=>el.getBoundingClientRect().width<innerWidth')
            dialog.get_by_role('button',name='Remover 2 ofertas').click()
            expect(dialog).to_have_count(0)
            expect(page.get_by_text('2 ofertas removidas.',exact=True)).to_be_visible()
            remaining=page.request.get(root+'/distribution/removal/'+groups[0]+'?workflow=manual').json()['items']
            assert [item['name'] for item in remaining]==['Chaleira sintética']
            page.reload()
            page.get_by_role('button',name='Remover ofertas',exact=True).click()
            expect(page.get_by_role('dialog').get_by_text('Chaleira sintética',exact=True)).to_be_visible()
            expect(page.get_by_role('dialog').get_by_role('checkbox')).to_have_count(2)
            page.get_by_role('dialog').get_by_role('button',name='Cancelar').click()
            page.get_by_role('button',name='Ver logs',exact=True).click()
            expect(page.get_by_role('heading',name='Logs operacionais')).to_be_visible()
            expect(page.get_by_text('Oferta inserida na fila.',exact=True)).to_have_count(3)
            page.get_by_label('Gravidade').select_option('error')
            expect(page.get_by_text('Nenhum evento encontrado nesta página.')).to_be_visible()
            assert not errors
            browser.close()
        print('Central Pro: garimpo com catálogo simulado, ofertas manuais, três rotinas, fila, remoção, histórico, desktop e mobile, persistência após '+
              ('reiniciar o backend.' if '--restart-backend' in sys.argv else 'recarregar.'))
    finally:
        if uid:
            call(AUTH+'update?key=emulator', {'localId': uid, 'disableUser': True}, {'Authorization': 'Bearer owner'})


if __name__ == '__main__':
    main()
