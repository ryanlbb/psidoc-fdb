import psycopg
from psycopg import errors

from psidoc.erros import RegraViolada
from psidoc.repositorios.banco import BancoRepositorio


# tenta conectar no banco; se nao existir ainda, entra no postgres e cria
def criar_banco(conninfo: str, nome: str) -> bool:
    try:
        with psycopg.connect(conninfo, dbname=nome):
            return False
    except psycopg.OperationalError as erro_destino:
        try:
            adm = psycopg.connect(conninfo, dbname="postgres", autocommit=True)
        except psycopg.OperationalError:
            raise erro_destino from None
        with adm:
            repo = BancoRepositorio(adm)
            if repo.banco_existe(nome):
                raise erro_destino from None
            repo.criar_banco(nome)
            return True


# roda o esquema e as visoes numa transacao so (--recriar apaga tudo antes)
def criar_esquema(conninfo: str, recriar: bool = False) -> None:
    try:
        with psycopg.connect(conninfo) as conn, conn.transaction():
            repo = BancoRepositorio(conn)
            if recriar:
                repo.executar_script("remover.sql")
            elif repo.esquema_existe():
                raise RegraViolada(
                    "O esquema já existe; use --recriar para apagá-lo e criá-lo de novo"
                )
            repo.executar_script("01_esquema.sql")
            repo.executar_script("02_visoes.sql")
    except (errors.DuplicateTable, errors.DuplicateObject, errors.DuplicateFunction) as erro:
        raise RegraViolada(
            "Já existem objetos do esquema; use --recriar para apagá-los e criá-los de novo"
        ) from erro


# carrega os dados de exemplo do TP2 numa transacao (--limpar zera antes)
def povoar(conninfo: str, limpar: bool = False) -> dict[str, int]:
    with psycopg.connect(conninfo) as conn, conn.transaction():
        repo = BancoRepositorio(conn)
        if not repo.esquema_existe():
            raise RegraViolada("O esquema não existe; rode antes: psidoc banco criar")
        if repo.tem_dados():
            if not limpar:
                raise RegraViolada(
                    "O banco já tem dados; use --limpar para substituí-los pelos dados iniciais"
                )
            repo.executar_script("limpar_dados.sql")
        repo.executar_script("03_dados_exemplo.sql")
        return repo.totais()
