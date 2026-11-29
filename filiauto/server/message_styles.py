"""Compose commercial messages from the same verified facts in previews and queues."""
import hashlib
import re
from typing import Literal

from .operations import promotional_price, reais

Style = Literal['auto', 'natural', 'direct', 'interest', 'minimal', 'spontaneous']
RECOMMENDED = 'auto'
DESCRIPTION = 'O Filiauto identifica o melhor destaque de cada produto e escolhe como apresentar a oferta.'
STYLES = {
    'auto': ('Escolher automaticamente', DESCRIPTION),
    'natural': ('Natural e chamativo', 'Começa pelo uso do produto e apresenta o preço em seguida.'),
    'direct': ('Promoção direta', 'Coloca o produto e o preço na abertura.'),
    'interest': ('Desperta interesse', 'Abre com uma pergunta sobre a finalidade do produto.'),
    'minimal': ('Minimalista', 'Mostra produto, preço e link.'),
    'spontaneous': ('Espontâneo', 'Mostra o preço e explica o cálculo por unidade em uma frase.'),
}
SAMPLE = {'name': 'Fone de ouvido Bluetooth sem fio na cor preta', 'price_cents': 7990,
          'url': 'https://exemplo.invalid/fone-bluetooth'}
NOTICE = 'Preço e disponibilidade podem mudar.'
DISCLOSURE = 'Publicidade'
PRODUCTS = {
    'potes': ('pote', 'cozinha'), 'fraldas': ('fralda', 'fraldas'),
    'camisetas': ('camiseta', 'roupas'), 'meias': ('meia', 'roupas'),
    'panelas': ('panela', 'cozinha'), 'carregadores': ('carregador', 'eletronicos'),
    'fones': ('fone', 'eletronicos'), 'unidades': ('unidade', ''),
    'bodys': ('body', 'roupas'), 'bodies': ('body', 'roupas'), 'body': ('body', 'roupas'),
    'peças': ('peça', ''),
}
QUANTITY = re.compile(r'\b(?:(?:kit|pacote|combo|caixa)\s*(?:com|de)?\s*)?([1-9]\d{0,3})\s+(potes|fraldas|camisetas|meias|panelas|carregadores|fones|unidades|peças|bodys|bodies|body)\b', re.I)
SPEC = re.compile(r'\b(?:\d+(?:[.,]\d+)?\s*(?:mAh|kWh|mL|L|W|GB|TB|V|mm|cm|kg|g)|USB[ -]?[AC]|Bluetooth|Wi-Fi|NFC|bivolt|inoxidável|aço inox|antiaderente|sem fio|tamanho\s+(?:PP|P|M|G|GG|XG|\d+))\b', re.I)
AMBIGUOUS = re.compile(r'\b(?:sortid\w*|variantes?|opções|variad\w*|escolha|misto|acessórios|inclus[oa]s?|acompanha|tamanhos|ou|mais)\b|[+/&]', re.I)
MODEL = re.compile(r'\b(?:modelo\s+[\w-]+|[A-Z]{1,5}[- ]?\d{2,}[A-Z\d-]*)\b')
BRAND = re.compile(r'\bmarca\s+[\w-]+',re.I)
DIGIT = re.compile(r'\d')
TAIL = re.compile(r'\s+(?:para\s+(?:cozinha|organizar\b|guardar\b|ouvir\b)|organizadores\b|smartphone\b).*$',re.I)


def clean_title(value):
    title = ' '.join(re.sub(r'[*`_~]', ' ', value).split())
    title = re.sub(r'\b([^\W\d_]{3,})(?: +\1\b)+', r'\1', title, flags=re.IGNORECASE)
    return re.sub(r'\b((?:bluetooth )?sem fio)(?: +\1\b)+', r'\1', title, flags=re.IGNORECASE)


def native_title(value):
    title=clean_title(value)
    title=re.sub(r'\b(?:USB\s+tipo\s+C|USB[ -]?C)\b','USB-C',title,flags=re.I)
    title=re.sub(r'\b(\d+(?:[.,]\d+)?)\s*w\b',r'\1 W',title,flags=re.I)
    title=re.sub(r'\b(?:premium|original|profissional)\b','',title,flags=re.I)
    title=' '.join(title.split())
    evidence=QUANTITY.search(title)
    tail=TAIL.search(title)
    if tail and (re.search(r'\bpotes?\b',title,re.I) or title.casefold().startswith('carregador ')) and not any(
            pattern.search(tail.group()) for pattern in (SPEC,MODEL,BRAND,DIGIT)):
        title=title[:tail.start()]
    if evidence and not AMBIGUOUS.search(title):
        count,kind=evidence[1],evidence[2].casefold()
        if kind in {'body','bodys','bodies'} and re.fullmatch(
            r'(?:kit\s*(?:com|de)?\s*)?\d+\s+body\s+feminino(?:\s+(?:manga mula|body feminino|drapeado|um ombro só|bory feminino|suplex))+',
            title,re.I):
            return f'Kit com {count} bodys femininos'
        if evidence.start()==0 and kind=='potes':
            title=re.sub(r'^(?:kit\s*(?:com|de)?\s*)?\d+\s+potes\s+herm[eé]ticos\b',
                         f'Kit com {count} potes herméticos',title,flags=re.I)
        title=re.sub(r'^kit\s+(?=\d)','Kit com ',title,flags=re.I)
        title=re.sub(r'^pacote\s+(?=\d)','Pacote com ',title,flags=re.I)
    if re.fullmatch(r'Carregador\s+(?:(?:turbo|r[aá]pido)\s+)*USB-C\s+(?:de\s+)?\d+(?:[.,]\d+)? W',title,re.I):
        return 'Carregador USB-C de '+re.search(r'\d+(?:[.,]\d+)? W',title).group()
    # Remove repeated search phrases while retaining all numbers and specifications.
    title=re.sub(r'\b((?:[^\W\d_]+\s+){1,3}[^\W\d_]+)(?:\s+\1\b)+',r'\1',title,flags=re.I)
    return title[:1].upper()+title[1:] if title else clean_title(value)


def commercial_facts(offer):
    title = clean_title(offer['name'])
    evidence = list(QUANTITY.finditer(title))
    specs = list(dict.fromkeys(match.group() for match in SPEC.finditer(title)))
    scope = offer.get('price_scope')
    ranges = offer.get('maximum_price_cents') or 0
    if ranges > offer['price_cents']:scope='range_min'
    manually_entered = offer.get('source')=='preview_manual'
    # Title evidence describes the listing. A fixed price, a single count and an
    # explicit homogeneous unit are also required before computing a unit price.
    verified = offer.get('source')=='shopee'
    identified = evidence[0] if len(evidence)==1 and (verified or manually_entered) else None
    ambiguous=bool(AMBIGUOUS.search(title) or re.search(r'\d\s*(?:a|até|–|-)\s*\d|\d+\s+(?:pacotes|kits|caixas)\b',title,re.I))
    count = int(identified[1]) if identified and not ambiguous else offer.get('manual_quantity') if manually_entered else None
    plural = identified[2].casefold() if count and identified else ''
    unit, category = PRODUCTS.get(plural,('unidade',''))
    if not category:
        category = next((kind for pattern,kind in (
            (r'\b(?:pote|panela|frigideira|cozinha)\w*','cozinha'),
            (r'\bfralda\w*','fraldas'),(r'\b(?:camiseta|roupa|vestido|calça|meia)\w*','roupas'),
            (r'\b(?:fone|carregador|headset|teclado|bluetooth|usb)\w*','eletronicos'),
        ) if re.search(pattern,title,re.I)),'')
    other_counts=SPEC.sub('',title[identified.end():]) if identified else ''
    homogeneous = bool(identified and plural not in {'peças','unidades'} and not ambiguous and
                       not re.search(r'(?<!\d),|,(?!\d)|;|\be\b',title[identified.end():]) and
                       not re.search(r'\b\d+\s*[^\W\d_]',other_counts) and
                       sum(bool(re.search(r'\d\s*(?:ml|l|g|kg)\b',spec,re.I)) for spec in specs)<=1)
    price = offer['price_cents']
    unit_cents = (2*price+count)//(2*count) if verified and homogeneous and count and count>1 and scope=='single' else None
    return {'quantity':count,'unit':unit,'category':category,'specs':specs,'unit_cents':unit_cents,
            'unit_approximate':unit_cents is not None and price%count!=0,
            'price_scope':scope or 'unknown','quantity_source':'manual' if count and manually_entered else 'title' if count else None}


def opening_key(value):
    line=next((line for line in value.splitlines() if line.strip() and line.strip()!=DISCLOSURE),'')
    return hashlib.sha256(line.encode()).hexdigest() if line else ''


def presentation_title(offer, suggestion=None):
    original=native_title(offer['name'])
    if not suggestion:return original
    title=native_title(suggestion)
    facts=commercial_facts(offer)
    essential=[*SPEC.findall(original),*MODEL.findall(original),*BRAND.findall(original),*re.findall(r'\b\w*\d\w*\b',original)]
    product_word=next((word for word in re.findall(r'[^\W\d_]+',original.casefold())
                       if len(word)>2 and word not in {'kit','combo','caixa','pacote','novo','nova','oferta','com','para'}),None)
    if product_word:essential.append(product_word)
    if facts['quantity']:
        match=QUANTITY.search(original)
        if match:essential.append(match[1]+' '+match[2])
    if re.search(r'\b(?:kit|pacote|combo)\b',original,re.I) and not facts['quantity']:return original
    if any(not re.search(r'(?<!\w)'+re.escape(fragment)+r'(?!\w)',title,re.I) for fragment in essential):
        return original
    return title


def render(style, offer, copy=None, *, previous_opening=''):
    facts=commercial_facts(offer)
    title=presentation_title(offer,(copy or {}).get('headline'))
    detail=(copy or {}).get('detail','')
    if detail.casefold() in title.casefold() or not any(detail.casefold()==spec.casefold() for spec in facts['specs']):
        detail=''
    if style=='auto':
        conditions=offer.get('conditions') or {}
        has_savings=conditions.get('confirmed') and (conditions.get('previous_price_cents') or 0)>offer['price_cents']
        style='direct' if facts['unit_cents'] is not None or has_savings else {
            'cozinha':'interest','roupas':'natural','fraldas':'direct','eletronicos':'minimal',
        }.get(facts['category'],'spontaneous')
    price=promotional_price(offer)
    unit_price=('aprox. ' if facts['unit_approximate'] else '')+reais(facts['unit_cents']) if facts['unit_cents'] is not None else ''
    unit=f'{unit_price} por {facts["unit"]}' if unit_price else ''
    display_price=reais(offer['price_cents'])
    range_price=f'a partir de {display_price}' if facts['price_scope']=='range_min' else f'por {display_price}'
    simplified=re.sub(r'^(?:kit|pacote|combo|caixa)\s*(?:com|de)?\s+(?=\d)', '', title, flags=re.I) if facts['quantity'] else title
    options={
        'cozinha': ('Para organizar a cozinha', 'Para o dia a dia na cozinha', 'Quer praticidade na cozinha?', 'Organizando a cozinha?'),
        'fraldas': ('Fraldas para o dia a dia', 'Fraldas para repor o estoque', 'Precisando repor as fraldas?', 'Comparando pacotes de fraldas?'),
        'roupas': ('Para compor o visual', 'Peças para o dia a dia', 'Procurando uma opção para o dia a dia?', 'Quer uma opção para compor o visual?'),
        'eletronicos': ('Para usar no dia a dia', 'Para seus dispositivos', 'Conferindo as especificações?', 'Procurando um equipamento desse tipo?'),
    }.get(facts['category'])
    if style in {'natural','interest'}:
        offset=0 if style=='natural' else 2
        openings=[f'*{options[i]}*' for i in (offset,offset+1)] if options else []
        index=hashlib.sha256(title.encode()).digest()[0]%2
        opening=openings[index] if openings else ''
        if opening and opening_key(opening)==previous_opening:opening=openings[1-index]
        if style=='interest' and not opening:
            body=[f'*{title} está na sua lista?*',detail,f'💰 {price}',unit]
        else:
            body=[opening,f'*{title}*',detail,f'💰 {price}',unit]
    elif style=='direct':
        opening=f'🔥 *{simplified.upper()} {range_price.upper()}!*'
        unit_name='um' if facts['unit']=='body' else facts['unit']
        body=[opening,detail,f'💰 *CADA {unit_name.upper()} SAI POR {unit_price.upper()}!*' if unit else '']
    elif style=='minimal':
        body=[f'*{title.upper()}*',f'💰 {display_price if facts["price_scope"]!="range_min" else range_price.capitalize()}',unit]
    else:
        body=[f'*{title} {range_price}!*',detail,f'Fazendo a conta, dá {unit}.' if unit else '']
    if style in {'direct','minimal','spontaneous'} and price.startswith('De '):
        body.insert(1,price.splitlines()[0])
    link=offer.get('url')
    if link:body.append(f'🛒 {link}' if style=='minimal' else f'🛒 *COMPRE AQUI*\n{link}')
    body.append(NOTICE)
    if offer.get('manual_quantity') and (not facts['quantity'] or not QUANTITY.search(title)):
        body.insert(1,f'Quantidade informada: {offer["manual_quantity"]}')
    if link:body.insert(0,DISCLOSURE)
    return '\n\n'.join(filter(None,body)),title


def catalogue():
    return [{'id':style,'name':name,'description':description,'example':render(style,SAMPLE)[0]}
            for style,(name,description) in STYLES.items()]
