import re


def normalizar_cpf(cpf: str) -> str:
    d = re.sub(r"\D", "", cpf or "")
    if len(d) != 11:
        raise ValueError("CPF deve ter 11 dígitos")
    return d


def validar_cpf(cpf: str) -> str:
    d = normalizar_cpf(cpf)
    if d == d[0] * 11:
        raise ValueError("CPF deve ter 11 dígitos válidos")
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if soma * 10 % 11 % 10 != int(d[n]):
            raise ValueError("dígito verificador do CPF inválido")
    return d


def normalizar_cep(cep: str) -> str:
    d = re.sub(r"\D", "", cep or "")
    if len(d) != 8:
        raise ValueError("CEP deve ter 8 dígitos")
    return d


def normalizar_uf(uf: str) -> str:
    sigla = (uf or "").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", sigla):
        raise ValueError("UF deve conter exatamente 2 letras (ex.: CE)")
    return sigla


def normalizar_decimal(texto: str) -> str:
    texto = texto.strip()
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    return texto


def escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
