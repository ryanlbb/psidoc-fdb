from psycopg import Connection
from psycopg.rows import class_row

from psidoc.consultas import sql_de
from psidoc.dto import (
    FaturamentoPsicologo,
    FinanceiroMensalPsicologo,
    MenorResponsavel,
    OcupacaoJanela,
    PacienteInadimplente,
    PacienteSemProntuario,
    PsicologoEspecialidades,
    ResumoEspecialidade,
    SessaoSemEvolucao,
    TaxaFaltaPsicologo,
)
from psidoc.validacao import escapar_like


class RelatorioRepositorio:

    def __init__(self, conn: Connection):
        self.conn = conn

    def faturamento_psicologos(self, min_agendamentos: int) -> list[FaturamentoPsicologo]:
        with self.conn.cursor(row_factory=class_row(FaturamentoPsicologo)) as cur:
            return cur.execute(
                sql_de("rel_faturamento_psicologos"),
                {"min_agendamentos": min_agendamentos},
            ).fetchall()

    def pacientes_sem_prontuario(self, municipio: str | None) -> list[PacienteSemProntuario]:
        filtro = None if not municipio else "%" + escapar_like(municipio) + "%"
        with self.conn.cursor(row_factory=class_row(PacienteSemProntuario)) as cur:
            return cur.execute(
                sql_de("rel_pacientes_sem_prontuario"),
                {"municipio": filtro},
            ).fetchall()

    def sessoes_sem_evolucao(self, psicologo_id: int | None) -> list[SessaoSemEvolucao]:
        with self.conn.cursor(row_factory=class_row(SessaoSemEvolucao)) as cur:
            return cur.execute(
                sql_de("rel_sessoes_sem_evolucao"),
                {"psicologo_id": psicologo_id},
            ).fetchall()

    def taxa_faltas(self, min_sessoes: int) -> list[TaxaFaltaPsicologo]:
        with self.conn.cursor(row_factory=class_row(TaxaFaltaPsicologo)) as cur:
            return cur.execute(
                sql_de("rel_taxa_faltas"),
                {"min_sessoes": min_sessoes},
            ).fetchall()

    def inadimplentes(self) -> list[PacienteInadimplente]:
        with self.conn.cursor(row_factory=class_row(PacienteInadimplente)) as cur:
            return cur.execute(sql_de("rel_inadimplentes")).fetchall()

    def psicologos_especialidades(
        self, especialidades: list[str]
    ) -> list[PsicologoEspecialidades]:
        with self.conn.cursor(row_factory=class_row(PsicologoEspecialidades)) as cur:
            return cur.execute(
                sql_de("rel_psicologos_especialidades"),
                {"especialidades": especialidades},
            ).fetchall()

    # executa rel_ocupacao_janelas.sql e devolve a lista de OcupacaoJanela
    def ocupacao_janelas(
        self, min_agendamentos: int, max_agendamentos: int | None
    ) -> list[OcupacaoJanela]:
        with self.conn.cursor(row_factory=class_row(OcupacaoJanela)) as cur:
            return cur.execute(
                sql_de("rel_ocupacao_janelas"),
                {
                    "min_agendamentos": min_agendamentos,
                    "max_agendamentos": max_agendamentos,
                },
            ).fetchall()

    def menores_responsaveis(self, min_responsaveis: int) -> list[MenorResponsavel]:
        with self.conn.cursor(row_factory=class_row(MenorResponsavel)) as cur:
            return cur.execute(
                sql_de("rel_menores_responsaveis"),
                {"min_responsaveis": min_responsaveis},
            ).fetchall()

    def resumo_especialidades(self, min_agendamentos: int) -> list[ResumoEspecialidade]:
        with self.conn.cursor(row_factory=class_row(ResumoEspecialidade)) as cur:
            return cur.execute(
                sql_de("rel_resumo_especialidades"),
                {"min_agendamentos": min_agendamentos},
            ).fetchall()

    def financeiro_mensal(self, mes: str | None) -> list[FinanceiroMensalPsicologo]:
        with self.conn.cursor(row_factory=class_row(FinanceiroMensalPsicologo)) as cur:
            return cur.execute(
                sql_de("rel_financeiro_mensal"),
                {"mes": mes},
            ).fetchall()
