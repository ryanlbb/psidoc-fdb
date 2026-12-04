from psycopg import Connection, sql
from psycopg.rows import class_row

from psidoc.consultas import sql_de
from psidoc.dto import Endereco, EnderecoNovo
from psidoc.erros import DadosInvalidos
from psidoc.validacao import escapar_like

EDITAVEIS = frozenset(
    {"logradouro", "numero", "complemento", "bairro", "municipio", "estado", "cep"}
)


class EnderecoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(Endereco)

    def inserir(self, novo: EnderecoNovo) -> Endereco:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("end_inserir"), novo.model_dump())
            return cur.fetchone()

    def obter(self, id: int) -> Endereco | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("end_por_id"), {"id": id})
            return cur.fetchone()

    def buscar(
        self,
        *,
        municipio: str | None = None,
        estado: str | None = None,
        bairro: str | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[Endereco]:
        conds = []
        params: dict = {"lim": limite, "off": offset}
        if municipio:
            conds.append(sql.SQL("municipio ILIKE %(municipio)s"))
            params["municipio"] = "%" + escapar_like(municipio) + "%"
        if estado:
            conds.append(sql.SQL("estado = %(estado)s"))
            params["estado"] = estado
        if bairro:
            conds.append(sql.SQL("bairro ILIKE %(bairro)s"))
            params["bairro"] = "%" + escapar_like(bairro) + "%"
        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        q = sql.SQL(sql_de("end_buscar")).format(where=where)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, params).fetchall()

    def atualizar(self, id: int, mudancas: dict) -> Endereco | None:
        if not mudancas or mudancas.keys() - EDITAVEIS:
            raise DadosInvalidos("Campos inválidos para atualização de endereço")
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        q = sql.SQL(sql_de("end_atualizar")).format(sets=sets)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, {**mudancas, "id": id}).fetchone()

    def remover(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("end_remover"), {"id": id})
        return cur.fetchone() is not None
