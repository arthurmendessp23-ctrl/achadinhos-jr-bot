"""Conservative product-type rules for the supported BR affiliate feed."""
from dataclasses import dataclass
import re
import unicodedata


def normalize(value):
    text=unicodedata.normalize('NFKD',value.casefold())
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in text if not unicodedata.combining(c))))


@dataclass(frozen=True)
class Niche:
    aliases: tuple[str,...]
    queries: tuple[str,...]
    products: str
    exclude: str


NICHES=(
    Niche(('tecnologia','eletronicos','informatica','tech','games'),
          ('teclado','mouse','fone de ouvido','smartphone','monitor computador','carregador usb','notebook','smartwatch','console jogos','ssd'),
          r'smartphone|celular|notebook|computador|teclado|mouse|monitor gamer|monitor led|monitor para pc|fone de ouvido|headphone|headset|smartwatch|carregador|cabo usb|cabo hdmi|ssd|placa mae|placa de video|console|webcam|roteador|power bank|perifericos',
          r'tenis|sapato|camiseta|vestido|shampoo|condicionador|colchao|racao|alimento|brinquedo infantil|miniatura|fantasia|moldura'),
    Niche(('cozinha','casa e cozinha','casa','utilidades domesticas','casa cozinha'),
          ('panela','frigideira','kit talheres','potes hermeticos','air fryer','liquidificador','chaleira eletrica','organizador gaveta','utensilios cozinha'),
          r'panelas?|frigideiras?|talheres|utensilios de cozinha|potes? hermeticos?|potes? de vidro|organizadores?|chaleiras?|liquidificador|air fryer|batedeira|forno eletrico|cafeteira|escorredor|tabua de corte|formas? de silicone|espremedor',
          r'tenis|sapato|camiseta|vestido|shampoo|miniatura|brinquedo infantil|racao|papel de parede'),
    Niche(('beleza','moda e beleza','cosmeticos','cuidados pessoais'),
          ('maquiagem','creme facial','shampoo cabelo','secador cabelo','escova cabelo','cuidados pessoais'),
          r'maquiagem|batom|mascara de cilios|base facial|paleta de sombras|creme facial|protetor solar|creme hidratante|shampoo|condicionador|secador de cabelo|escova de cabelo|escova secadora|serum|perfume',
          r'pet|cao|cachorro|gato|comedouro|detergente|creme culinario'),
    Niche(('pets','pet','animais','pet shop'),
          ('comedouro cachorro','bebedouro gato','coleira pet','cama cachorro','brinquedo pet','higiene pet'),
          r'comedouros?|bebedouro (?:pet|gato|cachorro)|coleiras?|cama (?:pet|para gato|para cachorro)|brinquedo (?:pet|para gato|para cachorro)|tapete higienico|areia sanitaria|shampoo (?:pet|para caes|para cachorro)|arranhador|racao',
          r'piscina infantil|chaveiro|enfeite|pelucia decorativa'),
    Niche(('moda','vestuario','roupas','calcados'),
          ('blusa feminina','camiseta masculina','vestido','calca jeans','tenis casual','sandalia'),
          r'blusas?|camisetas?|vestidos?|calcas?|bermudas?|saias?|tenis|sandalias?|sapatos?|jaquetas?',
          r'smartwatch|capa celular|pelucia|miniatura|roupa para cachorro|roupa pet'),
)


def policy(niche):
    name=normalize(niche)
    return next((rule for rule in NICHES if name in rule.aliases),None)


def terms(niche, configured):
    rule=policy(niche)
    if rule:return list(rule.queries)
    if normalize(niche) in {'variedades','geral'}:
        return [rule.queries[0] for rule in NICHES]
    return list(dict.fromkeys(term.strip() for term in configured if term.strip())) or [niche.strip()]


def classify(niche,item):
    rule=policy(niche)
    broad=normalize(niche) in {'variedades','geral'}
    rules=NICHES if broad else (rule,) if rule else ()
    title=normalize(item.get('name',''))
    # The currently validated Shopee selection set provides no category/description.
    # Positive evidence must identify the product itself, not a marketing adjective.
    if any(re.search(r'\b(?:'+r.products+r')\b',title) and not re.search(r'\b(?:'+r.exclude+r')\b',title) for r in rules):
        return 'compatible'
    if rules and any(re.search(r'\b(?:'+r.exclude+r')\b',title) for r in rules):
        return 'incompatible'
    if rules and any(re.search(r'\b(?:'+r.products+r')\b',title) for r in NICHES if r not in rules):
        return 'incompatible'
    return 'uncertain'
