"""Funções puras de validação e normalização de entradas.

Levantam ValueError para que o Pydantic as reaproveite nos validadores
e agregue os erros de múltiplos campos.
"""

import re


def normalizar_cpf(cpf: str) -> str:
    """Remove máscara e confere apenas o formato (11 dígitos), para referências."""
    d = re.sub(r"\D", "", cpf or "")
    if len(d) != 11:
        raise ValueError("CPF deve ter 11 dígitos")
    return d


def validar_cpf(cpf: str) -> str:
    """Confere formato e dígitos verificadores, para cadastros novos."""
    d = normalizar_cpf(cpf)
    if d == d[0] * 11:
        raise ValueError("CPF deve ter 11 dígitos válidos")
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if soma * 10 % 11 % 10 != int(d[n]):
            raise ValueError("dígito verificador do CPF inválido")
    return d


def normalizar_cep(cep: str) -> str:
    """Remove máscara (ex.: 63900-000 -> 63900000) e valida 8 dígitos."""
    d = re.sub(r"\D", "", cep or "")
    if len(d) != 8:
        raise ValueError("CEP deve ter 8 dígitos")
    return d


def normalizar_uf(uf: str) -> str:
    """Normaliza UF para duas letras maiúsculas (ex.: ce -> CE)."""
    sigla = (uf or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", sigla):
        raise ValueError("UF deve conter exatamente 2 letras (ex.: CE)")
    return sigla


def normalizar_decimal(texto: str) -> str:
    """Aceita formato brasileiro (1.250,50) ou internacional (1250.50)."""
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return texto


def escapar_like(texto: str) -> str:
    """Torna literais os curingas %, _ e \\ em consultas LIKE/ILIKE."""
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
