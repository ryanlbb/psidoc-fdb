from psycopg import Connection, sql
from psycopg.rows import class_row

from psidoc.consultas import sql_de
from psidoc.dto import Paciente, PacienteNovo, PacienteResumo
from psidoc.erros import DadosInvalidos
from psidoc.validacao import escapar_like

EDITAVEIS = frozenset(
    {"endereco_id", "nome", "data_nascimento", "telefone", "esta_ativo", "genero"}
)


class PacienteRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(Paciente)

    def inserir(self, novo: PacienteNovo) -> Paciente:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("pac_inserir"), novo.model_dump())
            return cur.fetchone()

    def obter(self, id: int) -> Paciente | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("pac_por_id"), {"id": id})
            return cur.fetchone()

    def obter_por_cpf(self, cpf: str) -> Paciente | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("pac_por_cpf"), {"cpf": cpf})
            return cur.fetchone()

    def id_por_cpf(self, cpf: str) -> int | None:
        linha = self.conn.execute(sql_de("pac_id_por_cpf"), {"cpf": cpf}).fetchone()
        return None if linha is None else linha[0]

    def bloquear(self, id: int) -> tuple[int, bool] | None:
        """Bloqueia a linha do paciente (FOR UPDATE) e devolve (id, esta_ativo)."""
        return self.conn.execute(sql_de("pac_bloquear"), {"id": id}).fetchone()

    def buscar(
        self,
        *,
        nome: str | None = None,
        municipio: str | None = None,
        genero: str | None = None,
        esta_ativo: bool | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[PacienteResumo]:
        conds = []
        params: dict = {"lim": limite, "off": offset}
        if nome:
            conds.append(sql.SQL("nome ILIKE %(nome)s"))
            params["nome"] = "%" + escapar_like(nome) + "%"
        if municipio:
            conds.append(sql.SQL("municipio ILIKE %(municipio)s"))
            params["municipio"] = "%" + escapar_like(municipio) + "%"
        if genero is not None:
            conds.append(sql.SQL("genero = %(genero)s"))
            params["genero"] = genero
        if esta_ativo is not None:
            conds.append(sql.SQL("esta_ativo = %(esta_ativo)s"))
            params["esta_ativo"] = esta_ativo
        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        q = sql.SQL(sql_de("pac_buscar")).format(where=where)
        with self.conn.cursor(row_factory=class_row(PacienteResumo)) as cur:
            return cur.execute(q, params).fetchall()

    def atualizar(self, id: int, mudancas: dict) -> Paciente | None:
        if not mudancas or mudancas.keys() - EDITAVEIS:
            raise DadosInvalidos("Campos inválidos para atualização de paciente")
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        q = sql.SQL(sql_de("pac_atualizar")).format(sets=sets)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, {**mudancas, "id": id}).fetchone()

    def remover(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("pac_remover"), {"id": id})
        return cur.fetchone() is not None
