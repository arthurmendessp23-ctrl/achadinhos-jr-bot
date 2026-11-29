"""Normalize the promotional text shared by previews and WhatsApp."""
import re
import unicodedata

CTA = '🛒 *COMPRE AQUI*'
_COMMISSION = re.compile(r'\bcomiss(?:ao|oes)\b')
_AFFILIATE = re.compile(r'\b(?:links? (?:de |dos? )?afiliad[oa]s?|links? comissionados?)\b')
_CLAUSE = re.compile(
    r'(?<=[.!?;])\s+|\s+[–—|]\s+|\s+(?=[*_~]*(?:'
    r'(?:a (?:venda|compra)|este link) pode gerar comiss|recebemos comiss|'
    r'preço (?:e disponibilidade podem|sujeito a)))',re.I)
_TAG = re.compile(r'(?<![^\s*_~])#(?:publi|publicidade|publipost|parceriapaga|ad)\b',re.I)
_LABEL_PREFIX = re.compile(r'^[*_~]*(?:publi|publicidade|publipost)\b[*_~]*\s*[:–—|]\s*',re.I)
_URL = re.compile(r'https?://[^\s<>]+',re.I)


def _plain(text):
    plain=re.sub(r'[^a-z0-9 ]+', ' ', ''.join(
        c for c in unicodedata.normalize('NFKD',text.casefold()) if not unicodedata.combining(c)
    ))
    return ' '.join(plain.split())


def is_notice(text):
    plain=_plain(_URL.sub('',text))
    if plain in {'publi','publicidade','publipost','conteudo publicitario','post publicitario',
                 'anuncio publicitario','conteudo patrocinado','post patrocinado','parceria paga',
                 'divulgacao paga','confira as condicoes no anuncio'}:
        return True
    if re.fullmatch(r'(?:(?:esta|este) )?(?:oferta|post|publicacao|conteudo) (?:e )?(?:uma )?'
                    r'(?:publicidade|patrocinad[oa]|parceria paga)',plain):
        return True
    if re.match(r'^(?:sem|nao ha|nao existe|voce nao paga) (?:nenhum )?(?:custo|valor) (?:extra|adicional)',plain):
        return True
    if _COMMISSION.search(plain) and re.search(
            r'\b(?:ger\w+|receb\w+|ganh\w+|rend\w+|pag\w+|comiss\w+|afiliad\w+)\b',
            _COMMISSION.sub('',plain)):
        return True
    if re.match(r'^(?:(?:aviso|nota) (?:de )?)?comiss(?:ao|oes)\b',plain):
        return True
    if _AFFILIATE.search(plain) and (re.match(
            r'^(?:(?:este|esse|o|um|nosso|os|estes|esses) )?(?:links?\b|avis\w+\b|transparencia\b)',
            plain) or re.search(r'\b(?:contem|inclui|usamos|utilizamos|comprar|publicidade)\b',plain)):
        return True
    return bool(re.match(r'^(?:o )?precos? (?:e disponibilidade )?(?:podem? (?:mudar|variar|sofrer)|sujeit[oa]s? a)',plain))


def clean_message(message,link='',*,require_link=False):
    if link:
        # Keep URL punctuation and tracking parameters out of prose normalization.
        literal=re.compile(r'\('+re.escape(link)+r'\)|'+re.escape(link)+r'(?![\w/?&=%#-])')
        has_link=bool(literal.search(message))
    else:
        has_link=False
    add_link=has_link or (bool(link) and require_link)
    output=[]
    for line in message.splitlines():
        if has_link:line=literal.sub('',line)
        line=_LABEL_PREFIX.sub('',_TAG.sub('',line).strip())
        parts=[]
        clauses=_CLAUSE.split(line)
        for clause in clauses:
            label=_plain(clause)
            if is_notice(clause):continue
            if add_link and label in {'compre aqui','comprar aqui','confira a oferta','confira'}:continue
            if not label:continue
            parts.append(clause)
        output.append(line if len(parts)==len(clauses) else ' '.join(parts))
    result=re.sub(r'\n{3,}','\n\n','\n'.join(output)).strip()
    if add_link:result='\n\n'.join(filter(None,(result,CTA+'\n'+link)))
    return result
