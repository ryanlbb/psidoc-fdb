from datetime import date, datetime, time
from decimal import Decimal

from psycopg import Connection, sql
from psycopg.rows import class_row, dict_row

from psidoc.consultas import sql_de
from psidoc.dto import AgendamentoDetalhe
from psidoc.erros import DadosInvalidos

EDITAVEIS = frozenset(
    {
        "disponibilidade_id",
        "vinculo_especialidade_id",
        "valor_cobrado",
        "data_agendamento",
        "hora_inicio",
        "hora_fim",
    }
)


class AgendamentoRepositorio:
    def __init__(self, conn: Connection):
        self.conn = conn
        self.rf = class_row(AgendamentoDetalhe)

    def inserir(
        self,
        *,
        paciente_id: int,
        disponibilidade_id: int,
        vinculo_especialidade_id: int,
        valor_cobrado: Decimal,
        data_agendamento: date,
        hora_inicio: time,
        hora_fim: time,
    ) -> int:
        (novo_id,) = self.conn.execute(
            sql_de("ag_inserir"),
            {
                "paciente_id": paciente_id,
                "disponibilidade_id": disponibilidade_id,
                "vinculo_especialidade_id": vinculo_especialidade_id,
                "valor_cobrado": valor_cobrado,
                "data_agendamento": data_agendamento,
                "hora_inicio": hora_inicio,
                "hora_fim": hora_fim,
            },
        ).fetchone()
        return novo_id

    def inserir_pagamento(
        self,
        *,
        agendamento_id: int,
        forma_pagamento: str,
        quantidade_parcelas: int,
    ) -> int:
        (pag_id,) = self.conn.execute(
            sql_de("pag_inserir"),
            {
                "agendamento_id": agendamento_id,
                "forma_pagamento": forma_pagamento,
                "quantidade_parcelas": quantidade_parcelas,
            },
        ).fetchone()
        return pag_id

    def obter(self, id: int) -> AgendamentoDetalhe | None:
        with self.conn.cursor(row_factory=self.rf) as cur:
            cur.execute(sql_de("ag_por_id"), {"id": id})
            return cur.fetchone()

    def bloquear(self, id: int) -> dict | None:
        with self.conn.cursor(row_factory=dict_row) as cur:
            return cur.execute(sql_de("ag_bloquear"), {"id": id}).fetchone()

    def buscar(
        self,
        *,
        paciente_id: int | None = None,
        psicologo_id: int | None = None,
        status: str | None = None,
        data_inicio: date | None = None,
        data_fim: date | None = None,
        limite: int = 20,
        offset: int = 0,
    ) -> list[AgendamentoDetalhe]:
        conds = []
        params: dict = {"lim": limite, "off": offset}
        if paciente_id is not None:
            conds.append(sql.SQL("paciente_id = %(paciente_id)s"))
            params["paciente_id"] = paciente_id
        if psicologo_id is not None:
            conds.append(sql.SQL("psicologo_id = %(psicologo_id)s"))
            params["psicologo_id"] = psicologo_id
        if status is not None:
            conds.append(sql.SQL("status_agendamento = %(status)s"))
            params["status"] = status
        if data_inicio is not None:
            conds.append(sql.SQL("data_agendamento >= %(data_inicio)s"))
            params["data_inicio"] = data_inicio
        if data_fim is not None:
            conds.append(sql.SQL("data_agendamento <= %(data_fim)s"))
            params["data_fim"] = data_fim
        where = sql.SQL(" AND ").join(conds) if conds else sql.SQL("TRUE")
        q = sql.SQL(sql_de("ag_buscar")).format(where=where)
        with self.conn.cursor(row_factory=self.rf) as cur:
            return cur.execute(q, params).fetchall()

    def contar_atrasados_paciente(self, paciente_id: int) -> int:
        (qtd,) = self.conn.execute(
            sql_de("ag_contar_atrasados_paciente"), {"paciente_id": paciente_id}
        ).fetchone()
        return qtd

    def psicologo_da_disponibilidade(self, disponibilidade_id: int) -> tuple[int, bool] | None:
        return self.conn.execute(
            sql_de("ag_psicologo_disponibilidade"),
            {"disponibilidade_id": disponibilidade_id},
        ).fetchone()

    def existe_conflito_paciente(
        self,
        *,
        paciente_id: int,
        data_agendamento: date,
        hora_inicio: time,
        hora_fim: time,
        ignorar_id: int | None = None,
    ) -> bool:
        linha = self.conn.execute(
            sql_de("ag_conflito_paciente"),
            {
                "paciente_id": paciente_id,
                "data_agendamento": data_agendamento,
                "hora_inicio": hora_inicio,
                "hora_fim": hora_fim,
                "ignorar_id": ignorar_id,
            },
        ).fetchone()
        return linha is not None

    def existe_conflito_psicologo(
        self,
        *,
        psicologo_id: int,
        data_agendamento: date,
        hora_inicio: time,
        hora_fim: time,
        ignorar_id: int | None = None,
    ) -> bool:
        linha = self.conn.execute(
            sql_de("ag_conflito_psicologo"),
            {
                "psicologo_id": psicologo_id,
                "data_agendamento": data_agendamento,
                "hora_inicio": hora_inicio,
                "hora_fim": hora_fim,
                "ignorar_id": ignorar_id,
            },
        ).fetchone()
        return linha is not None

    def atualizar(self, id: int, mudancas: dict) -> bool:
        if not mudancas or mudancas.keys() - EDITAVEIS:
            raise DadosInvalidos("Campos inválidos para atualização de agendamento")
        sets = sql.SQL(", ").join(
            sql.SQL("{} = {}").format(sql.Identifier(c), sql.Placeholder(c)) for c in mudancas
        )
        q = sql.SQL(sql_de("ag_atualizar")).format(sets=sets)
        cur = self.conn.execute(q, {**mudancas, "id": id})
        return cur.fetchone() is not None

    def cancelar(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("ag_cancelar"), {"id": id})
        return cur.fetchone() is not None

    def concluir(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("ag_concluir"), {"id": id})
        return cur.fetchone() is not None

    def remover_pagamento(self, agendamento_id: int) -> bool:
        cur = self.conn.execute(
            sql_de("pag_remover_por_agendamento"), {"agendamento_id": agendamento_id}
        )
        return cur.fetchone() is not None

    def marcar_pagamento_pago(self, agendamento_id: int) -> str | None:
        linha = self.conn.execute(
            sql_de("pag_marcar_pago"), {"agendamento_id": agendamento_id}
        ).fetchone()
        return None if linha is None else linha[0]

    def inserir_sessao(
        self,
        *,
        agendamento_id: int,
        inicio_real: datetime | None,
        fim_real: datetime | None,
        status_presenca: str,
        justificativa_falta: str | None,
    ) -> int:
        (sessao_id,) = self.conn.execute(
            sql_de("sessao_inserir"),
            {
                "agendamento_id": agendamento_id,
                "inicio_real": inicio_real,
                "fim_real": fim_real,
                "status_presenca": status_presenca,
                "justificativa_falta": justificativa_falta,
            },
        ).fetchone()
        return sessao_id

    def inserir_evolucao(self, *, sessao_id: int, texto_evolucao: str) -> int:
        (ev_id,) = self.conn.execute(
            sql_de("evolucao_inserir"),
            {"sessao_id": sessao_id, "texto_evolucao": texto_evolucao},
        ).fetchone()
        return ev_id

    def remover(self, id: int) -> bool:
        cur = self.conn.execute(sql_de("ag_remover"), {"id": id})
        return cur.fetchone() is not None
