"""Carregamento em cache dos arquivos .sql empacotados com a aplicação."""

from functools import cache
from importlib.resources import files


@cache
def sql_de(nome: str) -> str:
    """Lê psidoc/consultas/<nome>.sql uma única vez."""
    arq = files(__package__).joinpath(nome + ".sql")
    return arq.read_text(encoding="utf-8")
