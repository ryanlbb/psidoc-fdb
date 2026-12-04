"""Tradução para português dos erros de validação do Pydantic.

Usada pela CLI (ValidationError.errors()) e pela API FastAPI
(RequestValidationError.errors()), garantindo mensagens padronizadas.
"""

MSG = {
    "missing": "campo obrigatório",
    "greater_than": "deve ser maior que {gt}",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "less_than_equal": "deve ser menor ou igual a {le}",
    "string_too_short": "não pode ficar vazio",
    "string_too_long": "até {max_length} caracteres",
    "string_pattern_mismatch": "formato inválido",
    "decimal_max_digits": "até {max_digits} dígitos",
    "decimal_max_places": "até {decimal_places} casas decimais",
    "int_parsing": "número inteiro inválido",
    "decimal_parsing": "número decimal inválido",
    "bool_parsing": "valor booleano inválido",
    "date_from_datetime_parsing": "data inválida (use AAAA-MM-DD)",
    "date_parsing": "data inválida (use AAAA-MM-DD)",
    "time_parsing": "horário inválido (use HH:MM)",
    "datetime_from_date_parsing": "data/hora inválida (use ISO 8601)",
    "datetime_parsing": "data/hora inválida (use ISO 8601)",
    "literal_error": "valores aceitos: {expected}",
    "value_error": "{error}",
    "extra_forbidden": "campo não permitido",
}


def mensagens(erros) -> list[str]:
    saida = []
    for err in erros:
        campo = ".".join(map(str, err["loc"]))
        modelo = MSG.get(err["type"], err["msg"])
        texto = modelo.format(**err.get("ctx", {})).replace("' or '", "' ou '")
        saida.append(f"{campo}: {texto}" if campo else texto)
    return saida
