import re

def normalizar_telefone(texto):
    numeros = re.sub(r"\D", "", texto)

    if len(numeros) in (10, 11):
        return "+55" + numeros

    if len(numeros) in (12, 13) and numeros.startswith("55"):
        return "+" + numeros

    
    raise ValueError("O número deve ter DDD e número (Ex: 18 98765-0432)")
    