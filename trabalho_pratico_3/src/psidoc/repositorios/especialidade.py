from psycopg import Connection, sql
from psycopg.rows import class_row

from psidoc.consultas import sql_de
from psidoc.dto import Especialidade, EspecialidadeNova
from psidoc.erros import DadosInvalidos
from psidoc.validacao import escapar_like

EDITAVEIS = frozenset({"nome"})


class EspecialidadeRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(Especialidade)

    def inserir(self, nova: EspecialidadeNova) -> Especialidade:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("esp_inserir"), nova.model_dump())
            return cur.fetchone()

    def obter(self, id: int) -> Especialidade | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("esp_por_id"), {"id": id})
            return cur.fetchone()

    def buscar(
        self,
        *,
        nome: str | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[Especialidade]:
        conds = []
        params: dict = {"lim": limite, "off": offset}
        if nome:
            conds.append(sql.SQL("nome ILIKE %(nome)s"))
            params["nome"] = "%" + escapar_like(nome) + "%"
        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        q = sql.SQL(sql_de("esp_buscar")).format(where=where)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, params).fetchall()

    def atualizar(self, id: int, mudancas: dict) -> Especialidade | None:
        if not mudancas or mudancas.keys() - EDITAVEIS:
            raise DadosInvalidos("Campos inválidos para atualização de especialidade")
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        q = sql.SQL(sql_de("esp_atualizar")).format(sets=sets)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, {**mudancas, "id": id}).fetchone()

    def remover(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("esp_remover"), {"id": id})
        return cur.fetchone() is not None
