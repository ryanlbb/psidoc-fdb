from functools import cache
from importlib.resources import files


@cache
def sql_de(nome: str) -> str:
    arq = files(__package__).joinpath(nome + ".sql")
    return arq.read_text(encoding="utf-8")
