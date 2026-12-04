import re

from psycopg_pool import ConnectionPool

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
from psidoc.erros import DadosInvalidos
from psidoc.repositorios import RelatorioRepositorio
from psidoc.servicos.base import transacao

ESPECIALIDADES_PADRAO = ["Neuropsicologia", "Psicologia Infantil"]
RE_MES = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class RelatorioServico:
    """Disponibiliza as 10 consultas de negócio e as 2 visões do TP2."""

    def __init__(self, pool: ConnectionPool):
        self.pool = pool

    def faturamento_psicologos(self, min_agendamentos: int = 2) -> list[FaturamentoPsicologo]:
        if min_agendamentos < 0:
            raise DadosInvalidos("O mínimo de agendamentos não pode ser negativo")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).faturamento_psicologos(min_agendamentos)

    def pacientes_sem_prontuario(
        self, municipio: str | None = None
    ) -> list[PacienteSemProntuario]:
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).pacientes_sem_prontuario(municipio)

    def sessoes_sem_evolucao(self, psicologo_id: int | None = None) -> list[SessaoSemEvolucao]:
        if psicologo_id is not None and psicologo_id <= 0:
            raise DadosInvalidos("O id do psicólogo deve ser positivo")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).sessoes_sem_evolucao(psicologo_id)

    def taxa_faltas(self, min_sessoes: int = 2) -> list[TaxaFaltaPsicologo]:
        if min_sessoes < 1:
            raise DadosInvalidos("O mínimo de sessões deve ser pelo menos 1")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).taxa_faltas(min_sessoes)

    def inadimplentes(self) -> list[PacienteInadimplente]:
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).inadimplentes()

    def psicologos_especialidades(
        self, especialidades: list[str] | None = None
    ) -> list[PsicologoEspecialidades]:
        nomes = [e.strip() for e in (especialidades or ESPECIALIDADES_PADRAO) if e.strip()]
        if not nomes:
            raise DadosInvalidos("Informe ao menos uma especialidade")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).psicologos_especialidades(nomes)

    def ocupacao_janelas(
        self,
        *,
        min_agendamentos: int = 0,
        max_agendamentos: int | None = None,
    ) -> list[OcupacaoJanela]:
        if min_agendamentos < 0:
            raise DadosInvalidos("O mínimo de agendamentos não pode ser negativo")
        if max_agendamentos is not None:
            if max_agendamentos < 0:
                raise DadosInvalidos("O máximo de agendamentos não pode ser negativo")
            if max_agendamentos < min_agendamentos:
                raise DadosInvalidos("O máximo de agendamentos não pode ser menor que o mínimo")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).ocupacao_janelas(
                min_agendamentos, max_agendamentos
            )

    def menores_responsaveis(self, min_responsaveis: int = 0) -> list[MenorResponsavel]:
        if min_responsaveis < 0:
            raise DadosInvalidos("O mínimo de responsáveis não pode ser negativo")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).menores_responsaveis(min_responsaveis)

    def resumo_especialidades(self, min_agendamentos: int = 0) -> list[ResumoEspecialidade]:
        if min_agendamentos < 0:
            raise DadosInvalidos("O mínimo de agendamentos não pode ser negativo")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).resumo_especialidades(min_agendamentos)

    def financeiro_mensal(self, mes: str | None = None) -> list[FinanceiroMensalPsicologo]:
        if mes is not None and not RE_MES.fullmatch(mes.strip()):
            raise DadosInvalidos("Mês inválido; use o formato AAAA-MM (ex.: 2026-10)")
        with transacao(self.pool) as conn:
            return RelatorioRepositorio(conn).financeiro_mensal(
                None if mes is None else mes.strip()
            )
