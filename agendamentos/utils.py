import re

def normalizar_telefone(texto):
    numeros = re.sub(r"\D", "", texto)

    if len(numeros) in (10, 11):
        completo = "55" + numeros

    elif len(numeros) in (12, 13) and numeros.startswith("55"):
        completo = numeros
    else:
        raise ValueError("O número deve ter DDD e número (Ex: 18 98765-0432)")

    if completo[2] == "0":
        raise ValueError("O DDD inserido é invalido!")
    else:
        return "+" + completo
    