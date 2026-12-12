import re

def normalizar_telefone(texto):
    numeros = re.sub(r"\D", "", texto)
    if len(numeros) != 13:
        raise ValueError("O número deve ter até 13 digitos (Ex: 1898765432)")
    return numeros