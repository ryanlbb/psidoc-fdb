"""Criação do banco, do esquema e carga dos dados iniciais do PsiDoc.

São três passos independentes, para que a aplicação possa começar com ou sem
dados iniciais:

1. criar_banco: cria o banco de dados se ele não existir (em autocommit,
   pois CREATE DATABASE não pode rodar dentro de uma transação).
2. criar_esquema: cria tipos, tabelas, índices, triggers e visões numa única
   transação (tudo ou nada).
3. povoar: carrega os dados iniciais do TP2 numa única transação, sem duplicar
   dados já existentes.
"""

from importlib.resources import files

import psycopg
from psycopg import sql

from psidoc.erros import RegraViolada

TABELAS = (
    "evolucao_psicologica",
    "sessao_atendimento",
    "pagamento",
    "agendamento",
    "vinculo_psicologo_paciente",
    "disponibilidade_agenda",
    "vinculo_especialidade_psicologo",
    "especialidade",
    "gestor",
    "psicologo",
    "usuario",
    "vinculo_paciente_responsavel",
    "responsavel_legal",
    "prontuario",
    "paciente",
    "endereco",
)


def script(nome: str) -> str:
    """Lê um script SQL empacotado em psidoc/sql/."""
    return files(__package__).joinpath("sql", nome).read_text(encoding="utf-8")


def criar_banco(conninfo: str, nome: str) -> bool:
    """Cria o banco `nome` se ele não existir. Devolve True se criou."""
    try:
        # Caso comum na nuvem: o banco já existe e o usuário nem tem permissão CREATEDB
        with psycopg.connect(conninfo, dbname=nome):
            return False
    except psycopg.OperationalError as erro_destino:
        try:
            adm = psycopg.connect(conninfo, dbname="postgres", autocommit=True)
        except psycopg.OperationalError:
            raise erro_destino from None
        with adm:
            existe = adm.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", (nome,)
            ).fetchone()
            if existe:
                raise erro_destino from None
            adm.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome)))
            return True


def esquema_existe(conn: psycopg.Connection) -> bool:
    return conn.execute("SELECT to_regclass('paciente') IS NOT NULL").fetchone()[0]


def criar_esquema(conninfo: str, recriar: bool = False) -> None:
    """Cria tipos, tabelas, índices, triggers e visões numa única transação."""
    with psycopg.connect(conninfo) as conn, conn.transaction():
        if esquema_existe(conn):
            if not recriar:
                raise RegraViolada(
                    "O esquema já existe; use --recriar para apagá-lo e criá-lo de novo"
                )
            conn.execute(script("remover.sql"))
        conn.execute(script("01_esquema.sql"))
        conn.execute(script("02_visoes.sql"))


def povoar(conninfo: str, limpar: bool = False) -> dict[str, int]:
    """Carrega os dados iniciais do TP2 numa única transação (tudo ou nada)."""
    with psycopg.connect(conninfo) as conn, conn.transaction():
        if not esquema_existe(conn):
            raise RegraViolada("O esquema não existe; rode antes: psidoc banco criar")
        tem_dados = sql.SQL(" OR ").join(
            sql.SQL("EXISTS (SELECT 1 FROM {})").format(sql.Identifier(t)) for t in TABELAS
        )
        if conn.execute(sql.SQL("SELECT ") + tem_dados).fetchone()[0]:
            if not limpar:
                raise RegraViolada(
                    "O banco já tem dados; use --limpar para substituí-los pelos dados iniciais"
                )
            conn.execute(script("limpar_dados.sql"))
        conn.execute(script("03_dados_exemplo.sql"))
        pacientes = conn.execute("SELECT count(*) FROM paciente").fetchone()[0]
        psicologos = conn.execute("SELECT count(*) FROM psicologo").fetchone()[0]
        agendamentos = conn.execute("SELECT count(*) FROM agendamento").fetchone()[0]
        return {
            "pacientes": pacientes,
            "psicologos": psicologos,
            "agendamentos": agendamentos,
        }
