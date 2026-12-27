from django.utils.text import slugify

RESERVADOS = {"admin", "api", "login", "static"}

def gerar_slug(texto, ja_existe, padrao="item", reservados=()):
    base = slugify(texto)[:100] or padrao
    slug = base
    contador = 1
    while slug in reservados or ja_existe(slug):
        slug = f"{base}-{contador}"
        contador +=1
    return slug