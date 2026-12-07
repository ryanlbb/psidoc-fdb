from importlib.resources import files

from psycopg import Connection, sql
from psycopg.rows import dict_row

from psidoc.consultas import sql_de


# le um arquivo .sql da pasta sql/
def script(nome: str) -> str:
    return files("psidoc").joinpath("sql", nome).read_text(encoding="utf-8")


class BancoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn

    # ve na pg_database se o banco ja existe
    def banco_existe(self, nome: str) -> bool:
        return self.conn.execute(sql_de("banco_existe"), {"nome": nome}).fetchone()[0]

    # cria o banco escapando o nome com sql.Identifier
    def criar_banco(self, nome: str) -> None:
        comando = sql.SQL(sql_de("banco_criar")).format(nome=sql.Identifier(nome))
        self.conn.execute(comando)

    # checa se a tabela paciente ja existe pra saber se o esquema foi criado
    def esquema_existe(self) -> bool:
        return self.conn.execute(sql_de("banco_esquema_existe")).fetchone()[0]

    # checa se alguma das tabelas ja tem registro
    def tem_dados(self) -> bool:
        return self.conn.execute(sql_de("banco_tem_dados")).fetchone()[0]

    # executa o script sql direto na conexao
    def executar_script(self, nome: str) -> None:
        self.conn.execute(script(nome))

    # conta pacientes, psicologos e agendamentos pra mostrar no final do povoar
    def totais(self) -> dict[str, int]:
        with self.conn.cursor(row_factory=dict_row) as cur:
            return cur.execute(sql_de("banco_totais")).fetchone()
