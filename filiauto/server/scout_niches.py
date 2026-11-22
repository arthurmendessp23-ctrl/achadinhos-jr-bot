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


PURPOSE = {
    'beleza': r'termocera|aquecedor de cera|(?:panela(?: eletrica)?|kit|aparelho|equipamento) (?:de|para) (?:cera|depilacao)|cera (?:quente|depilatoria)|esterilizador para (?:salao|manicure)',
    'bebe': r'(?:prato|talher(?:es)?|colher|pote|kit) (?:de alimentacao )?(?:infantil|para bebe|para introducao alimentar)|introducao alimentar|kit (?:de )?alimentacao (?:do bebe|infantil)|mamadeira',
    'brinquedos': r'(?:cozinha|panela|frigideira|talheres?|utensilios) (?:de brinquedo|de faz de conta|para boneca)|(?:brinquedo|miniatura) (?:de |em formato de )?(?:cozinha|panela|frigideira|utensilios)|faz de conta',
}

CATEGORY_RULES = {
    'cozinha': r'casa e cozinha|utensilios (?:de cozinha|culinarios)|panelas e frigideiras|eletroportateis de cozinha',
    'tecnologia': r'informatica|eletronicos|celulares e acessorios|computadores|audio e video',
    'beleza': r'beleza|depilacao|cosmeticos|cuidados pessoais',
    'bebe': r'bebes?|mamae e bebe|alimentacao infantil',
    'brinquedos': r'brinquedos|brinquedos e jogos|faz de conta',
    'pets': r'pet shop|pets|produtos para animais',
    'moda': r'moda|calcados|vestuario|roupas',
}

NICHES=(
    Niche(('tecnologia','eletronicos','informatica','eletronicos e informatica','tech','games'),
          ('teclado','mouse','fone de ouvido','smartphone','monitor computador','carregador usb','notebook','smartwatch','console jogos','ssd'),
          r'smartphone|celular|notebook|computador|teclado|mouse|monitor gamer|monitor led|monitor para pc|fone de ouvido|headphone|headset|smartwatch|carregador|cabo usb|cabo hdmi|ssd|placa mae|placa de video|console|webcam|roteador|power bank|perifericos',
          r'(?:tenis|sapato|camiseta|vestido|shampoo|condicionador|colchao)(?: \w+){0,7} (?:com |de )?tecnologia|brinquedo infantil|miniatura (?:de |para )'),
    Niche(('cozinha','casa e cozinha','casa','utilidades domesticas','casa cozinha'),
          ('panela cozinha','frigideira','kit talheres','potes hermeticos','air fryer','liquidificador','chaleira eletrica','organizador de cozinha','utensilios cozinha','limpeza domestica','escorredor de loucas'),
          r'panelas?|frigideiras?|talheres|utensilios (?:de cozinha|culinarios)|potes? hermeticos?|potes? (?:de vidro|para (?:alimentos|mantimentos))|organizador(?:es)? (?:de cozinha|para talheres)|estante organizadora|chaleiras?|liquidificador|air fryer|batedeira|forno eletrico|cafeteira|escorredor|tabua de corte|formas? de silicone|espremedor|mop|desengordurante|limpeza domestica',
          r'(?:panela|aquecedor) (?:de|para) (?:cola|parafina|sabonete)|organizador (?:de|para) (?:maquiagem|sapatos)|papel de parede'),
    Niche(('beleza','moda e beleza','cosmeticos','beleza e cosmeticos','cuidados pessoais'),
          ('maquiagem','creme facial','shampoo cabelo','secador cabelo','escova cabelo','cuidados pessoais'),
          r'maquiagem|batom|mascara de cilios|base facial|paleta de sombras|creme facial|protetor solar|creme hidratante|shampoo|condicionador|secador de cabelo|escova de cabelo|escova secadora|serum|perfume',
          r'pet|cao|cachorro|gato|comedouro|detergente|creme culinario'),
    Niche(('pets','pet','animais','pet shop'),
          ('comedouro cachorro','bebedouro gato','coleira pet','cama cachorro','brinquedo pet','higiene pet'),
          r'comedouros?|bebedouro (?:pet|gato|cachorro)|coleiras?|cama (?:pet|para gato|para cachorro)|brinquedo (?:pet|para gato|para cachorro)|tapete higienico|areia sanitaria|shampoo (?:pet|para caes|para cachorro)|arranhador|racao',
          r'piscina infantil|chaveiro|enfeite|pelucia decorativa'),
    Niche(('moda','vestuario','roupas','calcados','roupas e calcados'),
          ('blusa feminina','camiseta masculina','vestido','calca jeans','tenis casual','sandalia'),
          r'blusas?|camisetas?|vestidos?|calcas?|bermudas?|saias?|tenis|sandalias?|sapatos?|jaquetas?',
          r'smartwatch|capa celular|pelucia|miniatura|roupa para cachorro|roupa pet'),
)


def policy(niche):
    name=normalize(niche)
    return next((rule for rule in NICHES if name in rule.aliases),None)


def known(niche):
    return bool(policy(niche)) or normalize(niche) in {'variedades','geral'}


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
    if not rules:return 'uncertain'
    title=normalize(item.get('name',''))
    data=item.get('nicheEvidence') or {}
    context=normalize(' '.join(str(data.get(field,'')) for field in ('type','purpose','description','attributes')))
    category=normalize(str(data.get('category','')))
    accepted={r.aliases[0] for r in rules}
    purposes={name for name,pattern in PURPOSE.items() if matches(pattern,title) or matches(pattern,context)}
    if purposes:
        if len(purposes)>1:return 'uncertain'
        return 'compatible' if purposes & accepted else 'incompatible'
    categories={name for name,pattern in CATEGORY_RULES.items() if matches(pattern,category)}
    if categories:
        if not categories & accepted:return 'incompatible'
        if categories - accepted:return 'uncertain'
    if any(matches(r.products,title) and not matches(r.exclude,title+' '+context) for r in rules):
        return 'compatible'
    if any(matches(r.exclude,title+' '+context) for r in rules):
        return 'incompatible'
    if any(matches(r.products,title) for r in NICHES if r not in rules):
        return 'incompatible'
    if categories and any(matches(r.products,context) for r in rules):
        return 'compatible'
    return 'uncertain'


def matches(pattern,text):
    return re.search(r'\b(?:'+pattern+r')\b',text) is not None


def evidence(node):
    """Use supplied text evidence. Numeric IDs need a verified taxonomy."""
    fields={'category':('categoryName','subCategoryName','categoryPath'),'type':('productType',),
            'purpose':('purpose',),'description':('description',),'attributes':('attributes',)}
    result={}
    for target, source in [('categoryLabel','categoryName'),('subcategory','subCategoryName')]:
        if isinstance(node.get(source),str):result[target]=node[source][:120]
    for target,sources in fields.items():
        values=[]
        for source in sources:
            value=node.get(source)
            if isinstance(value,str):values.append(value[:800])
            elif isinstance(value,list):values.extend(entry[:120] for entry in value[:8] if isinstance(entry,str))
            elif source=='attributes' and isinstance(value,dict):
                values.extend(entry[:120] for entry in list(value.values())[:8] if isinstance(entry,str))
        if values:result[target]=' '.join(values)[:800]
    return result
