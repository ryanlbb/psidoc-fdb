MSG = {
    "missing": "campo obrigatório",
    "greater_than": "deve ser maior que {gt}",
    "greater_than_equal": "deve ser maior ou igual a {ge}",
    "less_than_equal": "deve ser menor ou igual a {le}",
    "string_too_short": "não pode ficar vazio",
    "string_too_long": "até {max_length} caracteres",
    "string_type": "informe um texto",
    "string_pattern_mismatch": "formato inválido",
    "decimal_max_digits": "até {max_digits} dígitos",
    "decimal_max_places": "até {decimal_places} casas decimais",
    "decimal_whole_digits": "até {whole_digits} dígitos antes da vírgula",
    "finite_number": "informe um número finito",
    "int_parsing": "número inteiro inválido",
    "int_from_float": "informe um número inteiro",
    "int_type": "informe um número inteiro",
    "decimal_parsing": "número decimal inválido",
    "decimal_type": "informe um número decimal",
    "bool_parsing": "valor booleano inválido",
    "bool_type": "informe verdadeiro ou falso",
    "date_from_datetime_parsing": "data inválida (use AAAA-MM-DD)",
    "date_from_datetime_inexact": "informe apenas a data (use AAAA-MM-DD)",
    "date_parsing": "data inválida (use AAAA-MM-DD)",
    "date_type": "informe uma data (use AAAA-MM-DD)",
    "time_parsing": "horário inválido (use HH:MM)",
    "time_type": "informe um horário (use HH:MM)",
    "datetime_from_date_parsing": "data/hora inválida (use ISO 8601)",
    "datetime_parsing": "data/hora inválida (use ISO 8601)",
    "datetime_type": "informe uma data/hora (use ISO 8601)",
    "timezone_aware": "informe o fuso no horário (por exemplo, -03:00 ou Z)",
    "literal_error": "valores aceitos: {expected}",
    "value_error": "{error}",
    "extra_forbidden": "campo não permitido",
    "model_attributes_type": "informe um objeto JSON",
    "model_type": "informe um objeto JSON",
    "json_invalid": "JSON inválido",
}


def mensagens(erros) -> list[str]:
    saida = []
    for err in erros:
        campo = ".".join(map(str, err["loc"]))
        modelo = MSG.get(err["type"], "valor inválido")
        texto = modelo.format(**err.get("ctx", {})).replace("' or '", "' ou '")
        saida.append(f"{campo}: {texto}" if campo else texto)
    return saida
