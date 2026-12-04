"""Interface web (FastAPI) sobre os mesmos serviços da CLI do PsiDoc.

Execução em desenvolvimento:

    uv run fastapi dev src/psidoc/api.py

Rotas `def` síncronas (executadas em threadpool pelo FastAPI) compartilham o
mesmo núcleo síncrono Psycopg 3. Não contém SQL. Documentação em /docs.
"""

from contextlib import asynccontextmanager
from datetime import date
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg_pool import PoolTimeout
from pydantic import ValidationError

from psidoc.db import criar_pool
from psidoc.dto import (
    AgendamentoAlteracao,
    AgendamentoDetalhe,
    AgendamentoNovo,
    AtendimentoNovo,
    AtendimentoRegistrado,
    Endereco,
    EnderecoAlteracao,
    EnderecoNovo,
    Especialidade,
    EspecialidadeAlteracao,
    EspecialidadeNova,
    FaturamentoPsicologo,
    FinanceiroMensalPsicologo,
    MenorResponsavel,
    OcupacaoJanela,
    Paciente,
    PacienteAlteracao,
    PacienteInadimplente,
    PacienteNovo,
    PacienteRef,
    PacienteResumo,
    PacienteSemProntuario,
    PsicologoEspecialidades,
    ResumoEspecialidade,
    SessaoSemEvolucao,
    TaxaFaltaPsicologo,
)
from psidoc.erros import (
    ESQUEMA_AUSENTE,
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
)
from psidoc.mensagens import mensagens
from psidoc.servicos import Servicos


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = criar_pool()
    app.state.servicos = Servicos(pool)
    yield
    pool.close()


app = FastAPI(
    title="PsiDoc API",
    description="API de gestão clínica e financeira da clínica de psicologia PsiDoc",
    lifespan=lifespan,
)


def obter_servicos(request: Request) -> Servicos:
    return request.app.state.servicos


S = Annotated[Servicos, Depends(obter_servicos)]


def por_id(id: int) -> PacienteRef:
    return PacienteRef(id=id)


def por_cpf(cpf: str) -> PacienteRef:
    return PacienteRef(cpf=cpf)


# ------------------------------------------------------------------ tratamento de erros
STATUS = {
    NaoEncontrado: 404,
    Duplicidade: 409,
    ReferenciaInvalida: 409,
    DadosInvalidos: 422,
    RegraViolada: 422,
}


@app.exception_handler(ErroDominio)
def erro_dominio(request: Request, e: ErroDominio):
    status = STATUS.get(type(e), 400)
    return JSONResponse({"erros": [str(e)]}, status_code=status)


@app.exception_handler(psycopg.errors.UndefinedTable)
def esquema_ausente(request: Request, e: psycopg.errors.UndefinedTable):
    return JSONResponse({"erros": [ESQUEMA_AUSENTE]}, status_code=503)


@app.exception_handler(psycopg.OperationalError)
def banco_indisponivel(request: Request, e: psycopg.OperationalError):
    return JSONResponse({"erros": ["Banco de dados indisponível"]}, status_code=503)


@app.exception_handler(PoolTimeout)
def pool_esgotado(request: Request, e: PoolTimeout):
    return JSONResponse(
        {"erros": ["Banco de dados indisponível (tempo limite do pool)"]}, status_code=503
    )


@app.exception_handler(RequestValidationError)
def erro_validacao(request: Request, e: RequestValidationError):
    return JSONResponse({"erros": mensagens(e.errors())}, status_code=422)


@app.exception_handler(ValidationError)
def erro_modelo(request: Request, e: ValidationError):
    return JSONResponse({"erros": mensagens(e.errors())}, status_code=422)


# ------------------------------------------------------------------ endereços
@app.post("/enderecos", status_code=201)
def criar_endereco(novo: EnderecoNovo, s: S) -> Endereco:
    return s.enderecos.criar(novo)


@app.get("/enderecos")
def listar_enderecos(
    s: S,
    municipio: str | None = None,
    estado: str | None = None,
    bairro: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[Endereco]:
    return s.enderecos.listar(
        municipio=municipio, estado=estado, bairro=bairro, limite=limite, pagina=pagina
    )


@app.get("/enderecos/{id}")
def obter_endereco(id: int, s: S) -> Endereco:
    return s.enderecos.obter(id)


@app.patch("/enderecos/{id}")
def atualizar_endereco(id: int, alteracao: EnderecoAlteracao, s: S) -> Endereco:
    return s.enderecos.atualizar(id, alteracao)


@app.delete("/enderecos/{id}", status_code=204)
def remover_endereco(id: int, s: S) -> None:
    s.enderecos.remover(id)


# ------------------------------------------------------------------ especialidades
@app.post("/especialidades", status_code=201)
def criar_especialidade(nova: EspecialidadeNova, s: S) -> Especialidade:
    return s.especialidades.criar(nova)


@app.get("/especialidades")
def listar_especialidades(
    s: S,
    nome: str | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[Especialidade]:
    return s.especialidades.listar(nome=nome, limite=limite, pagina=pagina)


@app.get("/especialidades/{id}")
def obter_especialidade(id: int, s: S) -> Especialidade:
    return s.especialidades.obter(id)


@app.patch("/especialidades/{id}")
def atualizar_especialidade(id: int, alteracao: EspecialidadeAlteracao, s: S) -> Especialidade:
    return s.especialidades.atualizar(id, alteracao)


@app.delete("/especialidades/{id}", status_code=204)
def remover_especialidade(id: int, s: S) -> None:
    s.especialidades.remover(id)


# ------------------------------------------------------------------ pacientes
@app.post("/pacientes", status_code=201)
def criar_paciente(novo: PacienteNovo, s: S) -> Paciente:
    return s.pacientes.criar(novo)


@app.get("/pacientes")
def listar_pacientes(
    s: S,
    nome: str | None = None,
    municipio: str | None = None,
    genero: str | None = None,
    esta_ativo: bool | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[PacienteResumo]:
    return s.pacientes.listar(
        nome=nome,
        municipio=municipio,
        genero=genero,
        esta_ativo=esta_ativo,
        limite=limite,
        pagina=pagina,
    )


@app.get("/pacientes/cpf/{cpf}")
def obter_paciente_por_cpf(cpf: str, s: S) -> Paciente:
    return s.pacientes.obter(por_cpf(cpf))


@app.get("/pacientes/{id}")
def obter_paciente(id: int, s: S) -> Paciente:
    return s.pacientes.obter(por_id(id))


@app.patch("/pacientes/cpf/{cpf}")
def atualizar_paciente_por_cpf(cpf: str, alteracao: PacienteAlteracao, s: S) -> Paciente:
    return s.pacientes.atualizar(por_cpf(cpf), alteracao)


@app.patch("/pacientes/{id}")
def atualizar_paciente(id: int, alteracao: PacienteAlteracao, s: S) -> Paciente:
    return s.pacientes.atualizar(por_id(id), alteracao)


@app.delete("/pacientes/cpf/{cpf}", status_code=204)
def remover_paciente_por_cpf(cpf: str, s: S) -> None:
    s.pacientes.remover(por_cpf(cpf))


@app.delete("/pacientes/{id}", status_code=204)
def remover_paciente(id: int, s: S) -> None:
    s.pacientes.remover(por_id(id))


# ------------------------------------------------------------------ agendamentos
@app.post("/agendamentos", status_code=201)
def criar_agendamento(novo: AgendamentoNovo, s: S) -> AgendamentoDetalhe:
    return s.agendamentos.criar(novo)


@app.get("/agendamentos")
def listar_agendamentos(
    s: S,
    paciente_id: int | None = None,
    paciente_cpf: str | None = None,
    psicologo_id: int | None = None,
    status: str | None = None,
    data_inicio: date | None = None,
    data_fim: date | None = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 20,
    pagina: Annotated[int, Query(ge=1)] = 1,
) -> list[AgendamentoDetalhe]:
    pac_ref = None
    if paciente_id is not None or paciente_cpf is not None:
        pac_ref = PacienteRef(id=paciente_id, cpf=paciente_cpf)
    return s.agendamentos.listar(
        paciente=pac_ref,
        psicologo_id=psicologo_id,
        status=status,
        data_inicio=data_inicio,
        data_fim=data_fim,
        limite=limite,
        pagina=pagina,
    )


@app.get("/agendamentos/{id}")
def obter_agendamento(id: int, s: S) -> AgendamentoDetalhe:
    return s.agendamentos.obter(id)


@app.patch("/agendamentos/{id}")
def atualizar_agendamento(id: int, alteracao: AgendamentoAlteracao, s: S) -> AgendamentoDetalhe:
    return s.agendamentos.atualizar(id, alteracao)


@app.post("/agendamentos/{id}/cancelamento")
def cancelar_agendamento(id: int, s: S) -> AgendamentoDetalhe:
    return s.agendamentos.cancelar(id)


@app.post("/agendamentos/{id}/atendimento", status_code=201)
def registrar_atendimento(
    id: int, atendimento: AtendimentoNovo, s: S
) -> AtendimentoRegistrado:
    return s.agendamentos.registrar_atendimento(id, atendimento)


@app.delete("/agendamentos/{id}", status_code=204)
def remover_agendamento(id: int, s: S) -> None:
    s.agendamentos.remover(id)


# ------------------------------------------------------------------ relatórios (TP2)
@app.get("/relatorios/faturamento-psicologos")
def relatorio_faturamento_psicologos(
    s: S, min_agendamentos: Annotated[int, Query(ge=0)] = 2
) -> list[FaturamentoPsicologo]:
    return s.relatorios.faturamento_psicologos(min_agendamentos)


@app.get("/relatorios/pacientes-sem-prontuario")
def relatorio_pacientes_sem_prontuario(
    s: S, municipio: str | None = None
) -> list[PacienteSemProntuario]:
    return s.relatorios.pacientes_sem_prontuario(municipio)


@app.get("/relatorios/sessoes-sem-evolucao")
def relatorio_sessoes_sem_evolucao(
    s: S, psicologo_id: Annotated[int | None, Query(gt=0)] = None
) -> list[SessaoSemEvolucao]:
    return s.relatorios.sessoes_sem_evolucao(psicologo_id)


@app.get("/relatorios/taxa-faltas")
def relatorio_taxa_faltas(
    s: S, min_sessoes: Annotated[int, Query(ge=1)] = 2
) -> list[TaxaFaltaPsicologo]:
    return s.relatorios.taxa_faltas(min_sessoes)


@app.get("/relatorios/inadimplentes")
def relatorio_inadimplentes(s: S) -> list[PacienteInadimplente]:
    return s.relatorios.inadimplentes()


@app.get("/relatorios/psicologos-especialidades")
def relatorio_psicologos_especialidades(
    s: S, especialidade: Annotated[list[str] | None, Query()] = None
) -> list[PsicologoEspecialidades]:
    return s.relatorios.psicologos_especialidades(especialidade)


@app.get("/relatorios/ocupacao-janelas")
def relatorio_ocupacao_janelas(
    s: S,
    min_agendamentos: Annotated[int, Query(ge=0)] = 0,
    max_agendamentos: Annotated[int | None, Query(ge=0)] = None,
) -> list[OcupacaoJanela]:
    return s.relatorios.ocupacao_janelas(
        min_agendamentos=min_agendamentos, max_agendamentos=max_agendamentos
    )


@app.get("/relatorios/menores-responsaveis")
def relatorio_menores_responsaveis(
    s: S, min_responsaveis: Annotated[int, Query(ge=0)] = 0
) -> list[MenorResponsavel]:
    return s.relatorios.menores_responsaveis(min_responsaveis)


@app.get("/relatorios/resumo-especialidades")
def relatorio_resumo_especialidades(
    s: S, min_agendamentos: Annotated[int, Query(ge=0)] = 0
) -> list[ResumoEspecialidade]:
    return s.relatorios.resumo_especialidades(min_agendamentos)


@app.get("/relatorios/financeiro-mensal")
def relatorio_financeiro_mensal(
    s: S, mes: str | None = None
) -> list[FinanceiroMensalPsicologo]:
    return s.relatorios.financeiro_mensal(mes)
